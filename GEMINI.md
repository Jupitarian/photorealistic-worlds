# Photorealistic Worlds — Antigravity Workspace Rules

These instructions are loaded automatically by Google Antigravity (App, IDE, and `agy` CLI) whenever you work inside this repository. Follow them strictly when driving Blender via the official **Blender** Antigravity Marketplace plugin (**Blender Lab MCP server**) or editing Unreal Engine 5.9 / scene scripts.

---

## 1. Active World: Bhopal — Bhojtal (VIP Road & Statue of Raja Bhoj)

### Single Source of Truth Coordinate Frame

| Parameter | Value |
| :--- | :--- |
| **Origin `(0, 0, 0)`** | Statue of Raja Bhoj (`OSM node/3788677672`) — `23.2565032° N, 77.3930124° E` |
| **Tile Extent** | `2,016 m × 2,016 m` (`±1,008 m` E/W & N/S: `23.247401–23.265605° N`, `77.383157–77.402868° E`) |
| **Vertical Datum (`Z = 0.0 m`)** | Upper Lake (`Bhojtal`) water surface (`506.00 m` ASL median SRTM across 1,516 lake samples) |
| **DEM Range (Padded 16-bit)** | `497.00 m – 570.00 m` ASL (`range = 73.00 m`, raw SRTM `498.0–569.0 m`) |
| **Terrain Heightmap** | `bhopal/bhojtal/terrain/bhojtal_heightmap_ue5_253x253_16bit.png` (`253 × 253` px, `8.0 m/quad`, `Non-Color`, `midlevel = 0.123288`, `strength = 73.0 m`) |
| **Blender Axes** | Meters · `+X` East · `+Y` North · `+Z` Up |
| **Unreal Engine 5.9 Axes** | Centimeters · `+X` East · `-Y` North · `+Z` Up (`Scale: 800, 800, 14.2578`, `Location: 0, 0, 2750.0 cm`) |

Never shift the scene origin or rescale the displaced terrain independently of `bhopal/bhojtal/terrain/terrain_metadata.json` and `bhopal/bhojtal/osm/bhojtal_local_meters.json`.

---

## 2. Blender Scene Map

### Collections & Objects (from `bhopal/bhojtal/scripts/blender_import_bhojtal.py`)
- `00_Cameras`: `Cam_01_Sunset_Hero` through `Cam_05_VIPRoad_Causeway` (each carries its Wikimedia reference photo as a semi-transparent background overlay).
- `01_Terrain_Water`: `Bhojtal_Terrain_253x253` (active displaced terrain), `UpperLakeWater` (`Z = 0.0 m`), and hidden low-res `Terrain` mesh from the OBJ.
- `02_Blockout`: `VIPRoad`, `RajaBhojSetu`, `Buildings` (3,201 extruded OSM building footprints).
- `03_Landmarks`: `RajaBhojBastion`, `RajaBhojStatuePlaceholder`, and `LM_*` coordinate empties.

### Landmarks (Blender XYZ in meters)
- `LM_raja_bhoj_statue`: `(0.0, 0.0, 0.0)` — hero statue & basalt bastion (`OSM node/3788677672`).
- `LM_lake_fountain_est`: `(-25.0, -62.0, 0.0)` — offshore floating fountain visible in `#1` and `#4`.
- `LM_gauhar_mahal`: `(452.5, -124.9, 11.81)` — historic lakeside palace (`OSM node/11368549270`).
- `LM_raja_bhoj_setu_center`: `(505.0, -395.0, 7.0)` — cable-stayed bridge (`OSM way/498204198`, visible behind statue in `#4`).
- `LM_kamla_park`: `(459.0, -689.0, 1.98)` — lakeside garden near Lower Lake weir (`OSM way/399629364`).
- `LM_rani_kamlapati_mahal`: `(496.0, -615.0, 6.12)` — heritage mahal (`OSM way/1002690457`).
- `LM_moti_masjid`: `(654.0, -98.0, 16.94)` — white marble mosque (`OSM way/364479901`).

### Cameras & Reference Photos (`bhopal/bhojtal/references/`)
| Camera | Lens | Pos `(m)` | Target `(m)` | Reference Photo | Key Visual Elements |
| :--- | :---: | :--- | :--- | :--- | :--- |
| `Cam_01_Sunset_Hero` | `28 mm` | `(52.0, 11.0, 9.5)` | `(-80.0, -55.0, 9.0)` | `01_bhojtal_raja_bhoj_sunset_4160x3120.jpg` | Sunset WSW sky, statue silhouette right, fountain left, sunlit ripples |
| `Cam_02_Statue_Profile` | `70 mm` | `(18.0, 28.0, 9.2)` | `(0.0, 0.0, 11.8)` | `02_statue_raja_bhoja_profile_2715x4272.jpg` | 3/4 bronze profile, crown, sword hilt, scalloped bastion rim |
| `Cam_03_Statue_Front` | `65 mm` | `(9.0, 32.0, 9.4)` | `(0.0, 0.0, 11.6)` | `03_statue_raja_bhoja_front_2446x3514.jpg` | Full front stance, teal railing, MP Tourism flags, red-brick rim |
| `Cam_04_Water_FullPedestal` | `50 mm` | `(-22.0, 24.0, 4.2)` | `(0.0, 0.0, 8.8)` | `04_raja_bhoj_statue_water_2983x3570.jpg` | Full basalt bastion to waterline, doorway, floodlights, Raja Bhoj Setu left |
| `Cam_05_VIPRoad_Causeway` | `35 mm` | `(-80.0, 68.0, 10.6)` | `(140.0, -25.0, 6.0)` | `05_vip_road_bhopal_3648x2736.jpg` | VIP Road curb, teal railing, double-globe lamps, hillside trees |

