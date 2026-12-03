---
name: ice-lightning-dragon-blade-vfx
description: Flagship Full HD 1920x1080 @ 60fps (14.667s, 880 frames) Dark Obsidian Linear-HDR Ice & Lightning Dragon Cyber-Blade Portal VFX, Surgical Zero-Halo Matting, and 48kHz Dark Cyber-Trap Sound-Design System (V5 Zero-Defect Standard). Use this skill whenever the user wants to turn any 3D character, custom redesigned cyber/fantasy weapon, and brand logo into a cinema-grade dark-theme action showcase featuring glossy obsidian mirror floors, live crackling blade electricity, turbulent FBM plasma storm vortices, spacetime glass fractures, an 8K living dragon eye awakening inside a frozen glacial-ice dimensional portal (volumetric 2D cryo-mist + 48 3D faceted ice crystal clusters + continuous eyelid opening & reptilian blink + Ice & High-Voltage Lightning overcharge), explosive shard cleave, dark halftone wipe, coaxial 60fps spinning electric blade-to-sheath click-lock, and a pure 3D metallic brand logo finale (zero text, zero simple circles, volumetric god-rays, ice shards & hugging lightning) — all 100% CPU-Safe headless on Windows.
---

# Ice & Lightning Dragon Blade VFX — V5 Full HD 60fps Linear-HDR System

> **Battle-Tested V5 Zero-Defect Production Pipeline (`1920×1080 @ 60.0 fps`, `880 frames`, `14.667s`, `129.2 BPM`, `48 kHz Stereo`)**
> Designed for **100% Dark Obsidian Aesthetics**, **0% AI Slop / 0% Black Halos / 0% Clutter Text**, and **100% CPU-Safe Headless Execution** (Python 4-worker pool + FFmpeg `-threads 4` + FilmCraft CLI `--gpu-rendering off`).

---

## 1. Visual Identity & Linear-HDR Architecture

Unlike bright-paper anime edits, this system runs end-to-end in **Linear-HDR (`float32` RGB) + ACES Filmic Tonemapping** with 3-scale optical Gaussian bloom, subtle procedural film grain, and glossy dark-obsidian studio floor reflections:

