#!/usr/bin/env python3
"""
Blender 4.x / 5.x One-Click Scene Importer — Bhojtal (VIP Road & Statue of Raja Bhoj, Bhopal)

Usage:
  1. Open Blender -> Scripting workspace -> Open this file -> Run Script
  OR via CLI (macOS):
  /Applications/Blender.app/Contents/MacOS/Blender --python bhopal/bhojtal/scripts/blender_import_bhojtal.py
  (Override pack location anytime with BHOJTAL_PACK_DIR=/path/to/bhopal/bhojtal)

What it builds:
  - Metric scene (meters, +X East, +Y North, +Z Up, Upper Lake water at Z=0.0)
  - 2,016m x 2,016m displaced 253x253 Terrain from the 16-bit SRTM DEM heightmap
  - Greybox OBJ blockout (VIP Road, Raja Bhoj Setu, bastion, statue placeholder, OSM buildings)
    with the low-res OBJ Terrain hidden in favor of the displaced 253x253 mesh
  - Starter Principled BSDF materials + Blender 4.x/5.x safe sunset sky matching Photo #1
  - Apple Silicon Metal + MetalRT + GPU OpenImageDenoise defaults (on macOS) and 5 km viewport clip
  - 5 cameras (Cam_01_Sunset_Hero .. Cam_05_VIPRoad_Causeway) linked to the full-res
    Wikimedia Commons reference photos as semi-transparent camera background images
"""

import json
import math
import os
import sys
import bpy
from mathutils import Vector


def _is_valid_pack_dir(path):
    return bool(path) and os.path.isfile(os.path.join(path, "terrain", "terrain_metadata.json"))


def resolve_pack_dir():
    candidates = []

    # 1. Explicit environment variable override
    env_dir = os.environ.get("BHOJTAL_PACK_DIR")
    if env_dir:
        candidates.append(os.path.abspath(os.path.expanduser(env_dir)))

    # 2. Script location when invoked via CLI or file path
    if "__file__" in globals():
        script_path = os.path.abspath(__file__)
        if os.path.isfile(script_path):
            candidates.append(os.path.abspath(os.path.join(os.path.dirname(script_path), "..")))

    # 3. Active Text Editor datablock when run inside Blender UI
    try:
        space = getattr(bpy.context, "space_data", None)
        if space and getattr(space, "type", None) == "TEXT_EDITOR" and getattr(space, "text", None):
            text_fp = bpy.path.abspath(space.text.filepath) if space.text.filepath else ""
            if text_fp and os.path.isfile(text_fp):
                candidates.append(os.path.abspath(os.path.join(os.path.dirname(text_fp), "..")))
    except Exception:
        pass

    # 4. Any loaded text datablock referencing blender_import_bhojtal.py
    try:
        for txt in bpy.data.texts:
            raw_fp = getattr(txt, "filepath", "")
            if raw_fp and raw_fp.replace("\\", "/").endswith("blender_import_bhojtal.py"):
                resolved_fp = bpy.path.abspath(raw_fp)
                if os.path.isfile(resolved_fp):
                    candidates.append(os.path.abspath(os.path.join(os.path.dirname(resolved_fp), "..")))
    except Exception:
        pass

    # 5. Saved .blend file located inside bhopal/bhojtal or bhopal/bhojtal/scenes
    blend_fp = getattr(bpy.data, "filepath", "")
    if blend_fp:
        blend_dir = os.path.dirname(os.path.abspath(blend_fp))
        candidates.append(blend_dir)
        candidates.append(os.path.abspath(os.path.join(blend_dir, "..")))

    # 6. Default repo clone location under home directory
    candidates.append(os.path.expanduser("~/photorealistic-worlds/bhopal/bhojtal"))

    seen = set()
    for candidate in candidates:
        norm = os.path.normpath(candidate)
        if norm in seen:
            continue
        seen.add(norm)
        if _is_valid_pack_dir(norm):
            return norm

    raise FileNotFoundError(
        "Could not locate the Bhojtal reference pack (missing terrain/terrain_metadata.json). "
        "Run via `blender --python bhopal/bhojtal/scripts/blender_import_bhojtal.py` "
        "or set the BHOJTAL_PACK_DIR environment variable to your bhopal/bhojtal folder."
    )


def get_or_create_collection(name, parent=None):
    if name in bpy.data.collections:
        col = bpy.data.collections[name]
    else:
        col = bpy.data.collections.new(name)
        target_parent = parent if parent else bpy.context.scene.collection
        target_parent.children.link(col)
    return col


