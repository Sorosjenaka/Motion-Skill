# Architecture Reference, Asset Prompts & Elemental Theme Presets

## 1. Dark Rim-Lit Single-Subject 3D Asset Prompt Blueprints
Always generate characters & weapons on **pure flat `#000000` pitch-black background** with cool directional rim lighting (never on bright white or mid-grey, which contaminates dark jackets and glowing plasma blades!):

1. **`pose_draw` (Quick-Draw Stance — Acts 1–2)**:
   > *"Single 3D vinyl/Pixar-style stylized character [insert character identity], crouched in intense samurai quick-draw stance holding [custom redesigned futuristic sword] partially unsheathed across waist, glowing [primary/accent] blade edge peeking from brushed-titanium scabbard, crisp cool cyan & violet studio rim lighting, pure flat pitch-black #000000 background, centered full body with padding, no text, no floor, no shadows on background, 8K octane render."*
2. **`pose_slash` (Airborne Diagonal Slash Leap — Acts 2 & 4 Cleave)**:
   > *"Single 3D stylized character [insert character identity] mid-air in dynamic diagonal forward-leaping sword slash pose, wielding fully unsheathed [custom sword] extended upward-right with glowing plasma edge, scabbard strapped at hip, intense cinematic rim lighting, pure flat pitch-black #000000 background, centered full body with padding, no text, 8K octane render."*
3. **`pose_hero` (Cool Shoulder-Rest Swagger Pose — Acts 1 & 6 Finale)**:
   > *"Single 3D stylized character [insert character identity] standing confidently facing camera, resting glowing [custom sword] casually over right shoulder with one hand on carbon-fiber hilt and other hand in jacket pocket, empty cyber scabbard at waist, sleek dark rim lighting, pure flat pitch-black #000000 background, centered full body with generous margin, no text, 8K octane render."*
4. **`cyber_blade_pair` (Orthographic Hero Weapon & Scabbard Pair)**:
   > *"Studio orthographic product render on pure flat pitch-black #000000 background showing TWO horizontally aligned weapons stacked cleanly with wide black gap between them: TOP = fully unsheathed futuristic cyber-plasma sword (ergonomic dark gunmetal handle on left, hollow silver [brand symbol] crossguard, sleek brushed-steel blade with glowing [cyan-lime] edge pointing right); BOTTOM = matching dark brushed-titanium scabbard with glowing circuit lines and flat metal mouth collar on left (NO duplicate crossguard on sheath), crisp metallic reflections, zero text, 8K render."*
5. **`living_dragon_eye` (8K Photorealistic Reptilian Dragon Eye — Act 4)**:
   > *"Extreme macro 8K photorealistic close-up of an ancient dark obsidian-scaled ice-lightning dragon eye filling 16:9 widescreen frame, razor-sharp vertical pitch-black reptilian slit pupil dead center, intricate glowing molten cyan-emerald fibrous iris lightning veins, wet glossy cornea reflections, dark metallic dragon scales framing top/bottom/sides, hyper-detailed cinematic lighting, zero text."*

---

## 2. Linear-HDR Elemental Theme Swapping Presets (`float32` RGB)
Simply swap the 6 color constants at the top of `scripts/render_ice_lightning_dragon_1080p60.py`:

| Constant | **Ice & Lightning (V5 Default)** | **Crimson Ember-Flame** | **Abyssal Void-Amethyst** | **Solar Gold-Plasma** |
|---|---|---|---|---|
| `C_VOID` | `[0.004, 0.007, 0.015]` | `[0.012, 0.004, 0.004]` | `[0.008, 0.004, 0.016]` | `[0.010, 0.008, 0.004]` |
| `C_ICE` (Primary Bright) | `[0.55, 0.96, 1.00]` | `[1.00, 0.78, 0.36]` | `[0.84, 0.62, 1.00]` | `[1.00, 0.92, 0.52]` |
| `C_CYAN` (Core Plasma) | `[0.04, 0.92, 1.00]` | `[1.00, 0.24, 0.04]` | `[0.62, 0.16, 1.00]` | `[1.00, 0.68, 0.06]` |
| `C_LIME` (Blade Accent) | `[0.52, 1.00, 0.18]` | `[1.00, 0.60, 0.08]` | `[0.16, 0.96, 0.88]` | `[1.00, 0.94, 0.28]` |
| `C_VIOLET` (Outer Aura) | `[0.42, 0.18, 1.00]` | `[0.78, 0.04, 0.18]` | `[0.24, 0.08, 0.85]` | `[0.85, 0.28, 0.05]` |
| `C_WHITE` (Core Hot) | `[1.00, 1.00, 1.00]` | `[1.00, 0.98, 0.92]` | `[0.98, 0.95, 1.00]` | `[1.00, 0.99, 0.94]` |

---

## 3. Exact `129.2 BPM` Audio-Visual Sync Map (`48 kHz Stereo`, `14.667s`)

| Timestamp | Frame (`60fps`) | Audio Transient / Musical Event | Locked Visual Hit |
|---|---|---|---|
| `0.000s` | `f000` | Deep sub-bass drone + dark synth pad fade-in | Dark obsidian studio hero + floating flush sword |
| `0.440s` | `f026` | Metallic hilt draw click + rising riser | Hero snaps to quick-draw stance + eclipse ring ignites |
| `1.120s` | `f067` | Beat 1 — Heavy 808 kick + Reese bass + trap hat groove | Full FBM ice-lightning storm vortex erupts (`Act 2`) |
| `2.780s` | `f167` | FM metallic sword *SHIIING!* + sub-drop impact | 60fps 5-subframe motion-blurred leaping diagonal slash |
| `3.230s` | `f194` | Sudden vacuum mute (sub-tail drop) | Negative-space pitch-black hairline hold (`Act 3`) |
| `3.650s` | `f219` | High-frequency glass-fracture crackle | 26 jagged spacetime cracks splinter along diagonal cut |
| `3.850s` | `f231` | Explosive dimensional cryo-boom + frost shimmer | Portal bursts open with volumetric cryo-mist & 48 ice spikes |
| `4.380s` | `f263` | Ancient deep dragon sub-growl | Scaly eyelid completes smooth open -> 8K dragon gaze |
| `7.240s` | `f434` | Subtle wet reptilian swoosh | Dragon eye natural blink (`7.10–7.38s`) |
| `7.800s` | `f468` | Rising electric tesla crackle + snare roll build | Ice-Dragon + High-Voltage Lightning Corona overcharge |
| `9.180s` | `f551` | Massive glass/crystal shatter + thunder clap + bass drop | Second diagonal cleave explodes all 90 glass & ice shards |
| `9.950s` | `f597` | Doppler spinning blade whooshes + clean beat return | Dark halftone wipe + 60fps spinning electric sword (`Act 5`) |
| `11.580s` | `f695` | Crisp tactile metallic sheath-lock *CLACK-PING!* | Single-guard coaxial lock shockwave + 6 lightning forks |
| `12.750s` | `f765` | Cinematic smooth swell | Hero sweeps into Act 6 obsidian mirror-floor finale |
| `13.350s` | `f801` | Luxury orchestral-sub brand logo boom + shimmer tail | Pure 3D Metallic Brand Logo + volumetric god-rays + ice & lightning |
