#!/usr/bin/env python3
"""
Blender 4.x / 5.x One-Click Scene Importer — Bhojtal (VIP Road & Statue of Raja Bhoj, Bhopal)

Usage:
  1. Open Blender -> Scripting workspace -> Open this file -> Run Script
  OR via CLI:
  blender --python /path/to/bhopal-bhojtal-3d-pack/scripts/blender_import_bhojtal.py

What it builds:
  - Metric scene (meters, +X East, +Y North, +Z Up, Upper Lake water at Z=0.0)
  - 2,016m x 2,016m displaced 253x253 Terrain from the 16-bit SRTM DEM heightmap
  - Greybox OBJ blockout (VIP Road, Raja Bhoj Setu, bastion, statue placeholder, OSM buildings)
    with the low-res OBJ Terrain hidden in favor of the displaced 253x253 mesh
  - Starter Principled BSDF materials + Nishita Sunset Sky matching Photo #1
  - 5 cameras (Cam_01_Sunset_Hero .. Cam_05_VIPRoad_Causeway) linked to the full-res
    Wikimedia Commons reference photos as semi-transparent camera background images
"""

import json
import math
import os
import bpy
from mathutils import Vector

# Fallback path if Blender runs the script from a copied text datablock without __file__
PACK_DIR_FALLBACK = r"/home/antigravity/bhopal-bhojtal-3d-pack"

if "__file__" in globals():
    _here = os.path.dirname(os.path.abspath(__file__))
    PACK_DIR = os.path.abspath(os.path.join(_here, ".."))
else:
    PACK_DIR = PACK_DIR_FALLBACK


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
    sky.sky_type = "NISHITA"
    sky.sun_disc = True
    # Feb 13 sunset over Bhojtal (~256 deg WSW, low elevation ~3.5 deg) matching Photo #1
    sky.sun_elevation = math.radians(3.5)
    sky.sun_rotation = math.radians(254.0)
    sky.air_density = 1.6
    sky.dust_density = 2.8
    sky.ozone_density = 1.8
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def main():
    meta_path = os.path.join(PACK_DIR, "terrain", "terrain_metadata.json")
    local_path = os.path.join(PACK_DIR, "osm", "bhojtal_local_meters.json")
    obj_path = os.path.join(PACK_DIR, "blockout", "bhojtal_scene_blockout.obj")
    hm_path = os.path.join(PACK_DIR, "terrain", "bhojtal_heightmap_ue5_253x253_16bit.png")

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

    # 1. High-res 253x253 displaced Terrain from 16-bit PNG
    bl_cfg = meta["blender"]
    plane_size = bl_cfg["plane_size_m"]
    bpy.ops.mesh.primitive_plane_add(size=plane_size, location=(0.0, 0.0, 0.0))
    terrain_obj = bpy.context.active_object
    terrain_obj.name = "Bhojtal_Terrain_253x253"
    move_to_collection(terrain_obj, col_env)

    bpy.ops.object.mode_set(mode="EDIT")
    # 252 cuts -> 253x253 vertices (matches UE5 Landscape exactly!)
    bpy.ops.mesh.subdivide(number_cuts=int(bl_cfg["subdivisions"]) - 1)
    bpy.ops.object.mode_set(mode="OBJECT")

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

        ref_abs = os.path.join(PACK_DIR, cam_info["reference_file"])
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

    # 5. Sunset Nishita Sky
    setup_nishita_sunset()
    print(f"[Bhojtal] Import complete from: {PACK_DIR}")
    print(f"[Bhojtal] Active camera: {scene.camera.name if scene.camera else 'None'}")
    print(f"[Bhojtal] Terrain 253x253 displace strength={bl_cfg['displace_strength_m']}m midlevel={bl_cfg['displace_midlevel']}")


if __name__ == "__main__":
    main()
