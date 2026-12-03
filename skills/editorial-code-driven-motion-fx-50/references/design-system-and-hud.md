# Design System, Persistent Checklist HUD & Audio/SFX Engine

Measured directly from the pixels and waveforms of all three reference showcase videos (`vid1`: `576×1024 @ 30fps`, `vid2`: `576×1024 @ 30fps`, `vid3`: `16:9 / 9:16 playback @ 30fps`).

---

## 1. Visual Design DNA & Color Tokens

The entire 50-effect library feels cohesive—never like random YouTube templates—because **every UI widget, caption, paper texture, and HUD shares one unified editorial color palette**:

```css
:root {
  /* Core Brand & Chrome Surfaces */
  --bg-forest-deep:      #162E24; /* Full-screen Title Card, Contact Sheet Darkroom board */
  --hud-forest-glass:    #1A3628; /* Right-side Checklist HUD (at 90% opacity), Knockout pills, NLE timeline */
  --hud-forest-border:   rgba(251, 253, 251, 0.14);
  --surface-paper-warm:  #F2EADD; /* Screenplay page, Newspaper front page, Letter dive, Sketch words */
  --surface-ui-cream:    #F1EBE1; /* Jiggle delete dock, Prompt bar, Eyedropper strip, Mechanical keycaps */
  --surface-pure-white:  #FBFDFB; /* Active HUD pill, Bottom caption pills, Hairline blade slice */
  --ink-void-black:      #0E1411; /* Primary ink on cream paper, Impact frame deep blacks */

  /* Signature Functional Accents */
  --accent-brass-gold:   #BDAB6A; /* Italic editorial serifs, Screenplay highlighter, Lens ring active focal, CTA gold badge */
  --accent-grease-pink:  #BA637C; /* Hand-drawn Live markup strokes, Icon strike X, Grease pencil marks, Heart icons */
  --text-muted-sage:     #7C9888; /* Inactive checklist items, subtle timecodes, metadata labels */
  --text-completed-sage: #B7CCC0; /* Completed checklist rows */
  --guide-figma-magenta: #D946EF; /* Live cursor alignment snap hairline */
}
```

### Editorial Typography Pairing (4-Role System)

Never use generic default Arial/Impact. Pair **high-contrast editorial serif** with **clean geometric UI sans** and **archival monospace**:

1. **Display Editorial Serif (Regular & Italic)**: *Instrument Serif*, *Playfair Display*, or *PP Editorial New*.
   - Used in `Magazine cover`, `Knockout captions`, `Serif stamp`, `Gravity drop`, `Title card`, `Lens ring`, `Layer explode`, `Sketch words`, `Letter dive`, `Press front`, and opening hook (`20 effects. 20 seconds.`).
   - Signature trick: Combine **Roman upright white** (`20 effects.` / `lens`) with **Italic Brass Gold `#BDAB6A`** (`20 seconds.` / `ring.`) in the exact same lockup!
2. **Ultra-Bold Condensed / Geometric Sans**: *Inter Bold/Black*, *SF Pro Display Heavy*, or *Neue Haas Grotesk*.
   - Used in `Kinetic hook`, `Giant captions`, `Impact frame`, `Comment drop`, bottom white caption pills (`Every effect in this video was made by Claude`), and UI buttons.
3. **Archival / Technical Monospace**: *Courier Prime* (screenplay), *JetBrains Mono / SF Mono* (timecodes `00:00:14:12`, `Code body` shader, `IN THIS VIDEO 01 / 20`, `299 × 457` Live cursor dimensions, `35mm` film strip metadata).
4. **Organic Handwritten Script**: *Caveat*, *Reenie Beanie*, or hand-authored SVG path strokes (`Live markup` cursive `markup`, `Grease pencil sheet` `dead air` / `cut`).

---

## 2. The Signature Persistent Right-Side Checklist HUD

This floating HUD is the **#1 retention mechanic** across all three videos: it gives viewers an instant roadmap, triggers completion dopamine on every switch, and eliminates cognitive friction.

### Exact Geometry (Relative to 9:16 Canvas `1080×1920`, scale proportionally for 16:9)
- **Position**: Anchored top-right (`right: 3.5%`, `top: 12.5%`), width `~29%` of frame (`310px` on `1080w`).
- **Container**: `background: rgba(26, 54, 40, 0.90)`, `backdrop-filter: blur(8px)`, `border: 1px solid rgba(251,253,251,0.14)`, `border-radius: 16px`, `padding: 14px 12px`, soft drop shadow `0 12px 32px rgba(0,0,0,0.45)`.
- **Header Row**:
  - Left: `IN THIS VIDEO` (`9px–10px` tracked uppercase monospace, `#7C9888`)
  - Right: Dynamic counter `01 / 20` (`monospace tabular-nums`, `#FBFDFB` for current, `#7C9888` for total)
  - Thin `1px` divider line (`rgba(255,255,255,0.10)`).
- **Item Rows (`01` .. `20`)**:
  - Each row: `[01]` (tiny muted monospace index) + `Effect name` (Sentence case clean sans, `12px–13px`).
  - **Active State**: Full-width rounded highlight pill (`background: #FBFDFB`, `color: #162E24`, `font-weight: 700`, `border-radius: 6px`) that **slides/snaps vertically** onto the active row in `3–4 frames` (`cubic-bezier(0.22, 1, 0.36, 1)`) synced to the exact effect start frame!
  - **Special Unnumbered Bonus Item** (e.g., Video 3 `* Comment drop`): Indented subtle dot `•` without advancing the numeric index.