- **100% Dark Obsidian Theme**: Deep obsidian studio backdrop (`#04060D` base with subtle cyan-indigo rim spotlight & mirror floor horizon) transitioning seamlessly into pitch-black spacetime void.
- **Zero Text Clutter**: Never render decorative HUD labels, subtitles, protocol numbers, or card borders — finish strictly with the **pure gleaming 3D Metallic Brand Logo** (`optimum_logo.png` or user's brand mark).
- **Zero Plain Vector Circles**: Every energy ring, portal, shockwave, and finale aura uses **turbulent FBM plasma/storm fields**, **recursive midpoint-displacement fractal lightning (`draw_fractal_lightning`)**, **solid 3-facet refractive 3D glacial ice spikes (`draw_glacial_ice_spike`)**, and **window-tapered volumetric god-rays**.
- **Full Theme & Weapon Swappability**: Swap `C_ICE`, `C_CYAN`, `C_LIME`, `C_VIOLET` (Linear HDR colors) and the 7 asset sprites to adapt to any character, weapon, elemental style, or brand logo (presets documented in `references/architecture_and_prompts.md`).

---

## 2. Exact 6-Act Choreography & `129.2 BPM` Cue Architecture (`880 Frames`)

| Act | Timecode (Frames) | Visual Choreography | VFX & Audio Sync Signature |
|---|---|---|---|
| **Act 1 — Obsidian Studio & Eclipse Storm** | `0.00–1.12s` (`f000–067`) | Dark obsidian mirror-floor studio. Hero in swagger pose + upright flush-sheathed weapon (`0.00–0.44s`), subtle cyan-lime blade electricity. At `0.44s`, hero snaps into quick-draw stance (`ease_out_back`) as a turbulent FBM eclipse storm ring with fractal lightning arcs expands into void. | Glossy floor reflection (`floor_reflect_y`), live 24Hz crackling sword blade electricity, FBM swirling inner storm clouds, 808 drop + metallic charge build. |
| **Act 2 — Storm Vortex & 60fps Electric Slash** | `1.12–3.23s` (`f067–193`) | `1.12–2.78s`: Giant pulsing FBM storm ring + 11 crackling fractal lightning arcs + 2 high-voltage tethers feeding the charging hilt + 55 orbiting sparks + physical sparks shooting off the collar. `2.78–3.23s`: Explosive diagonal hard-light plasma slash beam + 5-subframe 60fps motion-blurred leaping hero (`pose_slash`) + RGB split strictly on background + damped camera shake. | Beat-synced ring pulse (`0.4644s` = `129.2 BPM`), FM sword unsheathe *SHIIING!* + sub impact drop at `2.78s`. |
| **Act 3 — Vacuum Hairline & Glass Fracture** | `3.23–3.85s` (`f193–230`) | Dramatic negative-space hold: empty titanium scabbard drifts bottom-left while a curved glowing diagonal hairline cuts across pitch-black space. At `3.58–3.85s`, 26 branching spacetime glass fracture cracks splinter out along the cut. | `ease_in_cubic` hairline flare, layered glass-fracture crackle SFX at `3.65s`. |
| **Act 4 — Frozen Glacial Portal, Living 8K Dragon Eye & Ice-Lightning Overcharge** | `3.85–9.95s` (`f231–596`) | **Portal Opening (`3.85–4.77s`)**: Diagonal cut tears open into a jagged shattered-glass dimensional portal with an **instant sub-zero glacial ice blast** — silky **2D world-space volumetric cryo-mist**, **48 bold 3D translucent faceted glacial ice crystal clusters**, **42 beveled refractive obsidian-glass shards**, frozen mirror crack webs, and **78 floating diamond frost motes**. Behind the clearing ice flash, the scaly obsidian eyelid opens **100% continuously (`4.13–4.77s`)** revealing the living 8K dragon eye.<br>**Living Gaze & Blink (`4.77–7.80s`)**: `cv2.remap` vertical slit pupil contraction, subtle predatory gaze drift, hoarfrost glaze along outer scales, and a natural reptilian eyelid blink (`7.10–7.38s`).<br>**Ice & Lightning Dragon Overcharge (`7.80–9.18s`)**: 28 razor ice spears + 10–22 branching high-voltage lightning corona bolts erupt from the iris perimeter (with `slit_protect` keeping the black vertical slit fierce & crisp).<br>**Shatter Cleave (`9.18–9.95s`)**: Second diagonal slash violently explodes all 42 glass shards + 48 ice spikes outward with chromatic shockwave & leaping hero! | True 2D Cartesian FBM cryo-mist (ZERO concentric zebra banding), continuous single-branch eyelid aperture (ZERO snap!), ancient dragon sub-growl (`4.38s`), rising ice-lightning charge, shattering glass & thunder cleave (`9.18s`). |
| **Act 5 — Dark Halftone Wipe, Coaxial Electric Spin & Flush Lock** | `9.95–12.75s` (`f597–764`) | `9.95–10.60s`: Diagonal dark-mode halftone dot wipe reveals the obsidian studio. `9.95–10.97s`: 3-subframe motion-blurred spinning electric sword aligns cleanly onto exact `+17.5°` collinear axis with live blade electricity. `10.97–11.58s`: Sword slides blade-tip-first cleanly behind the flat-collar titanium scabbard mouth with sparks fading as blade enters. `11.58s`: Single-guard flush lock **CLACK-PING!** discharges a turbulent FBM shockwave + 6 fractal lightning forks + anamorphic glint. `11.80–12.75s`: Seamless macro glide rotating the flush locked weapon upright (`+17.5° → +104.5°`). | Exact collinear vector alignment (`ANG_DEG=17.5`), zero duplicate crossguard, Doppler blade whooshes + tactile metallic sheath-lock *CLACK-PING!* at `11.58s`. |
| **Act 6 — Pure 3D Metallic Brand Logo Finale** | `12.75–14.67s` (`f765–879`) | Clean dark obsidian studio with glossy mirror floor reflections. Left: 3D hero resting electric blade on shoulder with subtle breathing motion. Center: upright flush locked weapon gently floating. Right (`13.35s`): Fast transient plasma shockwave (dissipates completely in `0.55s` — zero static circle!) unveils the **pure gleaming 3D Metallic Brand Logo** with diagonal chrome sheen sweep, **window-tapered radial volumetric god-rays**, **18 faceted glacial ice shards**, and **8+2 high-voltage lightning arcs hugging the real logo contour**. | Zero text anywhere, strict radial ROI windowing (ZERO rectangular box edges), luxury orchestral-sub logo boom at `13.35s`. |

---

## 3. Mandatory Anti-Slop & Engineering Safeguards (Zero-Defect Rules)

Follow every one of these battle-tested V5 rules to avoid repeating common visual defects:

1. **Surgical Dark-Background Cutout Matting (`scripts/fix_assets_surgical_matte.py`)**:
   - Generate all single-subject 3D character poses & weapon renders on pure `#000000` black with cool dark rim lighting.
   - **Never evaluate dark-bg cutouts on dark obsidian!** Always inspect at **250% macro zoom on bright cyan `#247896`** (`qc_macro_zoom_V5_SPOTLESS_6PANELS.jpg`), which exposes every 1px dark rim, trapped black pocket, or eaten handle/trouser chunk.
   - Use **ultra-tight exterior border flood-fill (`mx <= 6.5–7.5`)** so dark charcoal fabrics and ergonomic handles are never eroded.
   - **Handle Solidification**: Apply `33×33` morphological closing + Telea charcoal inpaint strictly inside the handle ROI so dark ergonomic finger-grooves stay 100% solid.
   - **Crossguard Rim & Hollow Cavity**: Strip exterior black shadow crescents using **exterior-connected flood-fill ONLY (`guard_zone & mx < 42`)** — NEVER unconstrained pixel thresholds that can jump across a bright bevel and orphan a 1px sliver — then punch ONLY the hollow cavity (`area 1200–15000`) and keep the single largest connected component.
   - **Character Bright-Adjacent Cleanup**: Heal narrow trouser folds (`15×15` closing in lower clothing band), punch trapped `#000000` pockets adjacent to bright surfaces (fingers/guard/cheek) while keeping `visor_protect` strictly **inside** the visor emblem (never extending past the cheek onto a shoulder blade!), strip dark blade glow halos strictly inside `blade_halo_box_frac` (`mx < 88`), and run edge color decontamination on semi-transparent borders.
2. **True 2D World-Space FBM for Cryo-Mist (Zero Concentric Contour Ripples)**:
   - Never sample polar FBM indexed by `rim_dist` for mist clouds (it produces topographic onion-ring striping). Always sum 3 octaves of 2D world-space `sample_fbm_2d(gx, gy)` masked by smooth Gaussian `rim_dist` falloff.
3. **Strict Radial Window Tapering on Localized HDR Glow ROIs**:
   - Every localized ROI glow (`add_hdr_anamorphic_flare`, Act 6 volumetric god-rays/nebula) MUST multiply by `clip(1.0 - (r / (pad - 25))^2, 0, 1)^2.2` reaching strictly `0.0` well inside the ROI border so no faint square box boundary can ever appear.
4. **100% Continuous Eyelid & Flash Blending**:
   - Never split the dragon-eye flash and eyelid opening into separate `if / elif` branches that reset `open_amt` mid-transition. Compute `open_amt` continuously across the entire opening window (`tl = 0.28..0.92`) underneath the smoothly decaying cryo-flash veil (`tl < 0.54`).
5. **Single-Guard Flush Weapon Construction**:
   - If the AI scabbard render duplicates the sword crossguard on the sheath mouth, crop/machine a clean flat brushed-titanium mouth collar (`cyber_sheath_clean.png`) and composite the spotless hilt + hollow crossguard flush onto it (`cyber_sheathed_flush.png`).

---

## 4. End-to-End 100% CPU-Safe Workflow & Hard-Gate QC Checklist

1. **Prepare & Clean Assets**:
   - Generate or collect: `pose_draw`, `pose_slash`, `pose_hero`, `cyber_blade_pair`, `living_dragon_eye`, `brand_logo` (see `references/architecture_and_prompts.md`).
   - Run `python scripts/fix_assets_surgical_matte.py` -> **Checkpoint 1**: Visually inspect the 6-panel 250% macro zoom proof on bright cyan `#247896` + run `qc_frame_crosscheck.py --cutouts-dir` (`0` critical issues).
2. **Synthesize & Master 48 kHz Stereo Soundtrack**:
   - Run `python scripts/build_dark_cyber_soundtrack.py` -> outputs `14.667s`, `48 kHz Stereo WAV`, `129.2 BPM`, `-6.7 dBFS RMS`, `-1.0 dBFS True Peak`. Verify audio cleanly via `read_file`.
3. **Checkpoint 2 — Full HD `1920×1080` Preview Audit**:
   - Run `python scripts/render_ice_lightning_dragon_1080p60.py --preview-only` -> visually inspect the 9-panel grid AND full-res `1920×1080` PNGs (`4.28s` Portal Ice, `5.95s` Dragon Eye Ice, `8.65s` Ice-Lightning Overcharge, `14.25s` Clean Finale) via `read_file`. Fix any defect before full render.
4. **Full 880-Frame CPU-Safe Render & FilmCraft Export**:
   - Render video: `python scripts/render_ice_lightning_dragon_1080p60.py --workers 4` (~7–8 min on 8-core CPU, `ffmpeg -threads 4`, 0% GPU).
   - Assemble & export headless via FilmCraft:
     ```powershell
     filmcraft-cli.exe --save-as Master.fcproj run scripts/assemble_filmcraft_template.jsonl
     filmcraft-cli.exe --project Master.fcproj export Master_1080p60.mp4 --format h264 --quality 95 --gpu-rendering off
     ```
5. **Pre-Completion Frame-by-Frame Zero-Defect Hard Gate**:
   - Verify `ffprobe`: `1920×1080`, `60/1 fps`, `880 frames`, `48000 Hz stereo`, `offlineMedia: []`, `warnings: []`.
   - Extract full `0.25s` contact sheets (`qc_frame_crosscheck.py --interval 0.25`, must report `black_frames: []`, `frozen_runs: []`) + `0.15s` high-speed transition strips (`rea-video tiles --start ... --end ... --every 0.15`) at Portal Opening (`3.70–4.75s`), Ice-Lightning Cleave (`8.10–9.30s`), and Finale (`13.30–14.50s`).
   - Visually inspect **ALL** contact sheets and transition strips AND **directly watch the final `.mp4` via `read_file`**.
   - **Zero-Tolerance Fast Fix Loop**: If even a 1–2 frame continuity glitch appears anywhere, fix the exact frames in `render_ice_lightning_dragon_1080p60.py`, run `scripts/patch_frame_range.py` (~60s instead of 8 min!), re-export via FilmCraft (`--gpu-rendering off`), and re-verify until **100.00% spotless**.
