# Bhopal — Bhojtal (VIP Road & Statue of Raja Bhoj) 3D Reference Pack

A drop-in **full-resolution reference pack + OpenStreetMap & NASA SRTM 30m DEM layout** for **Unreal Engine 5.9** and **Blender** (including MCP agent workflows), built around your selected Creative Commons Wikimedia photos **#1–#5**.

---

## Coordinate Frame (Single Source of Truth)

| Parameter | Value |
| :--- | :--- |
| **Origin `(0, 0, 0)`** | Statue of Raja Bhoj (`OSM node/3788677672`) — `23.2565032° N, 77.3930124° E` |
| **Tile Extent** | `2,016 m × 2,016 m` (`±1,008 m` E/W & N/S: `23.247401–23.265605° N`, `77.383157–77.402868° E`) |
| **Vertical Datum (`Z = 0`)** | Upper Lake (`Bhojtal`) water surface (`506.00 m` ASL median SRTM elevation across 1,516 lake samples) |
| **DEM Range (Padded 16-bit)** | `497.00 m – 570.00 m` ASL (`range = 73.00 m`; raw SRTM range `498.0–569.0 m`) |
| **Blender / OBJ Axes** | Meters · `+X` East · `+Y` North · `+Z` Up |
| **Unreal Engine 5.9 Axes** | Centimeters · `+X` East · `-Y` North (matches PNG row order with zero flip) · `+Z` Up |

---

## Directory Overview

```text
bhopal/bhojtal/
├── docs/
│   └── antigravity_blender_macos.md    # Apple M3 Pro (18 GB) Antigravity + Gemini + Blender MCP guide
├── references/                         # Full-res Wikimedia Commons CC BY-SA originals (#1–#5)
│   ├── 01_bhojtal_raja_bhoj_sunset_4160x3120.jpg
│   ├── 02_statue_raja_bhoja_profile_2715x4272.jpg
│   ├── 03_statue_raja_bhoja_front_2446x3514.jpg
│   ├── 04_raja_bhoj_statue_water_2983x3570.jpg
│   └── 05_vip_road_bhopal_3648x2736.jpg
├── osm/                                # Raw OSM XML (for Blosm/QGIS) + clean parsed layouts
│   ├── bhojtal_vip_road_hero.osm       # 2,016m × 2,016m hero tile (4.9 MB)
│   ├── upper_lake_full.osm             # Full Upper Lake relation/5414768 polygon
│   ├── bhojtal_layout.geojson          # WGS84 GeoJSON (water, parks, roads, VIP road, bridges, 3,201 buildings)
│   └── bhojtal_local_meters.json       # Local ENU metric coordinates + UE5 cm landmarks & cameras
├── terrain/
│   ├── bhojtal_heightmap_ue5_253x253_16bit.png  # 16-bit grayscale PNG (top row = North)
│   └── terrain_metadata.json           # Exact UE5 Scale/Location & Blender Displace settings
├── blockout/
│   ├── bhojtal_scene_blockout.obj      # 32,464 verts, 44,171 faces (7 named objects, 3,201 buildings)
│   └── bhojtal_scene_blockout.mtl
├── scripts/
│   ├── blender_import_bhojtal.py       # Blender 4.x/5.x scene builder (with macOS Metal GPU defaults)
│   └── ue5_setup_bhojtal.py            # UE 5.9 Editor Python landmark/camera/water spawner
├── previews/
│   ├── bhojtal_3d_viewer.html          # Self-contained interactive WebGL2 3D explorer
│   ├── osm_layout_map.png              # Annotated 2 km blueprint map with C1–C5 camera cones
│   └── heightmap_relief_preview.png    # Shaded-relief DEM + OSM shoreline verification
├── manifest.json                       # Machine-readable file index, SHA-256 hashes, stats
├── ATTRIBUTION.md                      # Required CC BY-SA, ODbL, and SRTM credits
└── README.md                           # This guide
```

