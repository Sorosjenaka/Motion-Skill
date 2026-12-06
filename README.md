# Motion-Skill — Portable AI Video Motion, VFX & Animation Studio Backup

Backup menyeluruh **90 Motion Graphics, VFX, Kinetic Typography, 3D/2.5D Animation, Explainer, Audio/SFX, Forensics (`rea-video` & `moodreel`), HyperFrames/GSAP/Three.js Stack Skills, Global Production Rules, AE-Pro/Three.js Core Scripts, QA Hard-Gate Scripts, dan Daftar Lengkap Repo GitHub & Tools Pendukung** — siap pindah ke laptop baru kapan saja tanpa perlu membawa folder kerja lokal.

---

## Cara Pindah ke Laptop Baru (Paling Praktis: Cukup Copy-Paste 1 Prompt!)

Buka AI Agent (**Antigravity / Claude Code / Gemini CLI**) di laptop baru, lalu tempel prompt lengkap yang ada di **[BOOTSTRAP_PROMPT.md](./BOOTSTRAP_PROMPT.md)** (atau langsung copy-paste blok di bawah):

> ```text
> Tolong setup seluruh environment Motion Video, VFX, 3D Animation, & Forensics Studio saya di laptop ini dari repo GitHub:
> https://github.com/Sorosjenaka/Motion-Skill
>
> Baca `README.md`, `TOOLS_MANIFEST.md`, dan `mcp_config.template.json`, lalu jalankan otomatis:
> 1. Clone repo ini ke `%USERPROFILE%\Motion-Skill` (atau `~/Motion-Skill` di macOS/Linux).
> 2. Jalankan `install.ps1 -InstallTools` (Windows) atau `install.sh` (macOS/Linux) untuk memuat seluruh 90 Motion & VFX skills ke `.gemini/config/skills/` & `.claude/skills/`, menyalin global rules ke `.gemini/config/rules/` + `GEMINI.md`, serta meng-clone & memasang semua repo GitHub pendukung (`JuneYaooo/rea-video`, `gnipbao/moodreel`, `nexu-io/open-design`, `artemnovitckii/claude-animation-skills`, `hyperframes`, full GUI Chrome anti-popup, FFmpeg, Python/OpenCV/rembg).
> 3. Cek rilis portable Storytold Craft Suite (`storytold/effectcraft`, `storytold/filmcraft`, `storytold/soundcraft`, `storytold/texturecraft`, `storytold/vectorcraft`) & sesuaikan `mcp_config.json` jika dibutuhkan.
> 4. Verifikasi semuanya dan konfirmasi 90 skill siap dipakai produksi video.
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
| **Render Engine** | `npm install -g hyperframes` + Three.js 0.187 + `puppeteer-core` SwiftShader | Deterministic HTML/GSAP/Three.js -> MP4 render tanpa popup terminal Windows |
| **Media & Matting** | `ffmpeg` + Python (`opencv-python`, `pillow`, `numpy`, `scipy`, `rembg` / `birefnet-general-lite`) | Cutout karakter 0% halo, mux audio lossless, linear Deep Glow, Zero-Defect QC |

---

## Isi Repository

| File / Folder | Isi |
|---|---|
| `skills/` | **90 Skills** lengkap (**59 Style, VFX & Explainer Packs** + **31 Core Engines, Forensics, Craft CLIs & Audio/SFX**) |
| `rules/` | Global Production Rules (`GEMINI_MOTION_RULES.md`, `character-pose-variety.md`, `session-continuity.md`) |
| `scripts/` | `ae_pro_core.py`, `build_glyph_shapes.py`, `extract_audio_and_beats.py`, `hard_gate_qc.py`, `qc_frame_crosscheck.py`, `mux_lossless_original_audio.ps1`, `prep_borderless_cutouts_template.py` |
| `TOOLS_MANIFEST.md` | Daftar lengkap seluruh GitHub repo, binary portable, paket NPM/Python, dan tips anti-popup |
| `BOOTSTRAP_PROMPT.md` | Prompt siap copy-paste untuk pindah ke laptop baru |
| `mcp_config.template.json` | Template konfigurasi MCP server (`effectcraft`, `filmcraft`, `open-design`, `codebase-memory-mcp`) |
| `install.ps1` / `install.sh` | Installer otomatis lintas device |

---

## Katalog Lengkap 90 Skills

### A. 59 Motion Graphics, Kinetic Typography, 3D, VFX & Explainer Style Skills
1. `acid-lime-bento-zine-amv-3d-fx`
2. `ae-effect-stacks-hud-vfx`
3. `ae-volumetric-3d-kinetic-text-fx`
4. `amber-punk-scrapbook-hiphop-fx`
5. `ao-soros-3d-13cuts-trailer-fx`
6. `aurora-saas-ui-launch-fx`
7. `bangkok-blue-hologram-kinetic-fx`
8. `bauhaus-dither-kinetic-type-fx`
9. `bauhaus-pagepeel-dome-collage-3d-fx`
10. `chameleon-kinetic-ui-3d-lyric-fx`
11. `chibi-cyber-pixel-gaming-motion-fx`
12. `cinematic-ui-journal-amv-fx`
13. `crimson-cosmos-kinetic-lyric-3d-fx`
14. `crimson-gothic-zine-lyric-fx`
15. `crimson-hiphop-3dprop-lyric-fx`
16. `crimson-studio-doodle-ig-kinetic-fx`
17. `cyber-blade-rift-motion-fx`
18. `dark-manga-3dcrt-deepglow-amv-fx`
19. `detective-board-plot-twist-hype-3d-fx`
20. `dimensional-blade-rift-vfx`
21. `editorial-code-driven-motion-fx-50`
22. `editorial-wireframe-spline-explainer-fx`
23. `fluted-glass-ai-agent-ui-fx`
24. `hyperframes-editorial-duo-launch-fx`
25. `ice-lightning-dragon-blade-vfx`
26. `interactive-ui-atelier-motion-fx`
27. `ios-desk-metaloop-ticket-fx`
28. `ios-liquid-ui-kinetic-lyric-fx`
29. `kinetic-3d-brand-hype-vfx`
30. `kinetic-vector-pop-typography-fx`
31. `macos-crt-desk-collage-3d-fx`
32. `manga-excalidraw-classroom-explainer-fx`
33. `moneytrees-ink-halftone-editorial-fx`
34. `neobrutalist-cyberhud-ae-glitch-fx`
35. `noir-ink-manga-psychological-amv-fx`
36. `persona-jrpg-anime-ui-collage-fx`
37. `persona4-midnight-channel-tv-fx`
38. `persona5-phantom-heist-crimson-fx`
39. `phonk-liquid-glass-ui-motion-fx`
40. `pop-brutalist-3d-sign-crt-kinetic-fx`
41. `popup-paper-diorama-motion-fx`
42. `reference-techwear-parkour-kinetic-showcase`
43. `reference-windah-collage-kinetic-lyric-edit`
44. `retro-ios6-pastel-stickerbomb-fx`
45. `retro-vinyl-collage-kinetic-fx`
46. `runitup-y2k-zine-toaster-collage-fx`
47. `social-ui-3dcorner-lcd-mograph-fx`
48. `split-screen-protocol-research-explainer-fx`
49. `swiss-aperture-kinetic-iris-fx`
50. `swiss-event-recap-mascot-reel-fx`
51. `swiss-horology-3d-editorial-fx`
52. `symphony-3d-volumetric-amv-fx`
53. `ui-kinetic-collage-zresin-fx`
54. `velvet-noir-marionette-lyric-fx`
55. `vinyl-wave-bento-amv-fx`
56. `vogue-editorial-squad-motion-fx`
57. `watchparty-podcast-mascot-companion-fx`
58. `y2k-arcade-pixel-kinetic-3d-fx`
59. `y2k-poppunk-collage-template-fx`

### B. 31 Core Engines, Directors, Forensics, Craft CLIs & Audio/SFX Skills
- **Directors & Pipelines**: `bot-video-motions`, `elite-motion-editor-director`, `pro-js-motion-3d-animation-stack`, `open-design-workspace`
- **Video Forensics & Cloning**: `rea-video`, `moodreel`, `reverse-any-video`, `style-sampling`, `breakdown`
- **HyperFrames & Porting**: `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `hyperframes-to-after-effects`, `remotion-to-hyperframes`, `figma`, `slideshow`, `media-use`
- **Design & Visual Craft**: `motion-design`, `minimalistic-graphics`, `impeccable-design-polish`, `graph`, `map-route`, `low-poly`, `kurzgesagt`
- **Storytold Craft CLIs**: `soundcraft-daw`, `texturecraft-pbr`, `vectorcraft-svg`
- **Real Audio & Foley SFX**: `earshot`, `openverse-media-sfx`, `real-sound`, `real-sfx`
