"""Show the ranked UV seam samples in Blender with cancellable local markers."""
import json
import sys
from pathlib import Path

import bpy

root = Path(__file__).resolve().parents[1]
if bpy.data.filepath:
    raise ValueError("Use a fresh Blender session")
report = json.loads((root/"docs/sample.json").read_text())
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(root/"examples/textured.glb"))
added = list(set(bpy.data.objects) - before)
for ob in before:
    if ob.type == "MESH":
        ob.hide_set(True)
        ob.hide_render = True
group = bpy.data.collections.new("Suspect cuts")
bpy.context.scene.collection.children.link(group)
paint = bpy.data.materials.new("Review")
paint.diffuse_color = (1, .045, .006, 1)
paint.use_nodes = True
shader = paint.node_tree.nodes.get("Principled BSDF")
shader.inputs["Base Color"].default_value = (1.0,.015,.009,1)
shader.inputs["Emission Color"].default_value = (1.0,.035,.004,1)
shader.inputs["Emission Strength"].default_value = .85
for i, row in enumerate(report["largest_brown_deltas"], 1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=.016, location=row["position"])
    dot = bpy.context.object
    dot.name = "Cut %02d  RGB %.3f" % (i,row["rgb_delta"])
    dot.show_in_front = True
    dot.data.materials.append(paint)
    for c in list(dot.users_collection):
        c.objects.unlink(dot)
    group.objects.link(dot)
bpy.ops.object.select_all(action='DESELECT')
for ob in added:
    ob.select_set(True)
bpy.context.view_layer.objects.active = added[0]
for area in bpy.context.screen.areas if bpy.context.screen else []:
    if area.type=="VIEW_3D":
        area.spaces.active.shading.type = "MATERIAL"
        area.spaces.active.region_3d.view_distance = 1.8
print("Marked",len(group.objects),"positions. Toggle Suspect cuts to compare.")
