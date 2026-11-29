"""Build the two example releases of the same product (WarmSaturator) into before/ and after/.
Source files are written as they would sit in a repo; dist/ is what a build would produce.
The .exe files are PE-shaped test stubs (headers and a version string only, no real code or signature):
the checker reads headers, it never runs them.
Usage: python examples/make_examples.py"""
import hashlib, io, json, os, shutil, struct, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))


def pe_stub(version, signed):
    dos = bytearray(0x80); dos[:2] = b"MZ"; struct.pack_into("<I", dos, 0x3C, 0x80)
    coff = b"PE\0\0" + struct.pack("<HHIIIHH", 0x8664, 0, 0, 0, 0, 240, 0x22)
    opt = bytearray(240); struct.pack_into("<H", opt, 0, 0x20B)
    body = bytes(dos) + coff
    ver = ("ProductVersion".encode("utf-16-le") + b"\0\0" + version.encode("utf-16-le") + b"\0\0")
    tail = ver
    if signed:   # certificate table entry pointing at a stub WIN_CERTIFICATE header (presence only, not a valid signature)
        cert_off = len(body) + len(opt) + len(ver)
        struct.pack_into("<II", opt, 112 + 4 * 8, cert_off, 8)
        tail = ver + struct.pack("<IHH", 8, 0x0200, 0x0002)
    return body + bytes(opt) + tail


def zip_bytes(files):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in files.items():
            if name.endswith("/"):
                z.writestr(zipfile.ZipInfo(name), b"")
            else:
                z.writestr(name, data)
    return buf.getvalue()


def write(base, rel, data):
    p = os.path.join(base, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "wb" if isinstance(data, bytes) else "w").write(data)


def main_py(v):
    return f'import sys\nVERSION = "{v}"\nif "--version" in sys.argv:\n    print(f"WarmSaturator {{VERSION}}")\n'


# ---------- before: bumped in two places, built and shipped by hand ----------
b = os.path.join(HERE, "before")
shutil.rmtree(os.path.join(b, "dist"), ignore_errors=True)
write(b, "package.json", json.dumps({"name": "warm-saturator", "version": "1.3.0"}, indent=2) + "\n")
write(b, "CMakeLists.txt", "cmake_minimum_required(VERSION 3.22)\nproject(WarmSaturator VERSION 1.3.0)\n")
write(b, "installer/WarmSaturator.iss", '#define MyAppVersion "1.2.0"\n[Setup]\nAppName=WarmSaturator\nAppVersion={#MyAppVersion}\n')
write(b, "src/warmsat/__init__.py", '__version__ = "1.2.0"\n')
write(b, "CHANGELOG.md", "# Changelog\n\n## 1.2.0\n- 톤 노브 추가\n")
write(b, "dist/WarmSaturator-win64.zip", zip_bytes({
    "app/main.py": main_py("1.2.0"),
    "app/config.json": json.dumps({"presets": "C:\\Users\\chjo\\dev\\warmsat\\presets"}),
    "app/.env": 'LICENSE_API_KEY="sk-live4f9Qz7Lm2Xr8Tn1Vb6Kc3Hd0"\n',
    "app/__pycache__/main.cpython-311.pyc": b"\0" * 64,
    ".DS_Store": b"\0" * 32,
}))
write(b, "dist/WarmSaturator-Setup.exe", pe_stub("1.2.0", signed=False))

# ---------- after: one version, notes, clean archive, checksums, signed installer ----------
a = os.path.join(HERE, "after")
shutil.rmtree(os.path.join(a, "dist"), ignore_errors=True)
V = "1.3.0"
write(a, "package.json", json.dumps({"name": "warm-saturator", "version": V}, indent=2) + "\n")
write(a, "CMakeLists.txt", f"cmake_minimum_required(VERSION 3.22)\nproject(WarmSaturator VERSION {V})\n")
write(a, "installer/WarmSaturator.iss", f'#define MyAppVersion "{V}"\n[Setup]\nAppName=WarmSaturator\nAppVersion={{#MyAppVersion}}\n')
write(a, "src/warmsat/__init__.py", f'__version__ = "{V}"\n')
write(a, "CHANGELOG.md", f"# Changelog\n\n## {V}\n### 추가\n- 출력 게인 오토메이션 20ms 스무딩\n### 수정\n- 96 kHz에서 톤이 밝아지던 문제\n- 바이패스를 켜고 끌 때 위상이 튀던 문제\n### 알려진 문제\n- 없음\n\n## 1.2.0\n- 톤 노브 추가\n")
write(a, f"dist/WarmSaturator-{V}-win64.zip", zip_bytes({
    "app/main.py": main_py(V),
    "app/config.json": json.dumps({"presets": "presets"}),
    "LICENSE.txt": "WarmSaturator license (example)\n",
}))
write(a, f"dist/WarmSaturator-{V}-Setup.exe", pe_stub(V, signed=True))
d = os.path.join(a, "dist")
with open(os.path.join(d, "SHA256SUMS.txt"), "w") as f:
    for name in sorted(os.listdir(d)):
        if name != "SHA256SUMS.txt":
            f.write(f"{hashlib.sha256(open(os.path.join(d, name), 'rb').read()).hexdigest()}  {name}\n")
print("examples: before/dist, after/dist")
