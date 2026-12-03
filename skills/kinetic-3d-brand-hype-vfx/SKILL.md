---
name: kinetic-3d-brand-hype-vfx
description: High-octane Full HD 1920x1080 @ 60fps (11.11s, 20 beats @ 108 BPM, 667 frames) Code-Rendered 3D Extruded Kinetic Typography, Dual Counter-Rotating Circular Text Rings, 3 Solid Futuristic 3D Architectural Environments (Dark Cyber-Arena, Neo-Cyber Metropolis Night Skyline & 3D Metallic Octagonal Light-Gate Tunnel), Clean Uncluttered 60fps Non-Rigid Living 3D Characters, Studio 48kHz Cinematic Luxury Dark-Bass Audio, and Animated Neon Cursive Write-On Signature System reverse-engineered via rea-video. Use this skill whenever the user wants to turn any brand logo, custom hype slogans/lyrics, and optional 3D mascot/character into a flagship HDR 3D kinetic typography brand commercial — 100% CPU-Safe headless on Windows.
---

# Kinetic 3D Brand Hype VFX (V3 Architectural Stage & Clean Living Hero Standard)

> **Reverse-Engineered via `rea-video` (`11.11s @ 60fps, 108.0 BPM = 20 Beats, 9 Scenes`)**
> 100% CPU-Safe Headless Rendering (Python 3D Pinhole Projection + 14-Slice 3D Extrusion + 3 Solid 3D Architectural Environments + Linear-HDR ACES Filmic Bloom + FFmpeg `-threads 4` + FilmCraft `--gpu-rendering off`).

---

## 1. Visual Architecture & V3 Signature Techniques
1. **3 Rich Solid Futuristic 3D Architectural Environments (ZERO Empty Black Matrix Wireframe Void)**:
   - Prefer `scripts/render_optimum_kinetic_3d_v3_arena_1080p60.py` as the flagship renderer! Replaces empty black Matrix wireframe grids/starfields with 3 solid, richly lit futuristic stages with parallax camera zoom/pan:
     - **Environment A (`env_arena`) — Dark Luxury Futuristic Cyber-Arena / Esports Main Stage**: Receding monolithic brushed-titanium pillars, embedded vertical Cyan/Violet LED light columns reflected on a wet obsidian stage floor, overhead trusses, and diagonal volumetric stadium god-rays.
     - **Environment B (`env_skyline`) — Neo-Cyber Metropolis Night Skyline & Reflective Rooftop Deck**: Deep twilight-indigo horizon mist, 3 layered futuristic skyscraper silhouettes with illuminated window strips and rooftop beacons, wet rooftop skyline reflection, and gentle DoF background separation.
     - **Environment C (`draw_env_architectural_tunnel`) — 3D Metallic Octagonal Light-Gate Corridor**: 10 solid brushed-steel octagonal architectural portal frames with recessed neon light bars rushing toward camera in true 3D perspective.
2. **True 3D Extruded Typography & 3D Extruded Brand Logo (`draw_3d_extruded_mask` / `draw_3d_extruded_logo`)**:
   - Projects supersampled glyph & logo planes through a true `3×3` pinhole 3D camera matrix (`rx, ry, rz`, `(tx, ty, tz)`, `FOCAL=1320`) with `10–14` back-to-front Z-extruded metallic depth slices, specular top-lit front bevel, and wet stage floor reflections.
3. **Balanced Hero Placement & Clean Uncluttered 60fps Living Character (`render_clean_living_character`)**:
   - **Placement Rule**: NEVER park characters awkwardly on the far-right margin! Use **dead-center hero symmetry** (Logo, `GO!` sprint, Tunnel Air-Kick, Boss `POWER.` stance, Mirror, Climax) or **natural Left-Center Hero → Right-Center Headline editorial flow** (`now`, `01 — BEYOND`, `02 — POWER`, `03 — NEXT-GEN`, `always unreal`, Outro) so the hero's body/gaze naturally leads into the typography with zero overlap.
   - **Zero-Clutter Character Rule**: NEVER wrap noisy helical ribbons, fractal lightning scribbles, or bloom-washed ghost clones across the character's face/body (`glow_mul=0.0` on character blits). Keep pure crisp 8K lighting + continuous **60fps anatomical non-rigid mesh deformation (`cv2.remap`)** (beat head-nod/tilt, breathing chest, squash-stretch, agile limb motion) + subtle photorealistic directional studio rim-light (`rim_str ~ 0.34–0.40`) + grounded dark contact shadow + glossy floor reflection across all 6 spotless 3D action poses (`launch`, `draw`, `airkick`, `slash`, `over_shoulder`, `hero`).
