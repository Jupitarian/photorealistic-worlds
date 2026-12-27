# Bhopal Bhojtal with Google Antigravity + Official Blender Plugin (Apple M3 Pro, 18 GB)

A step-by-step local macOS setup guide for building a photorealistic **Bhojtal (VIP Road & Statue of Raja Bhoj)** scene in Blender using **Google Antigravity + Gemini** and the **official Blender Marketplace plugin** (**Blender Lab MCP server**) — no Claude, OpenAI, Homebrew, or `uv` required.

---

## 1. Why Gemini + Antigravity + Official Blender Plugin

- **1-click setup inside Antigravity:** Installing **Blender** from **Plugins → Marketplace** configures the official [Blender Lab MCP server](https://www.blender.org/lab/mcp-server/) automatically — no `~/.gemini/config/mcp_config.json` editing or `uv` install needed.
- **Maintained by Blender developers:** Ships with built-in Blender Python/API docs so Gemini avoids Blender 5.x hallucinations.
- **Which Gemini model to pick in Antigravity:**
  - **Gemini Neon** (or **Orchestrator**, pairing Neon planning + Helium execution): best for multi-step geometry planning, `bpy` debugging, and visual critique against Photos `#1–#5`.
  - **Gemini Helium**: great for quick material tweaks, light rotations, and fast camera renders.
- **Automatic workspace grounding:** Opening the root of `photorealistic-worlds` in Antigravity automatically loads [`GEMINI.md`](../../../GEMINI.md) with the exact coordinate frame, landmark XYZs, camera-to-photo mapping, Blender 5.x pitfalls, and M3 Pro 18 GB RAM rules.

> **Important: use a local Mac conversation.** Even though Marketplace plugins sync across Antigravity, the **Blender** plugin talks to a live Blender window on the **same machine** (`127.0.0.1:9876`). Open a **local** conversation on your MacBook Pro (not a remote cloud chat) so Antigravity can drive your Mac's Blender and Apple M3 Pro Metal GPU.

---

## 2. Prerequisites (Free Core Stack)

1. **Clone or pull this repository** *(run `git pull` if already cloned so you have the hydro-enforced DEM & importer fixes)*:
   ```bash
   git clone https://github.com/Jupitarian/photorealistic-worlds.git ~/photorealistic-worlds
   cd ~/photorealistic-worlds
   ```
2. **Install Blender 5.1 or newer (Apple Silicon / ARM64):** Download from [blender.org/download](https://www.blender.org/download/) and drag it to `/Applications/Blender.app`.
   *(If you install Blender in a custom location and Antigravity cannot find it, set the `BLENDER_PATH` environment variable to the full path of the Blender executable — not the folder — and restart Antigravity.)*
3. **Install Antigravity locally on macOS:** Antigravity App or Antigravity IDE.

---

## 3. Connect the Official Blender Plugin (2 Steps)

### Step A — Add the Plugin in Antigravity
1. Open **Plugins → Marketplace** in the Antigravity sidebar.
2. Search for **`blender`**.
3. Click **`+`** next to **Blender** (*Connect to the official Blender Lab MCP server*). Antigravity configures the client side automatically.

### Step B — Install & Start the Official Blender Lab MCP Add-on
1. Follow the official [Blender Lab MCP add-on instructions](https://www.blender.org/lab/mcp-server/) to install, enable, and start the add-on inside **Blender 5.1+**.
2. Optionally turn on auto-start in the add-on preferences so it starts automatically whenever you open Blender.
3. Keep Blender open in normal GUI mode while working with Antigravity.

### Good-to-Know Rules
- **Run one Blender MCP add-on at a time:** Do not run the community `mcp-for-blender` add-on alongside the official Blender Lab MCP add-on (both default to `127.0.0.1:9876`).
- **Never call `bpy.ops.wm.read_factory_settings()`:** It unloads the MCP add-on and disconnects Antigravity (our importer avoids it and removes default objects individually instead).
- **Keep it local and trusted:** The official Blender Lab MCP server executes Python directly inside Blender — keep it bound locally and use it only with trusted prompts and `.blend` files.

---

## 4. Build the Base Bhojtal Scene on Apple M3 Pro (18 GB)

Launch Blender with our validated importer script:

```bash
/Applications/Blender.app/Contents/MacOS/Blender \
  --python ~/photorealistic-worlds/bhopal/bhojtal/scripts/blender_import_bhojtal.py
```

*(Alternatively: open Blender → **Scripting** workspace → Open `bhopal/bhojtal/scripts/blender_import_bhojtal.py` → click **Run Script**. Override the path anytime with `BHOJTAL_PACK_DIR=~/photorealistic-worlds/bhopal/bhojtal`.)*

What the importer sets up automatically:
- Safely removes Blender's default `Cube`, `Camera`, and `Light` **without** calling `read_factory_settings()` (keeps the Blender Lab MCP add-on running).
- Builds an exact **`253 × 253` vertex (`64,009` verts / `63,504` quads)** terrain grid (`2,016 m × 2,016 m`, `8.0 m/quad`) displaced by our **hydro-enforced** 16-bit SRTM DEM (`6` OSM water bodies carved to `<= 504.20 m` ASL / `Z <= -1.80 m`, `strength = 73.0 m`, `midlevel = 0.123288`, `Non-Color`).
- Imports `VIPRoad`, `RajaBhojSetu`, `RajaBhojBastion`, `RajaBhojStatuePlaceholder`, `UpperLakeWater` (`Z = 0.0 m`), and **3,201** extruded OSM buildings at exact `0.0000 m` alignment.
- Adds **5 cameras (`Cam_01_Sunset_Hero`–`Cam_05_VIPRoad_Causeway`)** with full-res Wikimedia Commons photos `#1–#5` overlaid at `alpha = 0.35` and verified positive clearance above terrain.
- Configures a Blender 5.x-safe sunset sky (`MULTIPLE_SCATTERING` / `SINGLE_SCATTERING` / `NISHITA` auto-detected), `5,000 m` viewport clip end, and **macOS Cycles Metal + MetalRT + GPU OpenImageDenoise** (`32` preview / `96` final samples).

Double-check **Edit → Preferences → System → Cycles Render Devices → Metal** has your Apple M3 Pro GPU checked (CPU unchecked), then save your baseline scene:

```text
bhopal/bhojtal/scenes/bhojtal_v01_base.blend
```

---

## 5. Starter Prompts for Antigravity (Open `~/photorealistic-worlds` Locally)

Open the root folder `~/photorealistic-worlds` in a **local** Antigravity conversation so [`GEMINI.md`](../../../GEMINI.md) loads automatically, then paste these phases one at a time.

### Prompt 0 — Connection & Scene Check
> Inspect the open Blender instance via the official Blender MCP server (`bpy.app.version`, Cycles Metal device, collections, and cameras). Confirm `Bhojtal_Terrain_253x253`, `RajaBhojBastion`, `VIPRoad`, `RajaBhojSetu`, and `Cam_01_Sunset_Hero` through `Cam_05_VIPRoad_Causeway` exist, and capture a viewport screenshot from `Cam_01_Sunset_Hero`.

### Phase 1 — Hero Basalt Bastion & Scalloped Parapet (References `#2`, `#3`, `#4`, `#5`)
> Inspect `bhopal/bhojtal/references/02_statue_raja_bhoja_profile_2715x4272.jpg`, `03_statue_raja_bhoja_front_2446x3514.jpg`, `04_raja_bhoj_statue_water_2983x3570.jpg`, and `05_vip_road_bhopal_3648x2736.jpg`. Replace `RajaBhojBastion` in `03_Landmarks` with a detailed tapered dark-basalt masonry cylinder grounded cleanly below `Z = 0.0 m`, featuring the scalloped merlon parapet collar, red-brick upper rim, rectangular doorway recess, and top-rim floodlight brackets. Use procedural Principled BSDF materials or download free 1K–2K CC0 Poly Haven stone/brick PBR textures into `bhopal/bhojtal/textures/` (do not use 4K/8K textures). Capture views from `Cam_02_Statue_Profile` and `Cam_04_Water_FullPedestal`, compare against the photos, fix proportions, and save `bhopal/bhojtal/scenes/bhojtal_v02_bastion.blend`.

### Phase 2 — VIP Road Promenade, Lamps & Floating Fountain (References `#1`, `#3`, `#5`)
> Inspect `01_bhojtal_raja_bhoj_sunset_4160x3120.jpg`, `03_statue_raja_bhoja_front_2446x3514.jpg`, and `05_vip_road_bhopal_3648x2736.jpg`. Along `VIPRoad`, add sidewalk curbing, the light-blue concrete retaining wall, instanced teal vertical-bar railings, instanced vintage double-globe heritage lampposts, and two MP Tourism flags near the statue approach. Add the floating lake fountain plume at `(-25.0, -62.0, 0.0)`. Use procedural shaders or 1K–2K CC0 asphalt/concrete PBR textures saved under `bhopal/bhojtal/textures/`, and use linked instancing to stay light on 18 GB RAM. Capture and critique `Cam_03_Statue_Front` and `Cam_05_VIPRoad_Causeway`, then save `bhopal/bhojtal/scenes/bhojtal_v03_promenade.blend`.

### Phase 3 — Raja Bhoj 9.7 m Bronze Statue (Hybrid Image-to-3D + Blender MCP)
> Do **not** script the human statue from primitives. Generate a `.glb`/`.fbx` statue mesh from `02_statue_raja_bhoja_profile_2715x4272.jpg` and `03_statue_raja_bhoja_front_2446x3514.jpg` using Antigravity's **Meshy** or **Tripo 3D** Marketplace plugins (or any external image-to-3D tool), save it under `bhopal/bhojtal/assets/raja_bhoj_statue.glb`, then ask Antigravity:
>
> Import `bhopal/bhojtal/assets/raja_bhoj_statue.glb` into `03_Landmarks`, hide `RajaBhojStatuePlaceholder`, scale the figure to `9.7 m` tall resting cleanly on the bastion deck facing NNE toward VIP Road (matching `#2` and `#3`), and apply a weathered patinated bronze Principled BSDF material. Capture `Cam_02_Statue_Profile`, `Cam_03_Statue_Front`, and `Cam_04_Water_FullPedestal` to verify silhouette and rim contact, then save `bhopal/bhojtal/scenes/bhojtal_v04_statue.blend`.

### Phase 4 — Sunset Atmosphere, Water Ripples, Bridge Cables & Final Render (References `#1`, `#4`)
> Upgrade `RajaBhojSetu` (`way/498204198`, centered at `(505.0, -395.0, 7.0)`) with twin H-pylons and steel stay cables matching `04_raja_bhoj_statue_water_2983x3570.jpg`. Tune the Blender 5.1+ sunset sky (`MULTIPLE_SCATTERING`/`SINGLE_SCATTERING` checked via RNA) and subtle horizon haze for the lavender-to-amber dusk gradient in `01_bhojtal_raja_bhoj_sunset_4160x3120.jpg`. Give `UpperLakeWater` fine wind-rippled normals and crisp specular sun reflection. Render a 96-sample Cycles Metal + OpenImageDenoise still from `Cam_01_Sunset_Hero` (`bhopal/bhojtal/scenes/renders/bhojtal_cam01_sunset.png`), compare side-by-side against Photo `#1`, refine lighting/exposure, and save `bhopal/bhojtal/scenes/bhojtal_v05_hero.blend`.

---

## 6. Cost Summary

| Component | Cost | Notes |
| :--- | :--- | :--- |
| **Blender 5.1+ (Apple Silicon Metal)** | Free | Runs locally on M3 Pro GPU |
| **Official Antigravity `Blender` plugin + Blender Lab MCP add-on** | Free | 1-click Marketplace install; local `127.0.0.1:9876` |
| **CC0 Poly Haven textures (1K–2K) / procedural shaders** | Free | Download into `bhopal/bhojtal/textures/` as needed |
| **Google Antigravity + Gemini** | Your existing plan | Uses Gemini Neon / Helium / Orchestrator quota |
| **Optional Statue Image-to-3D (`Meshy` / `Tripo 3D` plugins)** | Optional credits | Only if generating the Raja Bhoj `.glb` in Phase 3 |

---

## 7. Legacy Alternative (Blender 4.2 LTS or Older)

The official Blender Lab MCP server requires **Blender 5.1+**. If you need to stay on Blender 4.2 LTS or older, use the community [`ahujasid/mcp-for-blender`](https://github.com/ahujasid/mcp-for-blender) server instead (`brew install uv && uvx mcp-for-blender setup`, selecting Antigravity — do **not** run both add-ons simultaneously).
