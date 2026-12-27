# Bhopal Bhojtal with Google Antigravity + Gemini + Blender MCP (Apple M3 Pro, 18 GB)

A step-by-step local macOS setup guide for building a photorealistic **Bhojtal (VIP Road & Statue of Raja Bhoj)** scene in Blender using **Google Antigravity + Gemini** instead of Claude or OpenAI.

---

## 1. Why Gemini + Antigravity Works Natively

- **Full local MCP support:** Antigravity App, Antigravity IDE, and the `agy` CLI speak standard `stdio` MCP (`~/.gemini/config/mcp_config.json`), and the community [`ahujasid/mcp-for-blender`](https://github.com/ahujasid/mcp-for-blender) bridge officially supports Antigravity.
- **No Claude/OpenAI required:** Claude Code, Codex, and Cursor were only examples from the reference newsletter (which also highlighted **Gemini 4 Neon** for 3D generation).
- **Which Gemini model to pick in Antigravity:**
  - **Gemini Neon** (or **Orchestrator**, pairing Neon planning + Helium execution): best for multi-step geometry planning, `bpy` debugging, and visual critique against Photos `#1–#5`.
  - **Gemini Helium**: great for quick material tweaks, light rotations, and fast camera renders.
- **Automatic workspace grounding:** Opening the root of `photorealistic-worlds` in Antigravity automatically loads [`GEMINI.md`](../../../GEMINI.md) with the exact coordinate frame, landmark XYZs, camera-to-photo mapping, Blender 5.x pitfalls, and M3 Pro 18 GB RAM rules.

> **Why couldn't the remote chat connect directly?** Remote cloud conversations run on a Linux VM with no access to your Mac's Blender window or Apple M3 Pro GPU. Running Antigravity locally on macOS connects directly to Blender on `localhost:9876`.

---

## 2. Prerequisites (Free Core Stack)

1. **Clone or pull this repository:**
   ```bash
   git clone https://github.com/Jupitarian/photorealistic-worlds.git ~/photorealistic-worlds
   cd ~/photorealistic-worlds
   ```
   *(If already cloned, run `git pull`.)*
2. **Install Blender (Apple Silicon / ARM64):** Download Blender **4.2 LTS** or **5.x** from [blender.org](https://www.blender.org/download/) and drag it to `/Applications/Blender.app`.
3. **Install `uv` with Homebrew** (do **not** use `pip install uv`):
   ```bash
   brew install uv
   which uvx
   # Expected on Apple Silicon: /opt/homebrew/bin/uvx
   ```
4. **Install Antigravity locally on macOS:** Antigravity App, Antigravity IDE, or the `agy` CLI.

---

## 3. Connect `mcp-for-blender` to Antigravity & Blender

### Option A — Automated Setup (Recommended)
Run the official wizard (formerly `blender-mcp`, now renamed `mcp-for-blender`):
```bash
uvx mcp-for-blender setup
```
- Select **Antigravity** when prompted.
- It automatically backs up your config, writes the absolute `uvx` path, and installs/enables the Blender add-on.

### Option B — Manual Setup / Verification
1. **Install the Blender add-on:**
   ```bash
   uvx mcp-for-blender install-addon
   ```
2. **Check `~/.gemini/config/mcp_config.json`:**
   Use the **full absolute path** from `which uvx` (typically `/opt/homebrew/bin/uvx` on Apple Silicon). GUI macOS apps often do not inherit Homebrew's `PATH`, so bare `"uvx"` can fail with `spawn uvx ENOENT`.
   ```json
   {
     "mcpServers": {
       "blender": {
         "command": "/opt/homebrew/bin/uvx",
         "args": ["mcp-for-blender"]
       }
     }
   }
   ```
   *(Merge the `"blender"` entry into your existing `"mcpServers"` object if you already have other servers configured.)*
3. **Restart Antigravity completely:** Press **`Cmd+Q`** and relaunch Antigravity so it reloads `mcp_config.json`.
4. **Verify the MCP server appears:**
   - **Antigravity App:** Open **Plugins → Installed → MCP Servers**. *(If hidden under Knowledge Work layout, switch **Settings → General → Interface Layout** to **Software Engineering**.)*
   - **Antigravity IDE / extensions:** Click **`...` → MCP Servers**.
   - **`agy` CLI:** Run `/mcp`.
5. **Start the listener inside Blender (GUI mode required):**
   - Keep Blender open normally — the add-on does **not** run in headless `blender -b` mode.
   - Confirm **Edit → Preferences → Add-ons → `Interface: MCP for Blender`** is checked.
   - Hover the 3D Viewport, press **`N`**, open the **MCP for Blender** tab, and verify or click **Start MCP Server / Connect** (`localhost:9876`).
   - Connect **only one** AI MCP client at a time to port `9876`.

---

## 4. Build the Base Bhojtal Scene on Apple M3 Pro (18 GB)

Open the repo directly into Blender with our importer script:

```bash
/Applications/Blender.app/Contents/MacOS/Blender \
  --python ~/photorealistic-worlds/bhopal/bhojtal/scripts/blender_import_bhojtal.py
```

*(Alternatively: open Blender → **Scripting** workspace → Open `bhopal/bhojtal/scripts/blender_import_bhojtal.py` → click **Run Script**. If Blender cannot find the folder, set `BHOJTAL_PACK_DIR=~/photorealistic-worlds/bhopal/bhojtal`.)*

What the importer sets up automatically:
- Exact **`253 × 253`** vertex terrain grid (`2,016 m × 2,016 m`, `8.0 m/quad`) displaced by the 16-bit SRTM DEM (`strength = 73.0 m`, `midlevel = 0.123288`, `Non-Color`).
- `VIPRoad`, `RajaBhojSetu`, `RajaBhojBastion`, `RajaBhojStatuePlaceholder`, `UpperLakeWater` (`Z = 0.0 m`), and **3,201** extruded OSM buildings.
- All **5 cameras (`Cam_01_Sunset_Hero`–`Cam_05_VIPRoad_Causeway`)** with Wikimedia Commons photos `#1–#5` overlaid at `alpha = 0.35`.
- Blender 4.x/5.x-safe sunset sky (`MULTIPLE_SCATTERING` / `SINGLE_SCATTERING` / `NISHITA` auto-detected) and **5,000 m** 3D Viewport clip end.
- **macOS Cycles Metal defaults:** enables Apple M3 Pro GPU (`METAL`), disables CPU, turns on `MetalRT` when available, sets GPU **OpenImageDenoise**, `32` preview samples / `96` final samples.

Double-check **Edit → Preferences → System → Cycles Render Devices → Metal** shows your Apple M3 Pro GPU checked (CPU unchecked), then save your baseline file:

```text
bhopal/bhojtal/scenes/bhojtal_v01_base.blend
```

---

## 5. Starter Prompts for Antigravity (Open `~/photorealistic-worlds`)

Open the root folder `~/photorealistic-worlds` in Antigravity so [`GEMINI.md`](../../../GEMINI.md) loads automatically, then paste these phases one at a time.

### Prompt 0 — Connection & Scene Check
> Inspect the running Blender instance via MCP (`bpy.app.version`, Cycles Metal device, collections, and cameras). Confirm `Bhojtal_Terrain_253x253`, `RajaBhojBastion`, `VIPRoad`, `RajaBhojSetu`, and `Cam_01_Sunset_Hero` through `Cam_05_VIPRoad_Causeway` exist, and capture a viewport screenshot from `Cam_01_Sunset_Hero`.

### Phase 1 — Hero Basalt Bastion & Scalloped Parapet (References `#2`, `#3`, `#4`, `#5`)
> Inspect `bhopal/bhojtal/references/02_statue_raja_bhoja_profile_2715x4272.jpg`, `03_statue_raja_bhoja_front_2446x3514.jpg`, `04_raja_bhoj_statue_water_2983x3570.jpg`, and `05_vip_road_bhopal_3648x2736.jpg`. Replace `RajaBhojBastion` in `03_Landmarks` with a detailed tapered dark-basalt masonry cylinder grounded cleanly below `Z = 0.0 m`, featuring the scalloped merlon parapet collar, red-brick upper rim, rectangular doorway recess, and top-rim floodlight brackets. Fetch 1K–2K free Poly Haven stone/brick PBR textures (do not download 4K/8K). Capture views from `Cam_02_Statue_Profile` and `Cam_04_Water_FullPedestal`, compare against the photos, fix any proportions, and save `bhopal/bhojtal/scenes/bhojtal_v02_bastion.blend`.

### Phase 2 — VIP Road Promenade, Lamps & Floating Fountain (References `#1`, `#3`, `#5`)
> Inspect `01_bhojtal_raja_bhoj_sunset_4160x3120.jpg`, `03_statue_raja_bhoja_front_2446x3514.jpg`, and `05_vip_road_bhopal_3648x2736.jpg`. Along `VIPRoad`, add sidewalk curbing, the light-blue concrete retaining wall, instanced teal vertical-bar railings, instanced vintage double-globe heritage lampposts, and two MP Tourism flags near the statue approach. Add the floating lake fountain plume at `(-25.0, -62.0, 0.0)`. Use 1K–2K Poly Haven asphalt/concrete materials and linked instancing to stay light on 18 GB RAM. Capture and critique `Cam_03_Statue_Front` and `Cam_05_VIPRoad_Causeway`, then save `bhopal/bhojtal/scenes/bhojtal_v03_promenade.blend`.

### Phase 3 — Raja Bhoj 9.7 m Bronze Statue (Hybrid Image-to-3D + Blender MCP)
> For maximum realism, do **not** script the human statue from primitives. Generate a `.glb`/`.fbx` statue mesh from `02_statue_raja_bhoja_profile_2715x4272.jpg` and `03_statue_raja_bhoja_front_2446x3514.jpg` using an image-to-3D generator (e.g., Meshy, Tripo, Hyper3D Rodin, or an optional MCP integration), save it under `bhopal/bhojtal/assets/raja_bhoj_statue.glb`, then tell Antigravity:
>
> Import `bhopal/bhojtal/assets/raja_bhoj_statue.glb` into `03_Landmarks`, hide `RajaBhojStatuePlaceholder`, scale the figure to `9.7 m` tall resting cleanly on the bastion deck facing NNE toward VIP Road (matching `#2` and `#3`), and apply a weathered patinated bronze Principled BSDF material. Capture `Cam_02_Statue_Profile`, `Cam_03_Statue_Front`, and `Cam_04_Water_FullPedestal` to verify silhouette and rim contact, then save `bhopal/bhojtal/scenes/bhojtal_v04_statue.blend`.

### Phase 4 — Sunset Atmosphere, Water Ripples, Bridge Cables & Final Render (References `#1`, `#4`)
> Upgrade `RajaBhojSetu` (`way/498204198`, centered at `(505.0, -395.0, 7.0)`) with twin H-pylons and steel stay cables matching `04_raja_bhoj_statue_water_2983x3570.jpg`. Tune the Blender 5.x-safe sunset sky (`MULTIPLE_SCATTERING`/`SINGLE_SCATTERING`/`NISHITA` checked via RNA) and subtle horizon haze for the lavender-to-amber dusk gradient in `01_bhojtal_raja_bhoj_sunset_4160x3120.jpg`. Give `UpperLakeWater` fine wind-rippled normals and crisp specular sun reflection. Render a 96-sample Cycles Metal + OpenImageDenoise still from `Cam_01_Sunset_Hero` (`bhopal/bhojtal/scenes/renders/bhojtal_cam01_sunset.png`), compare side-by-side against Photo `#1`, refine lighting/exposure, and save `bhopal/bhojtal/scenes/bhojtal_v05_hero.blend`.

---

## 6. Cost Summary

| Component | Cost | Notes |
| :--- | :--- | :--- |
| **Blender (Apple Silicon Metal)** | Free | Runs locally on M3 Pro GPU |
| **`mcp-for-blender` + `uv`** | Free | Open-source local `localhost:9876` bridge |
| **Poly Haven HDRIs / PBR (1K–2K)** | Free (CC0) | Built into `mcp-for-blender`, no API key needed |
| **Google Antigravity + Gemini** | Your existing plan | Uses Gemini Neon / Helium / Orchestrator quota |
| **Optional Statue Image-to-3D** | Optional credits | Only if generating the Raja Bhoj `.glb` via Meshy / Tripo / Hyper3D Rodin |