4. **Cinematic Luxury Dark-Bass 48 kHz Stereo Soundtrack (`scripts/build_optimum_v3_cinematic_bass.py`)**:
   - Avoid chiptune/video-game FM plucks or cheap pew-pew laser zaps! Synthesize a warm, velvety **D-minor Cinematic Dark-Bass / Electronic Trap trailer score** (`108.0 BPM`, `48 kHz Stereo`, `RMS -8.5 dBFS`, `Peak -1.0 dBFS`) featuring rich analog Reese sub-bass, dark low-brass trailer chords, glossy atmospheric electric-piano arpeggio with stereo hall reverb, punchy modern drums, smooth filtered air whooshes, and deep sub-booms locked to exact scene cuts.

---

## 2. Exact 9-Scene `108.0 BPM` V3 Choreography Blueprint (`667 Frames @ 60fps`)

| Scene | Timecode | Stage | Visual & Character Choreography |
|---|---|---|---|
| **1. Arena Logo & Dual Rings** | `0.000–0.650s` | Cyber-Arena | Dead-center 3D extruded Chrome Brand Logo inside 2 counter-rotating kinetic text rings + hollow wireframe backdrop + wet arena floor reflection. |
| **2. Center `GO!` Sprint → Left `now` Vault** | `0.650–1.550s` | Night Skyline | Dead-center sprinting hero (`pose_launch`) bursting forward in front of towering `GO!` → hero shifts cleanly left-center vaulting toward neon-lime `now`. |
| **3. Chapter `01 — BEYOND`** | `1.550–2.850s` | Cyber-Arena | Clean left-center blade-draw hero (`pose_draw`) grounded on wet arena stage + zero-overlap 4-tier right editorial stack (`01 — BEYOND / BEYOND / EVERY / LIMITS. / zero limits`). |
| **4. Octagonal Tunnel Air-Kick & `02 — POWER`** | `2.850–4.450s` | Light-Gate Tunnel | Razor-sharp mid-air hero (`pose_airkick`) soaring dead-center between `SPEED` above and `UNSTOPPABLE` below → left-center flying kick colliding with diagonal energy beam next to `02 — POWER / SPEED`. |
| **5. Boss Ring `POWER.`** | `4.450–5.250s` | Cyber-Arena | Dead-center over-shoulder Boss Hero (`pose_over_shoulder`) framed in front of crowning 3D `POWER.` + spinning circular text ring. |
| **6. `next! GEN` → Left Slash → `always unreal`** | `5.250–7.700s` | Night Skyline | `next! / GEN` rooftop laser punch → left-center leaping slash (`pose_slash`) cutting across `03 — NEXT-GEN / BUILT / DIFFERENT` → left-center over-shoulder hero looking right at `always / unreal` + rotating halo ring. |
| **7. Symmetrical 3D Mirror** | `7.700–8.750s` | Light-Gate Tunnel | Warp rush into natural 3-line top-and-bottom mirrored 3D typography (`POWER / with no / LIMITS`). |
| **8. Climax 3D Stack** | `8.750–9.800s` | Cyber-Arena | Symmetrical 3-row 3D extruded climax (`PRECISION / OPTIMUM / pure power`) inside giant rotating violet-cyan kinetic ring. |
| **9. Clean Arena Neon Write-On Outro** | `9.800–11.111s` | Cyber-Arena | Clean uncluttered living hero (`pose_hero`) grounded left-center looking right at `- POWERED BY -` + 3D Chrome Logo + real-time animated glowing cursive write-on stroke + curved neon underline sweep. |

---

