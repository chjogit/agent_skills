"""Build examples/before.blend and examples/after.blend (same three props, two ways of modelling).
Usage: python examples/make_scenes.py   (pip install bpy)  or  blender -b -P examples/make_scenes.py"""
import os
import bpy  # bpy first: the pip module only exposes bmesh after it loads
import bmesh

HERE = os.path.dirname(os.path.abspath(__file__))


def new_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def link(scene, name, bm, x):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location.x = x
    scene.collection.objects.link(ob)
    return ob


def before():
    sc = new_scene()
    # rigged arm: cylinder closed with 16-sided n-gon caps, no loops at the elbow
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=16, radius1=0.3, radius2=0.3, depth=2)
    link(sc, "Arm", bm, -2.2).modifiers.new("Rig", "ARMATURE")
    # ground: subdivision applied by hand, 25,600 faces with no way back
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=160, y_segments=160, size=0.9)
    link(sc, "Ground", bm, 0)
    # fin: three faces on one edge, plus a stray vertex
    bm = bmesh.new()
    v = [bm.verts.new(c) for c in [(0, 0, -0.6), (0, 0, 0.6), (0.6, 0, 0), (-0.4, 0.4, 0), (-0.4, -0.4, 0)]]
    for t in [(0, 1, 2), (0, 1, 3), (0, 1, 4)]:
        bm.faces.new([v[i] for i in t])
    bm.verts.new((0, 0, 1.2))
    link(sc, "Fin", bm, 2.2)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "before.blend"))


def after():
    sc = new_scene()
    # rigged arm: quads only, edge loops stacked where it bends
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=(0.5, 0.5, 2), verts=bm.verts)
    vertical = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 1]
    bmesh.ops.subdivide_edges(bm, edges=vertical, cuts=6, use_grid_fill=True)
    arm = link(sc, "Arm", bm, -2.2)
    arm.modifiers.new("Smooth", "SUBSURF").levels = 1
    arm.modifiers.new("Rig", "ARMATURE")
    # ground: 10x10 cage, the detail stays a live Subdivision modifier
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=10, y_segments=10, size=0.9)
    g = link(sc, "Ground", bm, 0)
    g.modifiers.new("Detail", "SUBSURF").levels = 2
    # fin: one clean quad panel, thickness is a live Solidify modifier
    bm = bmesh.new()
    v = [bm.verts.new(c) for c in [(0, 0, -0.6), (0.6, 0, 0), (0, 0, 0.6), (-0.4, 0, 0)]]
    bm.faces.new(v)
    link(sc, "Fin", bm, 2.2).modifiers.new("Thickness", "SOLIDIFY").thickness = 0.05
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "after.blend"))


before()
after()
