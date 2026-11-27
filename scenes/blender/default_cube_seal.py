"""The "RENDERED LOCALLY" stamp's seal: Blender's default cube, triangulated, as the default camera sees it.

    blender -b --factory-startup --python scenes/blender/default_cube_seal.py

No render, no GPU: it opens the factory startup scene, adds a Triangulate modifier to "Cube" with its default
settings, and projects the evaluated mesh's edges through "Camera". An edge is kept if it borders a face that faces
the camera. Writes video/src/data/default_cube.json (points in the camera frame, 0-1, y down), drawn by Animatic.jsx.
"""
import json
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view

REPO = Path(__file__).resolve().parents[2]
scene = bpy.context.scene
cube, cam = bpy.data.objects["Cube"], bpy.data.objects["Camera"]
mod = cube.modifiers.new("Triangulate", "TRIANGULATE")
dg = bpy.context.evaluated_depsgraph_get()
me = cube.evaluated_get(dg).to_mesh()
mw = cube.matrix_world
eye = cam.matrix_world.translation
front = set()
for p in me.polygons:
    c = mw @ p.center
    n = (mw.to_3x3() @ p.normal).normalized()
    if n.dot(eye - c) > 0:
        front.add(p.index)
edge_faces = {}
for p in me.polygons:
    for k in p.edge_keys:
        edge_faces.setdefault(k, []).append(p.index)
pts = {}
for v in me.vertices:
    q = world_to_camera_view(scene, cam, mw @ v.co)
    pts[v.index] = [round(q.x, 5), round(1 - q.y, 5)]
edges = []
for k, fs in sorted(edge_faces.items()):
    if any(f in front for f in fs):
        quad_edge = len(fs) == 2 and abs(me.polygons[fs[0]].normal.dot(me.polygons[fs[1]].normal) - 1) < 1e-6
        edges.append({"v": list(k), "diagonal": quad_edge})
out = {"method": __doc__.split("\n\n")[0] + " " + __doc__.split("\n\n")[2].replace("\n", " "),
       "blender": bpy.app.version_string, "quad_method": mod.quad_method, "ngon_method": mod.ngon_method,
       "camera": {"location": [round(x, 4) for x in cam.location], "rotation_deg": [round(x * 57.29578, 3) for x in cam.rotation_euler],
                  "lens_mm": cam.data.lens, "resolution": [scene.render.resolution_x, scene.render.resolution_y]},
       "triangles": len(me.polygons), "front_faces": len(front), "points": pts, "edges": edges}
(REPO / "video/src/data/default_cube.json").write_text(json.dumps(out, indent=1))
print(json.dumps({k: v for k, v in out.items() if k not in ("points", "edges")}), len(edges), "edges")
