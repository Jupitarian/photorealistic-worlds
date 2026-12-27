# Photorealistic Worlds

A collection of real-world 3D reference packs, OpenStreetMap layouts, satellite DEM heightmaps, greybox blockouts, and Unreal Engine 5.9 / Blender import scripts for building photorealistic environments with AI coding agents and MCP servers.

---

## Worlds

### Bhopal — Bhojtal (VIP Road & Statue of Raja Bhoj)

* **Directory:** [`bhopal/bhojtal/`](bhopal/bhojtal/)
* **Antigravity + Gemini + Blender MCP (Apple M3 Pro):** [`bhopal/bhojtal/docs/antigravity_blender_macos.md`](bhopal/bhojtal/docs/antigravity_blender_macos.md)
* **Antigravity Workspace Rules (loaded automatically):** [`GEMINI.md`](GEMINI.md)
* **Reference Pack Guide & UE 5.9 Checklist:** [`bhopal/bhojtal/README.md`](bhopal/bhojtal/README.md)
* **Interactive 3D Blockout Preview:** [`bhopal/bhojtal/previews/bhojtal_3d_viewer.html`](bhopal/bhojtal/previews/bhojtal_3d_viewer.html)
* **Credits & Licenses:** [`bhopal/bhojtal/ATTRIBUTION.md`](bhopal/bhojtal/ATTRIBUTION.md)

Includes a **2,016 m × 2,016 m** tile centered on the **Statue of Raja Bhoj** (`23.2565032° N, 77.3930124° E`):
* 5 full-resolution Wikimedia Commons CC BY-SA reference photos (`references/`)
* OpenStreetMap XML, GeoJSON, and local ENU / UE5 metric layouts covering **3,201 buildings**, VIP Road, Raja Bhoj Setu, Gauhar Mahal, Moti Masjid, Kamla Park, and Upper/Lower Lake (`osm/`)
* NASA SRTM 30m 16-bit grayscale heightmap (`253 × 253`, exact UE 5.9 Landscape registration) (`terrain/`)
* Greybox OBJ blockout (`32,464` vertices, `44,171` faces) (`blockout/`)
* Blender 4.x/5.x (with Apple Silicon Metal defaults) and Unreal Engine 5.9 Editor Python setup scripts (`scripts/`)

| OpenStreetMap 2 km Layout (`C1–C5` Cameras) | NASA SRTM 30m Shaded Relief (`253 × 253`) |
| :---: | :---: |
| ![Bhojtal OpenStreetMap Layout](bhopal/bhojtal/previews/osm_layout_map.png) | ![Bhojtal SRTM Heightmap Relief](bhopal/bhojtal/previews/heightmap_relief_preview.png) |

---

## Quick Clone

```bash
git clone https://github.com/Jupitarian/photorealistic-worlds.git
```
