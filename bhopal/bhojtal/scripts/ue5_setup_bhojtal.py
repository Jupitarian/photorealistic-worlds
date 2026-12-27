#!/usr/bin/env python3
"""
Unreal Engine 5.9 Editor Python Setup Script — Bhojtal (VIP Road & Statue of Raja Bhoj, Bhopal)

Usage:
  1. First import terrain/bhojtal_heightmap_ue5_253x253_16bit.png as a Landscape
     (see exact Scale & Location values printed by this script and in README.md).
  2. Import blockout/bhojtal_scene_blockout.obj with Uniform Scale = 100.0
     (convert meters -> cm; place at Location (0,0,0), hiding the low-res OBJ Terrain mesh).
  3. In UE 5.9: Tools -> Execute Python Script... -> select this file.

What this script spawns (all coordinates in UE5 cm: +X East, -Y North, +Z Up):
  - Bhojtal/Landmarks : TargetPoint actors for Statue, Fountain, Gauhar Mahal,
                        Raja Bhoj Setu, Kamla Park, Rani Kamlapati Mahal, Moti Masjid
  - Bhojtal/Cameras   : 5 CineCameraActor cameras calibrated to Photos #1-#5
  - Bhojtal/Water     : 2,016m x 2,016m water reference plane at Z = 0.0
"""

import json
import os
import unreal

def _is_valid_pack_dir(path):
    return bool(path) and os.path.isfile(os.path.join(path, "terrain", "terrain_metadata.json"))


def resolve_pack_dir():
    candidates = []
    env_dir = os.environ.get("BHOJTAL_PACK_DIR")
    if env_dir:
        candidates.append(os.path.abspath(os.path.expanduser(env_dir)))
    if "__file__" in globals():
        script_path = os.path.abspath(__file__)
        if os.path.isfile(script_path):
            candidates.append(os.path.abspath(os.path.join(os.path.dirname(script_path), "..")))
    candidates.append(os.path.expanduser("~/photorealistic-worlds/bhopal/bhojtal"))
    for candidate in candidates:
        norm = os.path.normpath(candidate)
        if _is_valid_pack_dir(norm):
            return norm
    raise FileNotFoundError(
        "Could not locate the Bhojtal reference pack (missing terrain/terrain_metadata.json). "
        "Set BHOJTAL_PACK_DIR to your bhopal/bhojtal directory."
    )


def load_json(pack_dir, rel_path):
    full_path = os.path.join(pack_dir, rel_path)
    with open(full_path, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    pack_dir = resolve_pack_dir()
    meta = load_json(pack_dir, os.path.join("terrain", "terrain_metadata.json"))
    local_data = load_json(pack_dir, os.path.join("osm", "bhojtal_local_meters.json"))
    manifest = load_json(pack_dir, "manifest.json")

    actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

    # 1. Landmark TargetPoints
    for lm in local_data["landmarks"]:
        x, y, z = lm["ue5_xyz_cm"]
        loc = unreal.Vector(float(x), float(y), float(z))
        tp = actor_sub.spawn_actor_from_class(unreal.TargetPoint, loc, unreal.Rotator(0.0, 0.0, 0.0))
        tp.set_actor_label(f"LM_{lm['id']}")
        tp.set_folder_path("Bhojtal/Landmarks")

    # 2. 5 CineCameraActors matching Photos #1-#5
    for cam in local_data["camera_presets"]:
        px, py, pz = cam["ue5_pos_cm"]
        tx, ty, tz = cam["ue5_target_cm"]
        pos = unreal.Vector(float(px), float(py), float(pz))
        tgt = unreal.Vector(float(tx), float(ty), float(tz))
        rot = unreal.MathLibrary.find_look_at_rotation(pos, tgt)

        cine = actor_sub.spawn_actor_from_class(unreal.CineCameraActor, pos, rot)
        cine.set_actor_label(cam["id"])
        cine.set_folder_path("Bhojtal/Cameras")

        cam_comp = cine.get_cine_camera_component()
        if cam_comp is not None:
            cam_comp.current_focal_length = float(cam["focal_length_mm"])
            focus_settings = cam_comp.focus_settings
            focus_settings.focus_method = unreal.CameraFocusMethod.DISABLE

    # 3. Flat Water Reference Plane at Z = 0.0 (swap for UE5 Water Plugin WaterBodyLake later)
    plane_mesh = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Plane")
    water_actor = actor_sub.spawn_actor_from_class(
        unreal.StaticMeshActor,
        unreal.Vector(0.0, 0.0, 0.0),
        unreal.Rotator(0.0, 0.0, 0.0),
    )
    water_actor.set_actor_label("Bhojtal_Water_ReferencePlane_Z0")
    water_actor.set_folder_path("Bhojtal/Water")
    if plane_mesh is not None:
        water_actor.static_mesh_component.set_static_mesh(plane_mesh)
    # Engine BasicShapes/Plane is 100cm x 100cm -> scale 2016 covers 2,016m x 2,016m
    water_actor.set_actor_scale3d(unreal.Vector(2016.0, 2016.0, 1.0))

    ue_cfg = meta["unreal_engine_5_9"]
    unreal.log("==============================================================")
    unreal.log(f"[Bhojtal] Setup complete! Pack: {manifest.get('pack_name', 'bhopal-bhojtal-3d-pack')}")
    unreal.log(f"[Bhojtal] Spawned {len(local_data['landmarks'])} landmarks, {len(local_data['camera_presets'])} CineCameras, and 1 water plane.")
    unreal.log("--- Landscape Import Settings (exact registration) ---")
    unreal.log(f"  File       : {meta['heightmap_file']} (253x253, 16-bit grayscale PNG)")
    unreal.log(f"  Grid       : {ue_cfg['recommended_section_size']}")
    unreal.log(f"  Scale      : X={ue_cfg['scale_x']}, Y={ue_cfg['scale_y']}, Z={ue_cfg['scale_z']}")
    unreal.log(f"  Location   : X={ue_cfg['actor_location_cm'][0]}, Y={ue_cfg['actor_location_cm'][1]}, Z={ue_cfg['actor_location_cm'][2]} cm")
    unreal.log(f"  Water Z    : {ue_cfg['water_plane_z_cm']} cm (={meta['water_level_m']} m ASL)")
    unreal.log("  OBJ Import : blockout/bhojtal_scene_blockout.obj | Uniform Scale = 100.0")
    unreal.log("  Note       : Swap Bhojtal_Water_ReferencePlane_Z0 with Water Plugin WaterBodyLake when ready.")
    unreal.log("==============================================================")


if __name__ == "__main__":
    main()
