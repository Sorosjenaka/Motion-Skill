# Motion-Skill — Portable AI Video Motion, VFX & Animation Studio Backup

Backup menyeluruh **65 Motion Graphics, VFX, Kinetic Typography, 3D/2.5D Animation, Audio/SFX, Forensics (`rea-video` & `moodreel`), HyperFrames/GSAP/Three.js Stack Skills, Global Production Rules, QA Scripts, dan Daftar Lengkap Repo GitHub & Tools Pendukung** — siap pindah ke laptop baru kapan saja tanpa perlu membawa folder kerja lokal.

---

## Cara Pindah ke Laptop Baru (Paling Praktis: Cukup Copy-Paste 1 Prompt!)

Buka AI Agent (**Antigravity / Claude Code / Gemini CLI**) di laptop baru, lalu tempel prompt lengkap yang ada di **[BOOTSTRAP_PROMPT.md](./BOOTSTRAP_PROMPT.md)** (atau langsung copy-paste blok di bawah):

> ```text
> Tolong setup seluruh environment Motion Video, VFX, 3D Animation, & Forensics Studio saya di laptop ini dari repo GitHub:
> https://github.com/Sorosjenaka/Motion-Skill
>
> Baca `README.md`, `TOOLS_MANIFEST.md`, dan `mcp_config.template.json`, lalu jalankan otomatis:
> 1. Clone repo ini ke `%USERPROFILE%\Motion-Skill` (atau `~/Motion-Skill` di macOS/Linux).
> 2. Jalankan `install.ps1 -InstallTools` (Windows) atau `install.sh` (macOS/Linux) untuk memuat seluruh 65 Motion & VFX skills ke `.gemini/config/skills/` & `.claude/skills/`, menyalin global rules ke `.gemini/config/rules/` + `GEMINI.md`, serta meng-clone & memasang semua repo GitHub pendukung (`JuneYaooo/rea-video`, `gnipbao/moodreel`, `nexu-io/open-design`, `artemnovitckii/claude-animation-skills`, `hyperframes`, full GUI Chrome anti-popup, FFmpeg, Python/OpenCV/rembg).
> 3. Cek rilis portable Storytold Craft Suite (`storytold/effectcraft`, `storytold/filmcraft`, `storytold/soundcraft`, `storytold/texturecraft`, `storytold/vectorcraft`) & sesuaikan `mcp_config.json` jika dibutuhkan.
> 4. Verifikasi semuanya dan konfirmasi 65 skill siap dipakai produksi video.
> ```

### Atau Jalankan Manual via Terminal (1 Baris)
**Windows PowerShell:**
```powershell
git clone https://github.com/Sorosjenaka/Motion-Skill.git "$env:USERPROFILE\Motion-Skill"; powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\Motion-Skill\install.ps1" -InstallTools
```
**macOS / Linux:**
```bash
git clone https://github.com/Sorosjenaka/Motion-Skill.git "$HOME/Motion-Skill" && bash "$HOME/Motion-Skill/install.sh"
```

---

## Daftar Upstream GitHub Repos & Tools yang Dipasang (Detail di [`TOOLS_MANIFEST.md`](./TOOLS_MANIFEST.md))

| Kategori | Repository GitHub / Paket | Kegunaan |
|---|---|---|
| **Video Forensics** | `https://github.com/JuneYaooo/rea-video` | Bedah video referensi shot-by-shot, UVR stems, visual review, side-by-side compare |
| **Motion/Beat/Camera DNA** | `https://github.com/gnipbao/moodreel` | Ekstraksi BPM, kick/snare sync, kurva `camera-data.js`, `music-data.js`, `dossier` |
| **Design Studio + Engine** | `https://github.com/nexu-io/open-design` | Local-first OpenDesign studio, `od` CLI, MCP server, HyperFrames daemon |
| **Animation Skills** | `https://github.com/artemnovitckii/claude-animation-skills` | Koleksi skill animasi & motion-design tambahan |
| **Real SFX Search** | `https://github.com/Leonxlnx/earshot` | Pencarian & integrasi efek suara realistis |
| **VFX & NLE Craft Suite** | `https://github.com/storytold/effectcraft` · `filmcraft` · `soundcraft` · `texturecraft` · `vectorcraft` | Headless VFX compositor, NLE, DAW, PBR texture baker, & SVG vector engine + MCP |
| **Render Engine** | `npm install -g hyperframes` + `npx @puppeteer/browsers install chrome@stable` | Deterministic HTML/GSAP/Three.js -> MP4 render tanpa popup terminal Windows |
| **Media & Matting** | `ffmpeg` + Python (`opencv-python`, `pillow`, `numpy`, `rembg` / `birefnet-general-lite`) | Cutout karakter 0% halo, mux audio lossless `-c:a copy`, Zero-Defect QC |

