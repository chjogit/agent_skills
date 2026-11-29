"""Blender scene budget and hygiene check. Runs inside Blender (no GUI needed).

Usage:
  blender -b scene.blend --python-exit-code 1 -P blend_budget.py -- [--max-tris 100000] [--max-mats 10] [--max-tex 2048]
  python blend_budget.py scene.blend -- [...]        (with the 'bpy' pip module)
Defaults suit a real-time asset (Unity / web). Raise them for offline renders.

Checks:
  - total and per-object triangle count after modifiers (top 10 printed)
  - material count and materials without users
  - texture images larger than --max-tex, non power-of-two sizes, missing image files
  - objects with unapplied scale or rotation (breaks Unity import and physics)
  - data blocks with zero users (orphans that bloat the file)
Exit code 0 = pass, 1 = fail (Blender returns it with --python-exit-code 1).
"""
import sys

import bpy


def opt(args, name, default):
    if name in args:
        return int(args[args.index(name) + 1])
    return default


def open_file_if_given():
    if bpy.data.filepath:
        return
    for a in sys.argv[1:]:
        if a == "--":
            break
        if a.endswith(".blend"):
            bpy.ops.wm.open_mainfile(filepath=a)
            return


def main():
    open_file_if_given()
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    max_tris, max_mats, max_tex = opt(args, "--max-tris", 100000), opt(args, "--max-mats", 10), opt(args, "--max-tex", 2048)
    fails, warns = [], []
    dg = bpy.context.evaluated_depsgraph_get()
    per = []
    for ob in bpy.context.scene.objects:
        if ob.type != "MESH" or ob.hide_render:
            continue
        me = ob.evaluated_get(dg).to_mesh()
        tris = sum(len(p.vertices) - 2 for p in me.polygons)
        ob.evaluated_get(dg).to_mesh_clear()
        per.append((tris, ob.name))
        if any(abs(s - 1) > 1e-4 for s in ob.scale) or any(abs(r) > 1e-4 for r in ob.rotation_euler):
            warns.append(f"unapplied transform: {ob.name} (Ctrl+A > Rotation & Scale)")
    total = sum(t for t, _ in per)
    print(f"triangles: {total:,} (budget {max_tris:,})")
    for t, n in sorted(per, reverse=True)[:10]:
        print(f"  {t:>10,}  {n}")
    if total > max_tris:
        fails.append(f"triangles {total:,} > {max_tris:,}")
    used = [m for m in bpy.data.materials if m.users > 0]
    print(f"materials in use: {len(used)} (budget {max_mats})")
    if len(used) > max_mats:
        fails.append(f"materials {len(used)} > {max_mats}")
    for img in bpy.data.images:
        if img.source != "FILE":
            continue
        if not img.has_data and not img.packed_file:
            try:
                img.reload()
            except RuntimeError:  # file missing on disk: reported below as a missing texture
                pass
        w, h = img.size
        if w == 0:
            fails.append(f"missing texture file: {img.name} ({img.filepath})")
            continue
        if max(w, h) > max_tex:
            fails.append(f"texture {img.name} {w}x{h} > {max_tex}")
        if w & (w - 1) or h & (h - 1):
            warns.append(f"non power-of-two texture: {img.name} {w}x{h}")
    for coll in ("meshes", "materials", "images", "node_groups", "actions"):
        orphans = [d.name for d in getattr(bpy.data, coll) if d.users == 0 and not d.use_fake_user]
        if orphans:
            warns.append(f"orphan {coll}: {len(orphans)} (File > Clean Up > Purge)")
    for w in warns:
        print(f"[WARN] {w}")
    for f in fails:
        print(f"[FAIL] {f}")
    print("result:", "FAIL" if fails else "PASS")
    if fails:
        sys.exit(1)


main()