- **Footer CTA Row**:
  - Thin top divider + `40+ total effects` (or `+ 40 more effects`) centered in bold sans.
  - During the final 1.0s of the video, this footer pill **lights up into solid Brass Gold `#BDAB6A`** with dark forest ink `#162E24` as a subtle visual payoff!
- **Layer Visibility Rule**: On full-screen optical illusions (`Letter dive`, `Banknote`, `Impact frame`, `Press front`, `Paper tear`), the Checklist HUD briefly hides/clears cleanly so the full-frame takeover is 100% immersive, then snaps back on the next effect!

---

## 3. Opening Hook & Mid-Roll/End CTA Framing

### Opening Hook (`00.00s–01.75s`)
- **Top Center Title**: Two-tone editorial serif (`20 effects.` white upright + `20 seconds.` gold italic `#BDAB6A`).
- **Bottom Center Statement Pill**: Two stacked pure-white rounded pills (`border-radius: 10px`, tight padding `6px 14px`, bold `#0E1411` sans):
  - Line 1: `Every effect in this video`
  - Line 2: `was made by Claude`
- Exits cleanly at `~1.8s–2.0s` (`4f` scale-down + fade) so the lower third opens up for effects like `Jiggle delete` and `NLE timeline`.

### Mid-Roll & Closing Retention Loop (`Comment drop` / `Comment CTA`)
- Placed strategically right at the **~50% midpoint** (after 8–10 rapid effects) or **final 2 seconds**, breaking the 1-second rapid rhythm for `2.5s–3.5s` so the viewer's brain catches its breath while absorbing the call-to-action, then immediately fires back into high-velocity effects (`Layer explode` / `Picture dive`).

---

## 4. Pacing Architecture & Audio/SFX Peak-Alignment Engine

### Micro-Pacing Rhythm
- **Standard Effect Window**: `0.75s – 1.15s` (`22 – 35 frames` @ `30fps`).
- **Internal 3-Beat Micro-Arc per Effect**:
  1. **Anticipation / Entry (`4–6 frames`)**: Fast snappy spring overshoot (`cubic-bezier(0.16, 1, 0.3, 1)` or spring `stiffness: 280, damping: 22`).
  2. **Peak Readability Hold (`14–22 frames`)**: Subject + graphic stay clearly legible with subtle micro-motion (drift, waveform tick, rotation, or highlighter sweep).
  3. **Hard Cut or Physics Exit (`3–5 frames`)**: Either hard cut straight into the next effect on a vocal syllable, or kinetic exit (`gravity fall`, `collapse`, `tear`, `whip-scroll`).

### Peak-Aligned Procedural SFX Engine (Extracted from Video 3's Own Code!)
In Video 3 (`Code body` @ `05.95s`), the actual audio-sync dictionary reveals the exact secret behind why these edits feel so crisp: **SFX are NOT placed at `t = event_time` (file start); they are offset by each SFX file's peak transient timestamp (`PEAK[name]`) so the sonic transient hits on the EXACT visual impact frame!**

```python
# Peak-Aligned SFX Placement Formula (derived from Video 3 source analysis)
SFX_PEAK_OFFSET_SEC = {
    "shutter-click":     0.15,   # Camera shutter / Contact sheet / Knockout flip
    "gear-turn":         0.01,   # Lens ring / Day dial mechanical ticks
    "hf-impact-bass-1":  0.04,   # Magazine cover / Impact frame / Kinetic hook slam
    "whoosh-cinematic":  0.35,   # Grid collapse / Picture dive / Letter dive / Reel feed
    "sharp-slice":       0.166,  # Blade slice / Paper tear / Icon strike
    "nf-typing":         0.05,   # Prompt bar / Predict keys / Comment CTA keystrokes
    "neon-ding":         0.02,   # Comment post / File drop confirm / Eyedropper sample pop
    "pop-soft":          0.015,  # Jiggle delete poof / Keycaps collision / Head stack tap
    "wind-dissolve":     0.25,   # Blow away particle sweep
}

def place_sfx_at_visual_hit(hit_time_sec: float, sfx_name: str) -> float:
    """Returns exact audio start timestamp so the SFX transient aligns frame-accurately."""
    return max(0.0, hit_time_sec - SFX_PEAK_OFFSET_SEC.get(sfx_name, 0.0))
```

### Music & Voice Mix Spec
- **BGM Genre**: Upbeat funky electronic / Nu-Disco / crisp bass-and-clap groove (`~108–116 BPM`), zero competing vocals.
- **Voiceover Treatment**: Close-mic broadcast clarity (`HPF 85Hz`, gentle `3kHz–5kHz` presence boost, fast `3:1` compression), sitting cleanly at `-12 dBFS` RMS.
- **Sidechain / Ducking**: BGM sits `-14 dB` to `-18 dB` beneath voiceover during speech, pumping up slightly during `0.25s` silent breaths or visual breaks (`Paper tear`, `Blow away`).
- **SFX Bus**: Placed `-6 dB` to `-10 dB` relative to voiceover (crisp and tactile, never overpowering spoken effect names).
- **Special Audio FX**: During `Voice note` (`#45`), route VO temporarily through a telephone/iPhone Voice Memo bandpass (`HPF 320Hz` + `LPF 3400Hz` + subtle saturation) for `0.85s`!
- **Master Loudness Target**: `-14.0 LUFS` integrated, `-1.0 dBTP` true peak ceiling.
