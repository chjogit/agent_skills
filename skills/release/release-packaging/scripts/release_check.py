#!/usr/bin/env python3
"""Check a release before it ships: one version everywhere, notes, checksums, clean archives, signatures, a smoke install.

Usage:
  python release_check.py <project_dir> [--dist DIR] [--version X.Y.Z] [--previous DIR] [--expect-signed]
                          [--install-cmd "unzip -q {artifact} -d {tmp} && {tmp}/app --version"] [--write-sums]
  --dist defaults to <project_dir>/dist. --write-sums writes SHA256SUMS.txt into --dist first.

FAIL
  version     version strings disagree: package.json, pyproject.toml, setup.cfg, Cargo.toml, CMakeLists (project /
              juce_add_plugin VERSION), *.iss AppVersion / #define, __version__, VERSION file, moduleinfo.json, git tag,
              the PE ProductVersion inside .exe / .dll / .vst3
  changelog   no CHANGELOG / RELEASE_NOTES entry for this version, or an empty one, or TODO/TBD inside it
  artifact    no artifacts in --dist, or an artifact whose file name does not carry the version (stale build)
  checksum    SHA256SUMS present but a hash does not match, or an artifact is missing from it
  secret      .env, private keys, *.pem, id_rsa, or key-looking strings inside an artifact
  vcs         a .git folder inside an archive
  install     --install-cmd failed, or its output does not show the version
  signature   Windows binary without a certificate table when --expect-signed
WARN
  junk        .DS_Store, Thumbs.db, __pycache__, *.pyc, node_modules, *.log inside an archive
  abs-path    the build machine's paths (/Users/<name>, /home/<name>, C:\\Users\\<name>) inside an artifact
  license     archive without LICENSE / NOTICE
  checksum    no SHA256SUMS (customers cannot verify downloads)
  signature   unsigned Windows binary (SmartScreen warns the customer); presence only, verify with signtool
  size        an artifact grew over 25% against --previous
  semver      version not in X.Y.Z form
Exit 0 = no FAIL, 1 = FAIL.
"""
import hashlib, json, os, re, shutil, struct, subprocess, sys, tarfile, tempfile, zipfile