## 3. Customization, CPU-Safe Execution & Mandatory Zero-Defect Gate
- **Customize Copy, Palette & Audio**: Edit `T[...]` strings, ring text strings, and Linear-HDR colors in `scripts/render_optimum_kinetic_3d_v3_arena_1080p60.py`, and generate the studio soundtrack via `scripts/build_optimum_v3_cinematic_bass.py`.
- **Rule #16 Screen Isolation**: Whenever analyzing a phone-recorded reference clip of a monitor, always isolate 100% of the inner video canvas and synthesize clean `48 kHz Stereo` studio audio (zero room chatter).
- **Zero-Defect Gate**:
  1. Run `--preview-only` (Checkpoint 2) and visually verify rich non-Matrix backgrounds, balanced center/left-center hero placement, zero cluttered character overlays, and zero text overlap before full render.
  2. Render with `--workers 4` (`ffmpeg -threads 4`) and export via FilmCraft (`--gpu-rendering off`, `scripts/assemble_optimum_kinetic_3d_v3.jsonl`).
  3. Inspect all `0.25s` contact sheets (`black_frames: []`, `frozen_runs: []`), `0.15s` transition strips (`rea-video tiles --every 0.15`), AND directly watch & listen to the final `.mp4` via `read_file`.

## Verified V4 `@get_optimum` Factual Product Showcase Preset (`1080p60`, `11.11s` / `667 frames`)

Upgrade pattern (`scripts/render_optimum_kinetic_3d_v4_getoptimum_1080p60.py` + `scripts/assemble_optimum_kinetic_3d_v4.jsonl`) that replaces generic hype filler with verified product specs and live Ethereum Mainnet telemetry without losing V3's 3 solid 3D environments, 48 kHz dark-bass timing, or clean silhouette rules:

- **Scene 1 (`0.00–0.65s`, Cyber-Arena)**: Wireframe `OPTIMUM`, 3D metallic `∞`, rotating `"OPTIMUM • UNIVERSAL DATA ACCELERATION • RLNC •"` ring.
- **Scene 2 (`0.65–1.55s`, Metropolis Skyline)**: `"DATA / MOVEMENT SETS THE CEILING."` stacked cleanly above centered leaping hero (`scale=0.86`) -> left vault into `"OPTIMUM RAISES IT. / RLNC / RANDOM LINEAR NETWORK CODING"`. Note: matched bounce curves (`0.85x` subtitle / `0.45x` display) prevent transient `t=1.05s` bounce collisions.
- **Scene 3 (`1.55–2.85s`, Cyber-Arena)**: `"01 — MEMORY LAYER / UNIVERSAL DATA NETWORK. / powered by RLNC"` beside clean unsheathe hero.
- **Scene 4 (`2.85–4.45s`, Octagonal Tunnel)**: Left-positioned `C_airkick` beside `"RLNC P2P ENGINE / mump2p / 2-4x FASTER"` (zero torso/head text occlusion) -> diagonal kick laser sweep into `"02 — PROPAGATION / >200ms / LATENCY ADVANTAGE"`.
- **Scene 5 (`4.45–5.25s`, Cyber-Arena Boss)**: `"BLOCKS ARRIVE FASTER / 93% FIRST"` placed cleanly above both the `"SIGNAL & ACCELERATE • MUMP2P • ETHEREUM MAINNET •"` ring (`scale=0.82`) and over-shoulder hero (`scale=0.88`).
- **Scene 6 (`5.25–7.70s`, Skyline)**: `"$7.7B+ / ETH BOOSTED / 7.8% OF ALL STAKED ETH ON MAINNET"` -> `"03 — MAINNET LIVE / 20+ / PARTNERS / ETHER.FI · BLOCKDAEMON · NANSEN · DSRV"` above horizon -> `"ZERO CONSENSUS CHANGE / SIGNAL & / ACCELERATE"` centered inside rotating `LIBP2P / MIT RESEARCH` ring.
- **Scene 7 (`7.70–8.75s`, Tunnel Mirror)**: `"MEMORY / layer for / WEB3"` with subtle ceiling/floor reflections.
- **Scene 8 (`8.75–9.80s`, Arena Climax)**: `"ZERO CEILING / OPTIMUM / mump2p · RLNC"` inside `"2-4X FASTER • 93% FIRST • $7.7B+ BOOSTED •"` ring.
- **Scene 9 (`9.80–11.11s`, Official Outro)**: `"GETOPTIMUM.XYZ  •  @GET_OPTIMUM"`, chrome 3D `∞`, neon cursive write-on `Optimum`, and `"UNIVERSAL DATA ACCELERATION  •  MIT RLNC"`.
