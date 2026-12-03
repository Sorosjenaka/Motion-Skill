# Upstream GitHub Repos, CLI Tools & MCP Servers Manifest

Daftar lengkap seluruh repository GitHub eksternal, CLI tools, paket Node/Python, dan MCP server yang terpasang di studio Motion Video & VFX ini — agar perpindahan ke laptop baru 100% otomatis dan identik.

---

## 1. Core Upstream GitHub Repositories (WAJIB Dipasang)

| Tool | GitHub Repository | Lokasi Install Standar | Fungsi |
|---|---|---|---|
| **Motion-Skill (Backup Utama)** | `https://github.com/Sorosjenaka/Motion-Skill` | `%USERPROFILE%\Motion-Skill` | 65 Motion/VFX Skills, Rules, QA Scripts, Installer |
| **`rea-video` (Forensics CLI)** | `https://github.com/JuneYaooo/rea-video` | `%USERPROFILE%\.rea-video` | Bedah video shot-by-shot (`decompose`, `summary`, `review`, `apply-review`, `compare`), stem separation UVR |
| **`moodreel` (Motion/Beat/Camera DNA)** | `https://github.com/gnipbao/moodreel` | `%USERPROFILE%\.moodreel` | Ekstraksi `origin`, `sync` (BPM/kick), `camera-data.js`, `music-data.js`, `dossier` |
| **`open-design` (AI Design Studio + HyperFrames)** | `https://github.com/nexu-io/open-design` | `%USERPROFILE%\.agent_repos\open-design` | Local-first AI design studio, `od` CLI, MCP server, HyperFrames daemon |
| **`claude-animation-skills`** | `https://github.com/artemnovitckii/claude-animation-skills` | `%USERPROFILE%\.agent_repos\claude-animation-skills` | Koleksi skill animasi & motion-design tambahan |
| **`earshot` (Real Audio/SFX Search)** | `https://github.com/Leonxlnx/earshot` | Via skill `skills/earshot/` | Pencarian & integrasi SFX/foley realistis |

---

## 2. Storytold Creative Craft Suite (Portable Binaries + MCP Servers)

Semua tool di bawah adalah aplikasi kreatif open-source berbasis Rust dari organisasi GitHub **`storytold`** (tersedia rilis portable Windows x64 / macOS / Linux di tab *Releases* masing-masing repo — ekstrak ke `%USERPROFILE%\.storytold\bin\<nama>\`):

| Tool | GitHub Repository | CLI Binary | Mode Penggunaan |
|---|---|---|---|
| **EffectCraft** *(AE-grade VFX)* | `https://github.com/storytold/effectcraft` | `effectcraft-cli.exe` | Headless VFX compositing & MCP (`effectcraft-cli.exe mcp`) — **CPU-safe: jangan pakai `--gpu`** |
| **FilmCraft** *(Premiere-grade NLE)* | `https://github.com/storytold/filmcraft` | `filmcraft-cli.exe` | Headless timeline export & MCP (`filmcraft-cli.exe mcp`) — **CPU-safe: wajib `--gpu-rendering off`** |
| **SoundCraft** *(Headless DAW)* | `https://github.com/storytold/soundcraft` | `soundcraft-cli.exe` | Multi-track mixing, MIDI, EQ, kompresi, LUFS normalization |
| **TextureCraft** *(3D PBR Baker)* | `https://github.com/storytold/texturecraft` | `texturecraft-cli.exe` | Procedural PBR textures (albedo, roughness, normal, bump, AO) |
| **VectorCraft** *(Headless SVG/Logo)* | `https://github.com/storytold/vectorcraft` | `vectorcraft-cli.exe` | Pathfinder boolean, vektor logo, decals, HUD SVG/PNG |

---

## 3. Global Node.js & Python Stack

### System Runtimes (Windows `winget` / macOS `brew`)
```powershell
winget install Git.Git Gyan.FFmpeg OpenJS.NodeJS.LTS Python.Python.3.12
```

### Global NPM Packages (Motion Render Engine)
```powershell
npm install -g hyperframes pnpm
# Wajib di Windows agar ZERO popup jendela terminal hitam saat render HyperFrames/Puppeteer:
npx @puppeteer/browsers install chrome@stable
```
> **PENTING (Zero-Popup Windows Fix)**: Selalu set dua env var ini sebelum menjalankan `hyperframes check / snapshot / render`:
> ```powershell
> $env:PRODUCER_BROWSER_GPU_MODE = "software"
> $env:PUPPETEER_EXECUTABLE_PATH = (Get-ChildItem "$env:USERPROFILE\.cache\puppeteer\chrome" -Recurse -Filter "chrome.exe" | Select-Object -First 1 -ExpandProperty FullName)
> ```
> Penjelasan: `chrome.exe` memakai `Subsystem = 2 (GUI)` sehingga tidak memunculkan popup terminal hitam, sedangkan `chrome-headless-shell.exe` memakai `Subsystem = 3 (CUI)` yang terus-menerus memunculkan jendela hitam di layar Windows 11.

### Python Packages (Cutout Matting, OpenCV & QA)
```powershell
pip install opencv-python pillow numpy scipy rembg onnxruntime
```
*(Model neural matting utama untuk cutout karakter bersih 0% halo: `birefnet-general-lite` lewat `rembg`.)*

---

## 4. Optional MCP Servers
Lihat `mcp_config.template.json` untuk konfigurasi siap tempel di `%USERPROFILE%\.gemini\antigravity\mcp_config.json` (ganti `{{USERPROFILE}}` dengan path user laptop baru):
- `effectcraft` (`storytold/effectcraft`)
- `filmcraft` (`storytold/filmcraft`)
- `open-design` (`nexu-io/open-design`)
- `codebase-memory-mcp` (`https://github.com/DeusData/codebase-memory-mcp`)
