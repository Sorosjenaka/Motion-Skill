# Style & VFX Building Blocks V2 (`editorial-wireframe-spline-explainer-fx`)

CPU-safe Remotion / React / SVG V2 Production-Hardened recipes (`1920×1080 @ 30fps`, `517` frames = `17.233333s`) for offline Windows production (`--concurrency=2`, zero Chromium `backdrop-filter` slowdowns, `11/11` unique poses).

---

## 0. Neutral-Tone Cutout Protection (`birefnet-general-lite`)

When generating character cutouts on medium slate/grey studio backdrops (`#8E9AA8` / `#B8C0CC`), guard border-connected studio flood-fill so cool-grey boots/clothing are never nibbled, and preserve mid-air tossed props cleanly:
- **Foreground Guard**: `outer_mask = np.isin(cc_labels, list(border_labels)) & (alpha < 128)` -> `alpha[outer_mask] = 0` (protects high-confidence `birefnet-general-lite` boot/robe foreground `alpha >= 128`).
- **Mid-Air Prop Threshold**: Pass `min_rel_area=0.012` instead of `0.06` in `keep_clean_components()` for poses with floating props (e.g. `soros_peace_gourd` tossed wooden gourd).
- **Zero-Halo RGB Decontamination**: Replace semi-transparent rim pixels (`0 < alpha < 232`, distance `<= 6.5px`) with nearest `alpha >= 232` interior RGB before cropping + `16px` padding + `1024px` max-dim LANCZOS scaling (`prep_sunday_soros_v2_poses.py`).

---

## 1. Dual-Polarity Paper vs Charcoal Textured Stage

Never use dead flat `#FFFFFF` or `#000000` inside Scenes 1–9:
- **Light Paper Surface**: Base radial gradient `#E8E7E8 -> #D1D1D1` (or subtle cool mint `#DEF0EF -> #C8D6D6` for Wireframe Shots 1–2) layered with a lightweight repeating inline SVG fractal-noise / fine dust grain (`opacity: 0.08`) + radial vignette perimeter (`rgba(20,16,16,0.32)`).
- **Matte Charcoal Blackboard**: Base radial gradient `#2D2627 -> #1B1718` with faint chalk-ring spirograph watermark (`stroke="rgba(255,255,255,0.05)"`, `strokeWidth={1.2}`) and warm dark edge vignette.
- Reserve `#000000` strictly for the Beat 1 opening fade and Shot 10 `1.88s` ending void!

---

## 2. Wireframe Dashed Bounding Box + Glowing Laser Ribbon (Shots #1–#2 & #7A)

- **Wireframe Box**:
  - `border: '2px dashed rgba(30, 35, 42, 0.72)'` (on light paper) or `'1.8px dashed rgba(255, 255, 255, 0.85)'` (on dark charcoal), `borderRadius: 10`.
  - Render 8 crisp `8×8px` square white/grey handle anchors at corners & edge midpoints (`transform-handle` look).
  - Add corner micro-annotations in `12–14px` monospace/sans (`opacity: 0.65`, `letterSpacing: '0.08em'`): `Thinking...`, `Generating...`, `Analyzing...`, `Rendering...`, rotating binary badges (`010`, `001`, `100`).
- **Coral/Green Glowing Laser Ribbon**:
  - Animated SVG `<path>` using `strokeDasharray={len}` + `strokeDashoffset={len * (1 - drawP)}` followed cleanly by tail retraction (`offset` advancing behind head), rendered twice: thick soft glow underlay (`strokeWidth: 10, opacity: 0.35, filter: drop-shadow(...)`) + sharp `3px` core stroke (`#E85D43` Coral or `#22C55E` Neon Green).

---

## 3. Macro 2D Speed-Graph Pan & Spotlight Iris Mask (Shots #1–#2)

- Lay out the entire phrase (`Can` | `AI` | `replace?`) inside an oversized virtual artboard (`width: 3200px`), then move the parent camera container from left-to-right at `zoom: 2.35 -> 2.1 -> 1.0` with slight per-box rotation tilts (`-5deg -> +4deg -> 0deg`) and exponential ease (`easeInOutQuint`).
- At `2.72–4.36s`, apply a circular dark soft vignette mask using radial gradient (`radial-gradient(circle at 50% 50%, transparent ${r}px, #1B1718 ${r + 120}px)`) shrinking radius `r` cleanly onto the `[AI]` wireframe box at `4.36s` to trigger the Dark Charcoal polarity flip!

---

## 4. Symbolic Vector Micro-Animations (Shots #3–#6)

