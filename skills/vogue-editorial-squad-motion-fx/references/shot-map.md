# 13-Beat Vogue Editorial Shot Map (22.00s / 660 Frames @ 30fps)

Matches [optimumVogueTimeline.ts](file:///c:/Users/FATHUR/Downloads/Video%20Experiment/shortform-9x16-studio/src/config/optimumVogueTimeline.ts) (`1920x1080`, `30fps`, `VOGUE_TOTAL_FRAMES = 660`).

## 1. Frame-Exact Beat Breakdown

| Beat | Frames | Time (s) | Duration | Component & Choreographic Role | Featured Hero Slots |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Beat 01** | `0–33` | `0.00–1.10s` | `33f` (`1.10s`) | `Beat01CrimsonBezelOpener`: Dark crimson bezel, album card & headline reveal (`MUMP2P`, `"BUILT FOR SPEED"`) | Hero 1 (`Optimum` katana) + Hero 2 (`Phantom/Jultoshi` front) |
| **Beat 02** | `33–66` | `1.10–2.20s` | `33f` (`1.10s`) | `Beat02EditorialPaperGrid`: Swiss light paper `#F4F4F5` grid + vertical scrolling feed cards | `Soros`, `Phantom`, `Optimum` right feed column |
| **Beat 03** | `66–99` | `2.20–3.30s` | `33f` (`1.10s`) | `Beat03TornMagazineWipe`: Jagged white torn-paper divider (`OPTIMUM \| VOGUE`) | `Phantom` persp (crimson left) vs `Soros` B&W (noir right) |
| **Beat 04** | `99–132` | `3.30–4.40s` | `33f` (`1.10s`) | `Beat04SplitVinylJewelCase`: B&W hero portrait + spinning vinyl jewel case + waveform (`2.44x FASTER`) | `Soros` B&W portrait left + vinyl record right |
| **Beat 05** | `132–172` | `4.40–5.73s` | `40f` (`1.33s`) | `Beat05DualTrackingPlates`: Stacked dual camera tracking frames + mesh network + metallic telemetry slabs (`3.44M ETH`, `$3.4B TVB`) | `Baster` B&W top-left + `Dikzy` selective-crimson B&W bottom-left |
| **Beat 06** | `172–212` | `5.73–7.07s` | `40f` (`1.33s`) | `Beat06CameraBodyLCD`: Floating 3D mirrorless camera LCD body (`OPT-A7`, `LIVE // SUNDAY`, `RAW · p95 178ms`) + SFX shutter click @ `f172` | `Sunday` centered in LCD viewfinder |
| **Beat 07** | `212–296` | `7.07–9.87s` | `84f` (`2.80s`) | `Beat07OpenMagazineSpread`: 3D tilted open double-spread Vogue magazine (`OPTIMUM` B&W left vs `MUMP2P` Crimson right) + SFX page flip @ `f212` | Left B&W (`Baster`, `Soros`, `Dikzy`); Right Color (`Phantom`, `Sunday`, `Optimum`) |
| **Beat 08** | `296–362` | `9.87–12.07s` | `66f` (`2.20s`) | `Beat08GigaChadCoverDuo`: Glossy crimson magazine cover (`OPTIMUM`, `$3.4B+ TVB`, barcode, `ZERO FORK OVERHEAD`) + SFX sub snap @ `f296` | `Phantom` persp + `Optimum` Pose 1 (`optimum_chad.png`) |
| **Beat 09** | `362–428` | `12.07–14.27s` | `66f` (`2.20s`) | `Beat09RoninAndCatTriptych`: High-contrast 50/50 split dark obsidian (`AGENT // BASTER`) vs pure white Swiss paper (`AGENT // SOROS` `RONIN`) | `Baster` full color left + `Soros` full color right |
| **Beat 10** | `428–494` | `14.27–16.47s` | `66f` (`2.20s`) | `Beat10DikzyFrostyStudioPolaroid`: Tilted Polaroid (`FILM 04A // DIKZY`, full-body B&W+crimson lock + color inset) paired with studio portrait (`STUDIO FRAME // SUNDAY`) | `Dikzy` left Polaroid + `Sunday` right studio frame |
| **Beat 11** | `494–564` | `16.47–18.80s` | `70f` (`2.33s`) | `Beat11FullSquadLineupRunway`: Full 6-hero Giga-Chad Vogue runway lineup under subtle crimson backlight & `OPTIMUM` masthead | All 6 heroes (`Baster`, `Dikzy`, `Phantom`, `Optimum` katana, `Soros`, `Sunday`) |
| **Beat 12** | `564–600` | `18.80–20.00s` | `36f` (`1.20s`) | `Beat08CrimsonPrismFlash`: High-impact crimson/white prism flash slam (`OPTIMUM / RLNC SPEED`) + SFX whoosh @ `f564` | Typography kinetic slam |
| **Beat 13** | `600–660` | `20.00–22.00s` | `60f` (`2.00s`) | `Beat09ObsidianLogoOutro`: Obsidian breathing glow + brand lockup (`getoptimum.xyz • @get_optimum`) syncing music tail fade-out | Brand logo signature |

---

## 2. Beat 11 Runway Layout & Headroom Calibration

Located in `VogueBeats10To13.tsx` (`Beat11FullSquadLineupRunway`):
- `dollyScale`: `interpolate(f, [0, 70], [1.0, 1.035])` — avoids crashing tall hats/heads into the top `OPTIMUM` masthead.
- Hero spacing at `1920x1080`:

```ts
const heroes = [
  { img: 'assets/vogue_squad/baster_chad.png', h: 495, x: 170, z: 2, yOff: 10 },
  { img: 'assets/vogue_squad/dikzy_chad.png', h: 485, x: 430, z: 3, yOff: 12 },
  { img: 'assets/vogue_squad/phantom_chad.png', h: 525, x: 695, z: 5, yOff: 6 },
  { img: 'assets/vogue_squad/optimum_katana_chad.png', h: 555, x: 995, z: 6, yOff: 0 },
  { img: 'assets/vogue_squad/soros_chad.png', h: 525, x: 1335, z: 5, yOff: 6 },
  { img: 'assets/vogue_squad/frosty_chad.png', h: 445, x: 1685, z: 6, yOff: 14 },
];
```

- Notice: for round chibi silhouettes like **Sunday**, keeping both chibi proportions in generation AND compact `h` (`~430–455`) keeps him authentically chibi next to taller heroes like Soros & Optimum.
- Always omit stale promotional badges (like old `6 HEROES · 1 LAYER` pills) unless specifically part of current brand copy.
