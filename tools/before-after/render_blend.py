"""Render a .blend as a shaded preview with the base-mesh wireframe on top (Workbench, no GPU window).
Usage: python render_blend.py scene.blend out.png [width height]   (pip install bpy)"""
import math
import sys

import bpy

src, out = sys.argv[1], sys.argv[2]
w, h = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (1200, 560)
bpy.ops.wm.open_mainfile(filepath=src)
sc = bpy.context.scene
for o in [o for o in sc.objects if o.type == "MESH"]:
    o.color = (0.80, 0.78, 0.74, 1)
    wire = o.copy()
    wire.modifiers.clear()
    m = wire.modifiers.new("wire", "WIREFRAME")
    m.thickness, m.use_even_offset = 0.018, True
    wire.color = (0.10, 0.10, 0.12, 1)
    sc.collection.objects.link(wire)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.location = (0, -6.4, 4.6)
cam.rotation_euler = (math.radians(56), 0, 0)
cam.data.lens = 38
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading
sh.light, sh.color_type, sh.show_shadows = "STUDIO", "OBJECT", False
sh.background_type = "VIEWPORT"
sh.background_color = (0.93, 0.92, 0.90)
sc.render.resolution_x, sc.render.resolution_y = w, h
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