def move_to_collection(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def make_bsdf_material(name, base_color, roughness=0.6, metallic=0.0, ior=1.45, bump_scale=None):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (400, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (100, 0)
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = ior
    if bump_scale is not None:
        tex_coord = nt.nodes.new("ShaderNodeTexCoord")
        tex_coord.location = (-600, -180)
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.location = (-380, -180)
        noise.inputs["Scale"].default_value = bump_scale
        noise.inputs["Detail"].default_value = 6.0
        bump = nt.nodes.new("ShaderNodeBump")
        bump.location = (-160, -180)
        bump.inputs["Strength"].default_value = 0.08
        bump.inputs["Distance"].default_value = 0.05
        nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def setup_nishita_sunset():
    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("Bhojtal_Sunset_World")
        bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    out.location = (400, 0)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.location = (160, 0)
    bg.inputs["Strength"].default_value = 0.85
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.location = (-140, 0)

    # Blender 5.0+ renamed NISHITA to MULTIPLE_SCATTERING / SINGLE_SCATTERING
    valid_sky_types = {item.identifier for item in sky.bl_rna.properties["sky_type"].enum_items}
    for candidate in ("MULTIPLE_SCATTERING", "SINGLE_SCATTERING", "NISHITA"):
        if candidate in valid_sky_types:
            sky.sky_type = candidate
            break

    # Feb 13 sunset over Bhojtal (~256 deg WSW, low elevation ~3.5 deg) matching Photo #1
    sky_params = {
        "sun_disc": True,
        "sun_elevation": math.radians(3.5),
        "sun_rotation": math.radians(254.0),
        "air_density": 1.6,
        "dust_density": 2.8,
        "ozone_density": 1.8,
    }
    for attr, val in sky_params.items():
        if hasattr(sky, attr):
            setattr(sky, attr, val)

    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def configure_render_and_viewport(scene):
    try:
        scene.render.engine = "CYCLES"
    except Exception as exc:
        print(f"[Bhojtal] Warning: could not set render engine to CYCLES: {exc}")

    if sys.platform == "darwin":
        try:
            cycles_addon = bpy.context.preferences.addons.get("cycles")
            if cycles_addon is not None:
                prefs = cycles_addon.preferences
                prefs.compute_device_type = "METAL"
                if hasattr(prefs, "get_devices"):
                    prefs.get_devices()
                for device in getattr(prefs, "devices", ()):
                    device.use = device.type != "CPU"
                if hasattr(prefs, "use_metalrt"):
                    prefs.use_metalrt = True
            if hasattr(scene.cycles, "use_metalrt"):
                scene.cycles.use_metalrt = True
            scene.cycles.device = "GPU"
            scene.cycles.use_denoising = True
            scene.cycles.samples = 96
            scene.cycles.preview_samples = 32
        except Exception as exc:
            print(f"[Bhojtal] Warning: could not configure Cycles Metal defaults: {exc}")

    try:
        screen = getattr(bpy.context, "screen", None)
        if screen is not None:
            for area in screen.areas:
                if area.type == "VIEW_3D":
                    for space in area.spaces:
                        if space.type == "VIEW_3D":
                            space.clip_end = 5000.0
    except Exception as exc:
        print(f"[Bhojtal] Warning: could not adjust 3D viewport clip_end: {exc}")


def clear_default_startup_objects():
    removed = []
    for name in ("Cube", "Camera", "Light"):
        obj = bpy.data.objects.get(name)
        if obj is not None:
            bpy.data.objects.remove(obj, do_unlink=True)
            removed.append(name)
    if removed:
        print(f"[Bhojtal] Removed default startup objects: {removed}")


def main():
    clear_default_startup_objects()
    pack_dir = resolve_pack_dir()
    meta_path = os.path.join(pack_dir, "terrain", "terrain_metadata.json")
    local_path = os.path.join(pack_dir, "osm", "bhojtal_local_meters.json")
    obj_path = os.path.join(pack_dir, "blockout", "bhojtal_scene_blockout.obj")
    hm_path = os.path.join(pack_dir, "terrain", "bhojtal_heightmap_ue5_253x253_16bit.png")

    with open(meta_path, "r", encoding="utf-8") as f:
        meta = json.load(f)
    with open(local_path, "r", encoding="utf-8") as f:
        local_data = json.load(f)

    # Units: metric
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    col_cams = get_or_create_collection("00_Cameras")
    col_env = get_or_create_collection("01_Terrain_Water")
    col_block = get_or_create_collection("02_Blockout")
    col_lm = get_or_create_collection("03_Landmarks")

    # Materials
    mat_terrain = make_bsdf_material("Bhojtal_Terrain", (0.14, 0.21, 0.11), roughness=0.92)
    mat_water = make_bsdf_material("Bhojtal_Water", (0.02, 0.08, 0.12), roughness=0.05, metallic=0.0, ior=1.333, bump_scale=120.0)
    mat_road = make_bsdf_material("VIPRoad_Asphalt", (0.09, 0.09, 0.10), roughness=0.78)
    mat_bridge = make_bsdf_material("RajaBhojSetu_Concrete", (0.58, 0.58, 0.60), roughness=0.72)
    mat_bastion = make_bsdf_material("Bastion_BasaltStone", (0.14, 0.11, 0.10), roughness=0.88, bump_scale=25.0)
    mat_statue = make_bsdf_material("RajaBhoj_Bronze", (0.20, 0.16, 0.10), roughness=0.38, metallic=0.88)
    mat_buildings = make_bsdf_material("Bhopal_BuildingMassing", (0.48, 0.45, 0.40), roughness=0.85)

    # 1. High-res 253x253 displaced Terrain from 16-bit PNG (252 quads -> 253x253 verts, avoids 100-cut subdivide cap)
    bl_cfg = meta["blender"]
    plane_size = bl_cfg["plane_size_m"]
    grid_x = int(bl_cfg["subdivisions"])
    grid_y = int(bl_cfg["subdivisions"])
    bpy.ops.mesh.primitive_grid_add(
        x_subdivisions=grid_x,
        y_subdivisions=grid_y,
        size=plane_size,
        calc_uvs=True,
        location=(0.0, 0.0, 0.0),
    )
    terrain_obj = bpy.context.active_object
    terrain_obj.name = "Bhojtal_Terrain_253x253"
    move_to_collection(terrain_obj, col_env)

    tex = bpy.data.textures.new("Bhojtal_DEM_16bit", type="IMAGE")
    img = bpy.data.images.load(hm_path, check_existing=True)
    img.colorspace_settings.name = bl_cfg.get("color_space", "Non-Color")
    tex.image = img
    tex.extension = "EXTEND"

    disp = terrain_obj.modifiers.new(name="DEM_Displace", type="DISPLACE")
    disp.texture = tex
    disp.texture_coords = "UV"
    disp.strength = float(bl_cfg["displace_strength_m"])
    disp.mid_level = float(bl_cfg["displace_midlevel"])
    terrain_obj.data.materials.append(mat_terrain)
    bpy.ops.object.shade_smooth()

    # 2. Import OBJ blockout
    before_objs = set(bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=obj_path, forward_axis="Y", up_axis="Z")
    new_objs = [o for o in bpy.data.objects if o not in before_objs]

    mat_map = {
        "UpperLakeWater": (mat_water, col_env),
        "VIPRoad": (mat_road, col_block),
        "RajaBhojSetu": (mat_bridge, col_block),
        "Buildings": (mat_buildings, col_block),
        "RajaBhojBastion": (mat_bastion, col_lm),
        "RajaBhojStatuePlaceholder": (mat_statue, col_lm),
    }

    for obj in new_objs:
        # Hide the low-res OBJ terrain in favor of the displaced 253x253 mesh
        if obj.name.startswith("Terrain"):
            obj.hide_viewport = True
            obj.hide_render = True
            move_to_collection(obj, col_env)
            continue
        for key, (mat, col) in mat_map.items():
            if obj.name.startswith(key):
                move_to_collection(obj, col)
                obj.data.materials.clear()
                obj.data.materials.append(mat)
                break

    # 3. Landmark empties
    for lm in local_data["landmarks"]:
        empty = bpy.data.objects.new(f"LM_{lm['id']}", None)
        empty.empty_display_type = "PLAIN_AXES"
        empty.empty_display_size = 6.0
        empty.location = tuple(lm["blender_xyz_m"])
        col_lm.objects.link(empty)

    # 4. 5 Reference-aligned cameras with semi-transparent background images
    hero_cam = None
    for cam_info in local_data["camera_presets"]:
        cam_data = bpy.data.cameras.new(cam_info["id"])
        cam_data.lens = float(cam_info["focal_length_mm"])
        cam_data.clip_start = 0.2
        cam_data.clip_end = 5000.0
        cam_obj = bpy.data.objects.new(cam_info["id"], cam_data)
        pos = Vector(cam_info["blender_pos_m"])
        tgt = Vector(cam_info["blender_target_m"])
        cam_obj.location = pos
        direction = tgt - pos
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        col_cams.objects.link(cam_obj)

        ref_abs = os.path.join(pack_dir, cam_info["reference_file"])
        if os.path.exists(ref_abs):
            cam_data.show_background_images = True
            bg = cam_data.background_images.new()
            bg.image = bpy.data.images.load(ref_abs, check_existing=True)
            bg.alpha = 0.35
            bg.display_depth = "FRONT"
            bg.frame_method = "FIT"

        if cam_info["id"] == "Cam_01_Sunset_Hero":
            hero_cam = cam_obj

    if hero_cam is not None:
        scene.camera = hero_cam

    # 5. Sunset Sky (Blender 4.x/5.x safe) + macOS Metal / viewport clip defaults
    setup_nishita_sunset()
    configure_render_and_viewport(scene)
    n_verts = len(terrain_obj.data.vertices)
    n_polys = len(terrain_obj.data.polygons)
    print(f"[Bhojtal] Import complete from: {pack_dir}")
    print(f"[Bhojtal] Active camera: {scene.camera.name if scene.camera else 'None'}")
    print(f"[Bhojtal] Terrain {n_verts} verts / {n_polys} quads (253x253) displace strength={bl_cfg['displace_strength_m']}m midlevel={bl_cfg['displace_midlevel']}")


if __name__ == "__main__":
    main()