---

## Google Antigravity + Gemini + Official Blender Plugin (Recommended Local Workflow)

You can drive the entire Blender build locally using **Google Antigravity + Gemini (Neon, Helium, or Orchestrator)** and the **official `Blender` Marketplace plugin** ([Blender Lab MCP server](https://www.blender.org/lab/mcp-server/)) — no Claude, OpenAI, Homebrew, or `uv` required (requires **Blender 5.1+**).

* **Full macOS Apple M3 Pro (18 GB) Setup & Starter Prompts:** [`docs/antigravity_blender_macos.md`](docs/antigravity_blender_macos.md)
* **Automatic Workspace Rules:** [`../../GEMINI.md`](../../GEMINI.md) (loaded automatically when you open the `photorealistic-worlds` repo root in a local Antigravity conversation)

1. In Antigravity: **Plugins → Marketplace** → search **`blender`** → click **`+`** on **Blender**.
2. In **Blender 5.1+**: install, enable, and start the official [Blender Lab MCP add-on](https://www.blender.org/lab/mcp-server/).
3. Open `~/photorealistic-worlds` locally in Antigravity and start with **Prompt 0** in [`docs/antigravity_blender_macos.md`](docs/antigravity_blender_macos.md).

---

## Unreal Engine 5.9 Quickstart

1. **Import the 16-bit Heightmap Landscape** (`Landscape Mode → Manage → New → Import from File`):
   * **Heightmap File:** `terrain/bhojtal_heightmap_ue5_253x253_16bit.png`
   * **Section Size:** `63 × 63 quads` · **Sections Per Component:** `2 × 2` · **Number of Components:** `2 × 2` (`253 × 253` overall resolution, `8.0 m/quad` = exact `2,016 m × 2,016 m`)
   * **Scale:** `X = 800.0`, `Y = 800.0`, **`Z = 14.2578`** *(since `73.0 m / 512 × 100 = 14.2578`)*
   * **Location:** `X = 0.0`, `Y = 0.0`, **`Z = 2750.0`** *(places Upper Lake water level `506.0 m` at world `Z = 0.0 cm`!)*
2. **Import the Greybox Blockout (`blockout/bhojtal_scene_blockout.obj`):**
   * Drag into Content Browser with **`Uniform Scale = 100.0`** (meters → centimeters).
   * Place the imported meshes at `(0, 0, 0)`. Hide or skip the OBJ's low-res `Terrain` mesh since your `253 × 253` Landscape is already active.
   * For exact north/east alignment in UE5 (`-Y` North), rotate the OBJ root or check `bhojtal_local_meters.json` `ue5_xyz_cm` markers when aligning `VIPRoad`, `RajaBhojSetu`, and `Buildings`.
3. **Run the UE 5.9 Setup Script (`scripts/ue5_setup_bhojtal.py`):**
   * In UE 5.9: **Tools → Execute Python Script…** → select `scripts/ue5_setup_bhojtal.py` (update `PACK_DIR_FALLBACK` only if you move the script outside the pack folder).
   * Spawns `Bhojtal/Landmarks` (`TargetPoint` markers), `Bhojtal/Cameras` (5 `CineCameraActor` cameras matching Photos `#1–#5`), and `Bhojtal/Water` (`Z = 0.0` reference plane ready to swap for the Water Plugin's `WaterBodyLake`).
4. **Connect UE 5.9's Experimental MCP Server:**
   * Launch UE 5.9 with its MCP server enabled and attach **Google Antigravity (Gemini)**, Claude Code, Codex, or Cursor so the agent can inspect cameras, tweak Lumen/Atmosphere, place Nanite props, and assemble hero assets iteratively.

---

## Blender Quickstart (4.x / 5.x)

### Option A — One-Click Script (Recommended)
1. Run via CLI on macOS:
   ```bash
   /Applications/Blender.app/Contents/MacOS/Blender \
     --python bhopal/bhojtal/scripts/blender_import_bhojtal.py
   ```
   *(Or open Blender → **Scripting** workspace → Open `bhopal/bhojtal/scripts/blender_import_bhojtal.py` → click **Run Script**; override location anytime via `BHOJTAL_PACK_DIR`.)*
2. The script sets metric units, builds an exact **`253 × 253` grid terrain** (`2,016 m × 2,016 m`, `strength = 73.0 m`, `midlevel = 0.123288`, `Non-Color`), imports the OBJ blockout with starter Principled BSDF materials, sets up a **Blender 4.x/5.x-safe sunset sky** (`MULTIPLE_SCATTERING` / `SINGLE_SCATTERING` / `NISHITA` auto-detected), enables **Cycles Metal GPU + MetalRT + OpenImageDenoise** on Apple Silicon macOS with a `5,000 m` viewport clip, and creates **5 cameras (`Cam_01_Sunset_Hero`–`Cam_05_VIPRoad_Causeway`)** with Photos `#1–#5` loaded as semi-transparent (`alpha = 0.35`) background overlays!

### Option B — Raw `.osm` Import (Blosm / BlenderGIS)
If you want procedural roofs, road widths, or textures directly in Blender, load `osm/bhojtal_vip_road_hero.osm` inside Blosm / BlenderGIS and align its origin to `23.2565032° N, 77.3930124° E`.

---

## Iterative MCP Workflow Checklist (Matching Photos `#1–#5`)

Per the workflow from Trond's *Build Rad Shit* email (references → assets → assembly → critique):

1. **Hero Asset — Raja Bhoj Statue & Bastion** *(References: `#2`, `#3`, `#4`)*
   * Replace `RajaBhojBastion` with a high-detail tapered basalt masonry cylinder, scalloped merlon parapet collar, red-brick upper rim, rectangular doorway recess, and top-rim floodlight brackets (`#4`, `#5`).
   * Sculpt/generate the 9.7 m patinated bronze Raja Bhoj figure (crown crest, mustache, draped dhoti, curved juttis, hand-on-hip pose, and curved sword resting on the rim) matching front `#3` and 3/4 profile `#2`.
2. **VIP Road Promenade & Floating Fountain** *(References: `#1`, `#3`, `#5`)*
   * Along `VIPRoad`, add sidewalk curbing, light-blue concrete retaining wall, teal vertical-bar metal railings (`#3`, `#5`), vintage double-globe heritage lampposts (`#5`), and the two tall MP Tourism flags (`#3`).
   * At `(-25, -62, 0)` (UE5: `(-2500, 6200, 0)`), add the floating lake fountain unit spraying a vertical/fan plume (`#1`, `#4`).
3. **Hero Lighting & Water Atmosphere** *(References: `#1`, `#5`)*
   * Tune Sky Atmosphere / Exponential Height Fog / Volumetric Clouds from `Cam_01_Sunset_Hero` to reproduce the dusky lavender-to-orange sunset gradient (`#1`), or swap to morning golden haze (`#5`) looking down VIP Road.
   * Give Bhojtal realistic wind-rippled water normals, specular sun reflection lane, and sparse shoreline reeds.
4. **Midground & Skyline Anchors** *(References: `#4`, `#5`, OSM)*
   * Upgrade `RajaBhojSetu` (`way/498204198`) with steel stay cables connecting the twin H-pylons down to the curved deck (visible behind the statue in `#4`).
   * Add heritage details on **Gauhar Mahal**, **Moti Masjid**, and **Rani Kamlapati Mahal**, plus scattered broadleaf trees along the hillside north of VIP Road (`#5`) and Kamla Park shoreline.
5. **Critique Loop**
   * Render/capture screenshots from `Cam_01`–`Cam_05`, compare directly against the overlaid `references/*.jpg` photos, and iterate geometry, roughness, and atmospheric haze.
