"""Blender topology and non-destructive workflow check. Runs inside Blender (no GUI needed).

Usage:
  blender -b scene.blend --python-exit-code 1 -P blend_topology.py -- [--deform Body,Face] [--dense 20000]
  python blend_topology.py scene.blend -- [...]        (with the 'bpy' pip module)

Function-matching topology
  - deforming meshes (armature modifier or parent, shape keys, or listed in --deform):
      n-gons FAIL, triangles over 10% of faces WARN, poles with 6+ edges WARN
  - every mesh: edges shared by 3+ faces (non-manifold) FAIL, loose vertices/edges WARN,
    zero-area faces WARN, n-gons over 10% of faces on static meshes WARN
Non-destructive workflow
  - dense mesh (>= --dense faces) with no modifiers or geometry nodes WARN: the generator was probably applied
  - Subdivision render levels above 3 WARN
  - prints the live stack: modifiers and geometry-node groups per object
Exit code 0 = pass, 1 = fail.
"""
import sys

import bpy  # bpy first: the pip module only exposes bmesh after it loads
import bmesh


def args_after_dash():
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def open_file_if_given():
    if bpy.data.filepath:
        return
    for a in sys.argv[1:]:
        if a == "--":
            break
        if a.endswith(".blend"):
            bpy.ops.wm.open_mainfile(filepath=a)
            return


def is_deforming(ob, named):
    if ob.name in named:
        return True
    if any(m.type == "ARMATURE" for m in ob.modifiers):
        return True
    if ob.parent and ob.parent.type == "ARMATURE":
        return True
    return bool(ob.data.shape_keys)


def main():
    open_file_if_given()
    args = args_after_dash()
    named = set(args[args.index("--deform") + 1].split(",")) if "--deform" in args else set()
    dense = int(args[args.index("--dense") + 1]) if "--dense" in args else 20000
    fails, warns = [], []
    print(f"{'object':<24} {'faces':>8} {'ngon':>6} {'tri':>6} {'pole6+':>7}  stack")
    for ob in bpy.context.scene.objects:
        if ob.type != "MESH":
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        faces = len(bm.faces) or 1
        ngons = sum(1 for f in bm.faces if len(f.verts) > 4)
        tris = sum(1 for f in bm.faces if len(f.verts) == 3)
        poles = sum(1 for v in bm.verts if len(v.link_edges) >= 6)
        nm = sum(1 for e in bm.edges if len(e.link_faces) > 2)
        loose = sum(1 for v in bm.verts if not v.link_edges) + sum(1 for e in bm.edges if not e.link_faces)
        zero = sum(1 for f in bm.faces if f.calc_area() < 1e-10)
        bm.free()
        stack = [m.type.lower() + (f"({m.node_group.name})" if m.type == "NODES" and m.node_group else "") for m in ob.modifiers]
        deform = is_deforming(ob, named)
        print(f"{ob.name[:24]:<24} {len(ob.data.polygons):>8,} {ngons:>6} {tris:>6} {poles:>7}  {', '.join(stack) or '—'}{'  [deforming]' if deform else ''}")
        if nm:
            fails.append(f"{ob.name}: {nm} edges shared by 3+ faces (non-manifold); breaks normals, booleans, baking and printing")
        if loose:
            warns.append(f"{ob.name}: {loose} loose vertices/edges (Mesh > Clean Up > Delete Loose)")
        if zero:
            warns.append(f"{ob.name}: {zero} zero-area faces (Merge by Distance / Degenerate Dissolve)")
        if deform:
            if ngons:
                fails.append(f"{ob.name}: {ngons} n-gons on a deforming mesh; they pinch when it bends. Use quads with edge loops around joints")
            if tris > 0.10 * faces:
                warns.append(f"{ob.name}: triangles are {tris / faces:.0%} of faces on a deforming mesh; keep loops flowing through bends")
            if poles:
                warns.append(f"{ob.name}: {poles} poles with 6+ edges on a deforming mesh; move them off joints and the face's moving areas")
        elif ngons > 0.10 * faces:
            warns.append(f"{ob.name}: n-gons are {ngons / faces:.0%} of faces; fine on flat hard-surface panels, not on curved or subdivided areas")
        if len(ob.data.polygons) >= dense and not ob.modifiers:
            warns.append(f"{ob.name}: {len(ob.data.polygons):,} faces and no modifiers. If Subdivision/Mirror/Array/Bevel was applied, rebuild it as a live modifier or keep the low-poly source")
        for m in ob.modifiers:
            if m.type == "SUBSURF" and m.render_levels > 3:
                warns.append(f"{ob.name}: Subdivision render level {m.render_levels} (> 3 multiplies faces by {4 ** m.render_levels})")
    groups = [g.name for g in bpy.data.node_groups if g.bl_idname == "GeometryNodeTree"]
    live = sum(1 for ob in bpy.context.scene.objects if ob.type == "MESH" and ob.modifiers)
    print(f"live modifier stacks: {live} objects; geometry-node groups: {', '.join(groups) or 'none'}")
    for w in warns:
        print(f"[WARN] {w}")
    for f in fails:
        print(f"[FAIL] {f}")
    print("result:", "FAIL" if fails else "PASS")
    if fails:
        sys.exit(1)


main()