SECRET_NAMES = re.compile(r"(^|/)(\.env(\.\w+)?|id_rsa|id_ed25519|.*\.pem|.*\.p12|.*\.pfx|credentials\.json|secrets?\.(json|ya?ml))$", re.I)
SECRET_TEXT = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----|\b(sk|pk|rk)-(live|proj|ant)?[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,}|xox[bp]-[A-Za-z0-9-]{20,}|(?i:(api[_-]?key|secret|token|passw(or)?d)\w*\s*[:=]\s*['\"][^'\"\s]{12,})")
ABS_PATH = re.compile(r"/Users/[A-Za-z][\w.-]+/|/home/(?!runner|user\b)[a-z][\w.-]+/|[A-Za-z]:\\\\?Users\\\\?[A-Za-z][\w.-]+")
JUNK = re.compile(r"(^|/)(\.DS_Store|Thumbs\.db|__pycache__|node_modules|\.idea|\.vscode)(/|$)|\.pyc$|\.log$")


def find_versions(root):
    found = []
    def add(src, v):
        if v:
            found.append((src, v.strip()))
    for d, dns, fns in os.walk(root):
        dns[:] = [x for x in dns if x not in (".git", "node_modules", "dist", "build", ".venv", "venv", "__pycache__")]
        for f in fns:
            p = os.path.join(d, f); rel = os.path.relpath(p, root)
            try:
                t = open(p, encoding="utf-8", errors="ignore").read() if os.path.getsize(p) < 2_000_000 else ""
            except OSError:  # unreadable file: cannot contribute a version
                continue
            if f == "package.json":
                try: add(rel, json.loads(t).get("version"))
                except ValueError: pass  # not JSON: ignore
            elif f in ("pyproject.toml", "Cargo.toml"):
                m = re.search(r'(?m)^version\s*=\s*"([^"]+)"', t); add(rel, m and m.group(1))
            elif f == "setup.cfg":
                m = re.search(r"(?m)^version\s*=\s*(\S+)", t); add(rel, m and m.group(1))
            elif f == "CMakeLists.txt":
                for m in re.finditer(r"(?:project\s*\([^)]*?\bVERSION|juce_add_plugin\s*\([^)]*?\bVERSION)\s+([\d.]+)", t, re.S):
                    add(rel, m.group(1))
            elif f.endswith(".iss"):
                m = re.search(r'(?m)#define\s+\w*Version\s+"([^"]+)"|^AppVersion\s*=\s*([^\s{]+)', t)
                add(rel, m and (m.group(1) or m.group(2)))
            elif f.endswith(".py"):
                m = re.search(r'(?m)^__version__\s*=\s*["\']([^"\']+)', t); add(rel, m and m.group(1))
            elif f in ("VERSION", "version.txt"):
                add(rel, t.strip().splitlines()[0] if t.strip() else None)
            elif f == "moduleinfo.json":
                m = re.search(r'"Version"\s*:\s*"([^"]+)"', t); add(rel, m and m.group(1))
    if os.path.isdir(os.path.join(root, ".git")):
        r = subprocess.run(["git", "-C", root, "describe", "--tags", "--abbrev=0"], capture_output=True, text=True)
        if r.returncode == 0:
            add("git tag", r.stdout.strip().lstrip("vV"))
    return found


def pe_info(data):
    """(is_pe, has_certificate_table, product_version) from raw bytes. Presence only, not signature validity."""
    if data[:2] != b"MZ" or len(data) < 0x40:
        return False, False, None
    off = struct.unpack_from("<I", data, 0x3C)[0]
    if data[off:off + 4] != b"PE\0\0":
        return False, False, None
    opt = off + 24
    magic = struct.unpack_from("<H", data, opt)[0]
    dd = opt + (96 if magic == 0x10B else 112)
    sec_rva, sec_size = struct.unpack_from("<II", data, dd + 4 * 8)
    ver = None
    key = "ProductVersion".encode("utf-16-le")
    i = data.find(key)
    if i >= 0:
        j = i + len(key)
        while j < len(data) - 1 and data[j:j + 2] == b"\0\0":
            j += 2
        k = data.find(b"\0\0", j)
        while k > 0 and (k - j) % 2:
            k = data.find(b"\0\0", k + 1)
        ver = data[j:k].decode("utf-16-le", errors="ignore").strip() if k > j else None
    return True, sec_size > 0, ver


def members(path):
    """[(name, bytes)] for zip / tar archives, or [(basename, bytes)] for a plain file."""
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            return [(i.filename, z.read(i) if i.file_size < 20_000_000 else b"") for i in z.infolist() if not i.is_dir()] + \
                   [(i.filename, b"") for i in z.infolist() if i.is_dir()]
    if tarfile.is_tarfile(path):
        with tarfile.open(path) as t:
            out = []
            for m in t.getmembers():
                f = t.extractfile(m) if m.isfile() and m.size < 20_000_000 else None
                out.append((m.name + ("/" if m.isdir() else ""), f.read() if f else b""))
            return out
    return [(os.path.basename(path), open(path, "rb").read())]


def main():
    args = sys.argv[1:]
    def opt(name, default=None):
        if name in args:
            i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
        return default
    dist, version, prev, install = opt("--dist"), opt("--version"), opt("--previous"), opt("--install-cmd")
    expect_signed, write_sums = "--expect-signed" in args, "--write-sums" in args
    args = [a for a in args if a not in ("--expect-signed", "--write-sums")]
    if not args:
        print(__doc__); sys.exit(2)
    root = args[0]
    dist = dist or os.path.join(root, "dist")
    fails, warns = [], []
    F, W = fails.append, warns.append

    # 1. one version everywhere
    vs = find_versions(root)
    arts = sorted(f for f in os.listdir(dist) if not f.startswith(".") and os.path.isfile(os.path.join(dist, f)) and not re.match(r"SHA256SUMS", f)) if os.path.isdir(dist) else []
    for a in arts:
        data = open(os.path.join(dist, a), "rb").read()
        is_pe, _, pv = pe_info(data)
        if is_pe and pv:
            vs.append((f"{a} (ProductVersion)", pv))
    if not version:
        counts = {}
        for _, v in vs:
            counts[v] = counts.get(v, 0) + 1
        version = max(counts, key=lambda v: (counts[v], [int(x) if x.isdigit() else 0 for x in re.split(r"[.-]", v)])) if counts else None
    print(f"version: {version or '?'}" + ("" if "--version" in sys.argv else "  (most common; pass --version to state the release you are cutting)"))
    width = max([len(src) for src, _ in vs] + [10]) + 2
    for src, v in vs:
        mark = "ok" if v == version else "MISMATCH"
        print(f"  {src:<{width}} {v:<10} {mark}")
        if v != version:
            F(f"version: {src} says {v}, release is {version}")
    if not vs:
        F("version: no version found in the project (package.json, pyproject.toml, CMakeLists, .iss, VERSION...)")
    if version and not re.fullmatch(r"\d+\.\d+\.\d+([-+][\w.]+)?", version):
        W(f"semver: '{version}' is not X.Y.Z")

    # 2. release notes
    notes = next((os.path.join(root, f) for f in os.listdir(root) if re.match(r"(CHANGELOG|CHANGES|RELEASE[_-]?NOTES|HISTORY)(\.md|\.txt)?$", f, re.I)), None)
    if not notes:
        F("changelog: no CHANGELOG.md / RELEASE_NOTES.md")
    elif version:
        t = open(notes, encoding="utf-8").read()
        m = re.search(rf"(?m)^#+.*\bv?{re.escape(version)}\b.*$", t)
        if not m:
            F(f"changelog: {os.path.basename(notes)} has no entry for {version} (top entry: {(re.search(r'(?m)^#{2,} .*', t) or [''])[0].strip()[:40]})")
        else:
            level = len(m.group(0)) - len(m.group(0).lstrip("#"))
            nxt = re.search(rf"(?m)^#{{1,{level}}} ", t[m.end():])        # next entry, not its own subheadings
            body = t[m.end():m.end() + nxt.start()] if nxt else t[m.end():]
            if not re.search(r"\w", body):
                F(f"changelog: the {version} entry is empty")
            if re.search(r"\bTODO\b|\bTBD\b|작성 예정", body):
                F(f"changelog: the {version} entry still has TODO/TBD")

    # 3. artifacts, names, checksums
    if not arts:
        F(f"artifact: nothing in {dist}")
    for a in arts:
        if version and version not in a:
            F(f"artifact: {a} does not carry {version} in its name (stale build or unversioned download)")
    if write_sums and arts:
        with open(os.path.join(dist, "SHA256SUMS.txt"), "w") as f:
            for a in arts:
                f.write(f"{hashlib.sha256(open(os.path.join(dist, a), 'rb').read()).hexdigest()}  {a}\n")
        print("wrote SHA256SUMS.txt")
    sums = next((os.path.join(dist, f) for f in os.listdir(dist) if re.match(r"SHA256SUMS", f)), None) if os.path.isdir(dist) else None
    if arts and not sums:
        W("checksum: no SHA256SUMS; customers cannot check the download")
    elif sums:
        listed = {}
        for line in open(sums, encoding="utf-8"):
            parts = line.split()
            if len(parts) >= 2:
                listed[parts[-1].lstrip("*")] = parts[0].lower()
        for a in arts:
            h = hashlib.sha256(open(os.path.join(dist, a), "rb").read()).hexdigest()
            if a not in listed:
                F(f"checksum: {a} is not in {os.path.basename(sums)}")
            elif listed[a] != h:
                F(f"checksum: {a} does not match {os.path.basename(sums)} (rebuilt after hashing?)")

    # 4. what is inside
    for a in arts:
        p = os.path.join(dist, a)
        items = members(p)
        names = [n for n, _ in items]
        is_archive = len(items) > 1 or names[0] != a
        bad_secret, junk, absp = set(), set(), set()
        for n, data in items:
            if SECRET_NAMES.search(n.rstrip("/")):
                bad_secret.add(n)
            if JUNK.search(n):
                junk.add(re.sub(r"(__pycache__|node_modules)/.*", r"\1/", n))
            if re.search(r"(^|/)\.git/", n):
                F(f"vcs: {a} contains a .git folder ({n.split('.git/')[0]}.git/)")
            if data and len(data) < 5_000_000:
                txt = data.decode("utf-8", errors="ignore")
                if SECRET_TEXT.search(txt):
                    bad_secret.add(n)
                mm = ABS_PATH.search(txt) or ABS_PATH.search(data.decode("utf-16-le", errors="ignore"))
                if mm:
                    absp.add(f"{n}: {mm.group(0)}")
            is_pe, signed, _ = pe_info(data) if data[:2] == b"MZ" else (False, False, None)
            if is_pe and not signed:
                (F if expect_signed else W)(f"signature: {a}{'' if n == a else ' / ' + n} has no certificate table (unsigned; SmartScreen will warn)")
            elif is_pe and signed:
                print(f"  {a}{'' if n == a else ' / ' + n}: certificate table present (validity: signtool verify /pa)")
        for s in sorted(bad_secret):
            F(f"secret: {a} contains {s}")
        if junk:
            W(f"junk: {a} contains {', '.join(sorted(junk)[:5])}")
        for x in sorted(absp)[:3]:
            W(f"abs-path: {a} / {x}")
        if is_archive and not any(re.search(r"(^|/)(LICEN[CS]E|COPYING|NOTICE)(\.\w+)?$", n, re.I) for n in names):
            W(f"license: {a} has no LICENSE / NOTICE inside")
        print(f"  {a}: {len(items)} item(s), {os.path.getsize(p):,} bytes")

    # 5. size against the previous release
    if prev and os.path.isdir(prev):
        strip = lambda n: re.sub(r"\d+\.\d+\.\d+([-+][\w.]+)?", "X", n)
        old = {strip(f): os.path.getsize(os.path.join(prev, f)) for f in os.listdir(prev)}
        for a in arts:
            o = old.get(strip(a))
            n = os.path.getsize(os.path.join(dist, a))
            if o and n > o * 1.25:
                W(f"size: {a} grew {100 * (n / o - 1):.0f}% ({o:,} -> {n:,} bytes)")

    # 6. smoke install
    if install:
        for a in arts:
            if a.endswith((".zip", ".tar.gz", ".tgz")) or "{artifact}" not in install:
                tmp = tempfile.mkdtemp(prefix="release-check-")
                cmd = install.replace("{artifact}", os.path.abspath(os.path.join(dist, a))).replace("{tmp}", tmp)
                r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=600)
                out = (r.stdout + r.stderr).strip()
                print(f"  install {a}: exit {r.returncode}, output: {out.splitlines()[-1][:60] if out else '(none)'}")
                if r.returncode != 0:
                    F(f"install: {a} smoke install failed (exit {r.returncode}): {out[-120:]}")
                elif version and version not in out:
                    F(f"install: {a} installed, but it reports '{out[-40:]}', not {version}")
                shutil.rmtree(tmp, ignore_errors=True)
                break

    for w in dict.fromkeys(warns):
        print(f"[WARN] {w}")
    for f in dict.fromkeys(fails):
        print(f"[FAIL] {f}")
    print(f"result: {'FAIL' if fails else 'PASS'} ({len(set(fails))} fail, {len(set(warns))} warn)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