1. **Star-Pupil Vector Eye (`Shot #3`)**: Almond SVG clip path (`M 10,45 Q 90,-10 170,45 Q 90,100 10,45 Z`), outer white sclera + olive-gold `#9E9866` circle + rotating white 5-point star iris; animate eyelid blink via `scaleY(1 -> 0.08 -> 1)` over `5` frames alongside 7 spring-bouncing white `i`-pillar silhouettes.
2. **Reactive 5-Line Musical Staff (`Shot #4`)**: Animate `strokeDashoffset` on 5 parallel SVG lines across width while oscillating small waveform segments and bouncing eighth notes vertically (`Math.abs(Math.sin(f * 0.45 + idx)) * 22`).
3. **Spline-Launched Icon Pop & Wind-Dash Hero (`Shot #5`)**: Trace one smooth SVG cubic Bezier arc left-to-right and trigger Heart -> Sword -> Trophy via `spring({ damping: 10, stiffness: 260 })`; pair with hero fast slide-in (`translateX(+180 -> 0px)` + forward sprint banking `rotate(-8 -> -1.8deg)` + vertical stride bob).
4. **Conducting Beat-Bounce & Squash (`Shot #4`)**: Combine spring pop-in squash-and-stretch (`scaleX = 1 + impactWave*0.08`, `scaleY = 1 - impactWave*0.06`) with rhythmic vertical beat bounce (`-Math.abs(Math.sin(f*0.42))*12`) and conducting sway (`transformOrigin: '50% 88%'`).
5. **Puppet Hand + Magenta Brain Columns (`Shot #6`)**: Anchor left headline cleanly clear (`left: 105, maxWidth: 480, fontSize: 52`) opposite silhouetted robotic puppet hands/cables (`x=600..920`) and 6 gradient charcoal equalizer columns (`linear-gradient(180deg, #3A3435, #181516)`) underneath a parabolic bouncing `#D91E85` brain SVG with radial comic impact ticks.

---

## 5. Cascading Transform-Handle Collage & Polygon Diorama Triptych (Shot #7)

- **Sub-beat A (`296–340f` @ `30fps`)**: Shift 4 cascading `300×300px` hero cards cleanly left (`lx = 150 + idx*96`, `ty = 135 + idx*52`), each wrapped in `DashedWireframeBox(darkTheme, handles)`. Keep right-hand kinetic editorial keyword + metric pill cleanly clear at `left: 785, top: 285` (`FlyingKineticText` in `flyUpElastic` mode). Add per-card offset inner character pop-in tilt, rock, and bounce (`transformOrigin: '50% 88%'`, `paddingTop: 6`) inside `overflow: 'hidden'`.
- **Sub-beat B (`340–378f` @ `30fps`) — ZERO Skew Clipping**:
  - **NEVER** use `skewX(-12deg)` + `overflow: hidden` + inner `skewX(+12deg)` (shifts top-left corner `~64px` outside bounds and slices badge text).
  - Instead, use upright `width: 430, height: 600` panels with `marginLeft: -60` overlap and `clipPath: 'polygon(14% 0%, 100% 0%, 86% 100%, 0% 100%)'`, plus upright inner flex container (`padding: '26px 46px 26px 56px'`).
  - Cap wide-brim/winged characters inside slanted panels (`height: p.kind === 'indigo' ? 362 : p.kind === 'ochre' ? 390 : 405`, `maxWidth: p.kind === 'indigo' ? '86%' : '90%'`) and drive independent per-panel mid-air hover/banking/counter-glide parallax (`panelMotion(idx)`):
    - Panel 1 (`#7AC7E8` sky): clouds + DJ hero beat bounce.
    - Panel 2 (`#C87D20` amber ochre): low-poly foliage + leaping brown-coat hero parallax.
    - Panel 3 (`#161458` midnight indigo): silhouette beams + floating acrobatic ronin parallax.

---

## 6. `closest-side` Radial Eclipse Thermal Ember & Exact Audio / Hard Gate (Shots #8–#10)

- **Feathered Radial Eclipse (`378–458f` @ `30fps`)**: Position Beat 8 caption clear of camera pan zoom (`left: 235`), and use **`closest-side`** gradients inside circular containers (`radial-gradient(closest-side, #2B2222 0%, rgba(150,125,119,0.58) 54%, rgba(150,125,119,0) 100%)` and `radial-gradient(closest-side, rgba(25,20,20,0.92) 0%, rgba(150,125,119,0.45) 60%, rgba(150,125,119,0) 100%)`) so the penumbra feathers seamlessly to 0 opacity before the bounding box edge (no sharp dark rim). Slice cleanly via tapered white Bezier arc to `#000000` hold (`458–517f`).
- **Audio & Windows CPU-Safe Render Gate**:
  - Resample score & subtle SFX to **`48000 Hz`** stereo (lift mastered bed cleanly to `~-18 dB` mean / `-1.3 dB` max peak without clipping).
  - Always audit `11/11` pose uniqueness (`audit_wireframe_v1.py`, `0%` reuse) + `tsc --noEmit`, inspect Checkpoint 1 multi-bg sheet & Checkpoint 2 stills, bundle via `remotion bundle src/index.ts` (move `build/` -> `out/bundle_wf_opt_v2`), render CPU-safe (`--muted --concurrency=2 --crf=17`), mux at `-threads 4` WITHOUT `-shortest` using **`-af "apad=whole_dur=17.233333" -t 17.233333`**, verify `ffprobe -count_frames` (`nb_read_frames=517`), identical `SHA256`, `qc_frame_crosscheck.py --interval 0.25` (`frozen_runs: []`), inspect EVERY `qc_sheet_*.jpg`, and watch the final `.mp4` directly via `read_file`.
