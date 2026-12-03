# Beat-Synced Impact vs Calm Stillness Choreography (`19.000s`, `126.32 BPM`, `1140 frames`)

## Core Editorial Rule
- **Rock-Steady 0-Shake Clarity**: `1,045 / 1,140` frames (**91.7%**) have **0.0 shake**, **0.0 RGB chromatic split**, and bypass `cv2.warpAffine` completely so every glass edge, 4K dock icon, 2K telemetry chart, and cursive stroke renders at native 1:1 sharpness.
- **Surgical Impact Hits**: `95 / 1,140` frames (**8.3%**) execute physically damped single-hit punches (`(1 - dt/dur)^2.6`) locked frame-for-frame to major audio drops, glass shatters, and UI clicks.
- **Tape-Stop Tension Silence**: `beat_kick_pulse(t)` and camera shake both drop strictly to `0.0` during all three real vinyl turntable tape-stop brakes (`1.84–2.06s`, `8.26–8.49s`, `16.18–16.42s`) so the following drop slams with maximum perceptual punch.

## Frame-Exact Impact & Audio Transient Matrix

| # | Shot Window | Exact Impact `t_hit` | Audio Transient Source | `dur` | `shake_max` | `rgb_max` | `zoom_max` | Remainder of Shot Behavior |
| :-: | :--- | :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| 1 | Shot #1–#2 (`0.000–2.067s`) | `0.000s` | Opening sub-boom | `0.24s` | `7.5 px` | `6.0 px` | `0.024` | Calm glass stage build |
| 2 | Shot #1–#2 (`0.000–2.067s`) | `0.500s` | Beat-2 kick + `'m'` morph + glass shatter | `0.26s` | `9.0 px` | `8.0 px` | `0.028` | **0-shake** wordmark admire (`0.76–1.95s`) + tape-stop brake (`1.84–2.06s`) |
| 3 | Shot #3 (`2.067–3.433s`) | `2.067s` | Post-tape-stop sub-boom + glass shatter | `0.27s` | `10.5 px` | `8.5 px` | `0.034` | Smooth **0-shake** zoom-thump only at `2.850s` (`zoom 0.015`), clean implode |
| 4 | Shot #4 (`3.433–5.633s`) | `3.433s` | Polarity-flip sub-boom + glass shatter | `0.16s` | `4.0 px` | `3.0 px` | `0.016` | **0-shake** radial wheel & morph (`3.60–5.63s`); center `∞` badge bounces on clicks `3.82, 4.24, 4.66, 5.08s` |
| 5 | Shot #5 (`5.633–8.500s`) | — | Tactile glass clicks (`5.90, 6.55, 7.25, 7.95s`) | — | **`0.0 px`** | **`0.0 px`** | `0.007` (snaps) | **100% 0-shake** telemetry lens; gentle badge bounce + tape-stop (`8.26–8.49s`) |
| 6 | Shot #6 (`8.500–9.500s`) | `8.500s` | Post-tape-stop sub-boom + bright shatter | `0.26s` | `9.5 px` | `8.0 px` | `0.030` | **0-shake** razor-sharp 2K chart prism slabs glide (`8.76–9.50s`) |
| 7 | Shot #7 (`9.500–12.067s`) | `9.500s` | Dock entry sub-boom | `0.15s` | `3.5 px` | `2.5 px` | `0.012` | **0-shake** 4K dock reveal & pointer glide (`9.65–11.21s`) |
| 8 | Shot #7 (`9.500–12.067s`) | **`11.220s`** | **Macro click sub-boom + glass shatter** | `0.30s` | **`12.0 px`** | **`10.0 px`** | **`0.036`** | Instant return to **0-shake** 4K macro shockwave ring hold (`11.52–12.067s`) |
| 9 | Shot #8 (`12.067–16.433s`) | — | Smooth groove + downbeats (`13.30, 15.20s`) | — | **`0.0 px`** | **`0.0 px`** | **`0.000`** | **100% 0-shake** neon cursive handwriting; glow alpha breathes on downbeats; tape-stop (`16.18–16.42s`) |
| 10 | Shot #9 (`16.433–17.200s`) | `16.433s` | Post-tape-stop iris boom | `0.16s` | `4.5 px` | `3.5 px` | `0.016` | **0-shake** ribbon flatten (`16.60–16.87s`) |
| 11 | Shot #9 (`16.433–17.200s`) | `16.880s` | Tactile CTA glass click | `0.13s` | `3.2 px` | `2.0 px` | `0.012` | Clean fade to obsidian black (`17.07–17.20s`) |
| 12 | Shot #10 (`17.200–19.000s`) | **`17.200s`** | **Finale 808 + sub-boom + bright shatter** | `0.30s` | **`11.0 px`** | **`9.5 px`** | **`0.036`** | **100% 0-shake** luxury obsidian lockup hold (`17.50–19.00s`) with smooth orb & specular sheen motion |

## Verified Post-Production Metrics (Reference Implementation)
- **Video**: `1920x1080 @ 60.0 fps`, `1140 frames`, `19.008s`, `20.36 Mbps` (`48,380,905 bytes`).
- **Audio**: `48000 Hz Stereo AAC`, `mean_volume: -9.9 dB`, `max_volume: -0.3 dB` (`0%` clipping; WAV ceiling `-1.50 dBFS`).
- **Zero-Defect Audit**: `black_frames: []`, `frozen_runs: []`, 100% continuous Shot #7 -> #8 cursor & orb transition, 0% Shot #4 pill bloom overlap.