---

## 3. Mandatory Blender MCP Workflow

1. **Inspect first:** At the start of any session, query `bpy.app.version`, active render engine/device, collections, and existing objects in the open Blender scene before changing anything.
2. **Never reset Blender with `read_factory_settings()`:** Never call `bpy.ops.wm.read_factory_settings()` — it unloads the official Blender Lab MCP add-on and disconnects Antigravity. Delete/replace specific objects individually instead.
3. **Ground in references:** Open and inspect the relevant photo(s) in `bhopal/bhojtal/references/` before modeling geometry, placing props, or dialing materials and sky colors.
4. **Idempotent `bpy` code:** Reuse materials by name (`bpy.data.materials.get(...)`), place new geometry cleanly in `02_Blockout` or `03_Landmarks`, and hide/replace placeholder meshes instead of piling up duplicates.
5. **Capture and critique every pass:** After each modeling, material, or lighting change, capture viewport screenshots or quick Cycles renders via MCP from the matching camera (`Cam_01`–`Cam_05`). Explicitly compare silhouette, proportions, grounding (no floating/sunken bases), material roughness, and lighting against the reference photo before declaring the step complete.
6. **Hero human anatomy rule (Raja Bhoj Statue):** Do **not** build the 9.7 m Raja Bhoj human sculpture out of primitive cylinders, cones, or spheres in `bpy`. Guide the user to generate a dedicated image-to-3D `.glb`/`.fbx` mesh from `02_statue_raja_bhoja_profile_2715x4272.jpg` and `03_statue_raja_bhoja_front_2446x3514.jpg` using Antigravity's **Meshy** or **Tripo 3D** Marketplace plugins (or any external image-to-3D tool), then import, normalize scale (`9.7 m` tall resting cleanly atop the bastion rim facing NNE toward VIP Road), and apply a patinated dark-bronze PBR shader via `bpy`.

---

## 4. Blender 4.x / 5.x API Guardrails

- **Sky node enum:** Never hardcode `sky.sky_type = "NISHITA"` without checking valid identifiers. In Blender 5.0+, `"NISHITA"` was replaced by `"MULTIPLE_SCATTERING"` / `"SINGLE_SCATTERING"`. Always inspect `{i.identifier for i in sky.bl_rna.properties["sky_type"].enum_items}` first.
- **Uppercase enums:** Render engines and identifiers are uppercase (e.g., `scene.render.engine = "CYCLES"`). Always verify against `bl_rna.properties[...].enum_items` when uncertain.
- **Blender 5.0 compositor & video removals:** `scene.node_tree` was removed (use `scene.compositing_node_group`); `FFMPEG` was removed from `image_settings.file_format` (render PNG sequences).
- **Stale references & transforms:** Re-fetch objects with `bpy.data.objects.get(name)` after opening any `.blend` file. For non-uniformly scaled rotated roofs/brackets, bake rotation into mesh data via `mesh.transform(...)` before scaling to prevent shear.
- **Terrain grid subdivision:** Never rely on Edit-Mode `bpy.ops.mesh.subdivide(number_cuts=252)` (capped at 100 in Blender). Use `bpy.ops.mesh.primitive_grid_add(x_subdivisions=252, y_subdivisions=252, ...)` (`252` subdivisions produces exact `253 × 253 = 64,009` vertices and `252 × 252 = 63,504` quads).

---

## 5. Apple Silicon M3 Pro (18 GB Unified RAM) Guardrails

- **Cycles GPU settings:** Render with `CYCLES` + **Metal** (Apple M3 Pro GPU enabled, CPU unchecked) + **MetalRT** hardware ray tracing enabled + GPU-accelerated **OpenImageDenoise**. Use `32` samples for interactive preview checks and `64–128` samples for final stills.
- **Texture & HDRI budget:** Use procedural Principled BSDF shaders or cap downloaded Poly Haven CC0 textures and HDRIs (saved under `bhopal/bhojtal/textures/`) at **1K–2K**. Never download 4K/8K textures — they bloat 18 GB unified memory and slow down scene loads.
- **Instancing over unique copies:** Use linked object data (`mesh` sharing) or Geometry Nodes instancing for repeated VIP Road lamps, teal railing posts, broadleaf trees, and distant buildings.
- **Incremental saves & Git hygiene:** Save milestone `.blend` files under `bhopal/bhojtal/scenes/` (e.g., `bhojtal_v01_base.blend`, `bhojtal_v02_bastion.blend`) before major edits. Do **not** pack multi-hundred-MB texture caches into `.blend` files intended for GitHub (100 MB per-file GitHub limit).
