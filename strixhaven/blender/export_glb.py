"""
Re-export your edited strixhaven_central.blend directly to strixhaven/assets/central_campus.glb.

Usage:
    /path/to/blender strixhaven/blender/strixhaven_central.blend --background --python strixhaven/blender/export_glb.py
"""

import os
import bpy

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
GLB_OUT = os.path.join(PROJECT_DIR, "assets", "central_campus.glb")

os.makedirs(os.path.dirname(GLB_OUT), exist_ok=True)

export_kwargs = dict(
    filepath=GLB_OUT,
    export_format="GLB",
    use_selection=False,
    export_apply=True,
    export_cameras=False,
    export_lights=False,
    export_yup=True,
)

try:
    bpy.ops.export_scene.gltf(**export_kwargs, export_draco_mesh_compression_enable=True)
except TypeError:
    bpy.ops.export_scene.gltf(**export_kwargs)

print(f"[Strixhaven] Re-exported GLB -> {GLB_OUT}")