---

## Isi Repository

| File / Folder | Isi |
|---|---|
| `skills/` | **65 Skills** lengkap (34 Style & VFX Packs + 31 Core Engines, Forensics, Craft CLIs & Audio/SFX) |
| `rules/` | Global Production Rules (`GEMINI_MOTION_RULES.md`, `character-pose-variety.md`, `session-continuity.md`) |
| `scripts/` | `qc_frame_crosscheck.py`, `mux_lossless_original_audio.ps1`, `prep_borderless_cutouts_template.py` |
| `TOOLS_MANIFEST.md` | Daftar lengkap seluruh GitHub repo, binary portable, paket NPM/Python, dan tips anti-popup |
| `BOOTSTRAP_PROMPT.md` | Prompt siap copy-paste untuk pindah ke laptop baru |
| `mcp_config.template.json` | Template konfigurasi MCP server (`effectcraft`, `filmcraft`, `open-design`, `codebase-memory-mcp`) |
| `install.ps1` / `install.sh` | Installer otomatis lintas device |

---

## Katalog Lengkap 65 Skills

### A. 34 Motion Graphics, Kinetic Typography, 3D & VFX Style Skills
1. `acid-lime-bento-zine-amv-3d-fx`
2. `ae-effect-stacks-hud-vfx`
3. `ae-volumetric-3d-kinetic-text-fx`
4. `amber-punk-scrapbook-hiphop-fx`
5. `aurora-saas-ui-launch-fx`
6. `bauhaus-dither-kinetic-type-fx`
7. `chibi-cyber-pixel-gaming-motion-fx`
8. `cinematic-ui-journal-amv-fx`
9. `crimson-cosmos-kinetic-lyric-3d-fx`
10. `crimson-gothic-zine-lyric-fx`
11. `cyber-blade-rift-motion-fx`
12. `detective-board-plot-twist-hype-3d-fx`
13. `dimensional-blade-rift-vfx`
14. `editorial-code-driven-motion-fx-50`
15. `editorial-wireframe-spline-explainer-fx`
16. `hyperframes-editorial-duo-launch-fx`
17. `ice-lightning-dragon-blade-vfx`
18. `interactive-ui-atelier-motion-fx`
19. `ios-liquid-ui-kinetic-lyric-fx`
20. `kinetic-3d-brand-hype-vfx`
21. `kinetic-vector-pop-typography-fx`
22. `macos-crt-desk-collage-3d-fx`
23. `noir-ink-manga-psychological-amv-fx`
24. `persona-jrpg-anime-ui-collage-fx`
25. `phonk-liquid-glass-ui-motion-fx`
26. `pop-brutalist-3d-sign-crt-kinetic-fx`
27. `popup-paper-diorama-motion-fx`
28. `reference-techwear-parkour-kinetic-showcase`
29. `reference-windah-collage-kinetic-lyric-edit`
30. `retro-vinyl-collage-kinetic-fx`
31. `swiss-horology-3d-editorial-fx`
32. `ui-kinetic-collage-zresin-fx`
33. `vogue-editorial-squad-motion-fx`
34. `y2k-arcade-pixel-kinetic-3d-fx`

### B. 31 Core Engines, Directors, Forensics, Craft CLIs & Audio/SFX Skills
- **Directors & Pipelines**: `bot-video-motions`, `elite-motion-editor-director`, `pro-js-motion-3d-animation-stack`, `open-design-workspace`
- **Video Forensics & Cloning**: `rea-video`, `moodreel`, `reverse-any-video`, `style-sampling`, `breakdown`
- **HyperFrames & Porting**: `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `hyperframes-to-after-effects`, `remotion-to-hyperframes`, `figma`, `slideshow`, `media-use`
- **Design & Visual Craft**: `motion-design`, `minimalistic-graphics`, `impeccable-design-polish`, `graph`, `map-route`, `low-poly`, `kurzgesagt`
- **Storytold Craft CLIs**: `soundcraft-daw`, `texturecraft-pbr`, `vectorcraft-svg`
- **Real Audio & Foley SFX**: `earshot`, `openverse-media-sfx`, `real-sound`, `real-sfx`
