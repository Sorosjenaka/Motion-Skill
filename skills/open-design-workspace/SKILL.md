---
name: open-design-workspace
description: >-
  Local-first OpenDesign (`nexu-io/open-design`) AI design studio, `od` CLI, MCP server,
  151 curated design systems (`DESIGN.md`), 140+ functional design/motion/GSAP/HyperFrames/Three.js
  skills, and live HTML/PDF/PPTX/MP4 editing & preview pipeline on Windows. Use whenever the user
  asks to design, edit, polish, storyboard, or render graphics, posters, thumbnails, decks, web UI,
  3D mockups, or HyperFrames/GSAP motion videos using OpenDesign tools.
---

# OpenDesign Workspace & Design/Editing Tooling (Windows Local Install)

OpenDesign is installed locally at `C:\Users\FATHUR\.agent_repos\open-design` and integrated via:
1. **CLI (`od`)**: `node C:\Users\FATHUR\.agent_repos\open-design\apps\daemon\bin\od.mjs` (and global `od.cmd` shim on `PATH`).
2. **MCP Server (`open-design`)**: Registered in Antigravity (`~/.gemini/config/mcp_config.json` & `~/.gemini/antigravity/mcp_config.json`) and Claude Code (if available).
3. **Interactive Web Design Studio (on-demand)**: Run `npx --yes pnpm@10.33.2 tools-dev run web` inside `C:\Users\FATHUR\.agent_repos\open-design` when the user wants live browser preview & canvas editing.

## Asset & Skill Catalog Locations (Load On-Demand)

Instead of flooding global context with 150+ folders, read specific OpenDesign catalog files on demand from `C:\Users\FATHUR\.agent_repos\open-design\`:

- **Motion & Video Craft Skills** (`skills/`):
  - `motion-design` (beat maps, pacing, continuity, typography)
  - `motion-lab` (interactive motion prototyping)
  - `video-hyperframes` (HyperFrames / Remotion continuous frame animation)
  - `gsap-core`, `gsap-timeline`, `gsap-plugins`, `gsap-scrolltrigger`, `gsap-utils`, `gsap-performance`
  - `threejs`, `shader-dev`, `remotion`
  - `review-animations` (Emil Kowalski animation craft audit)
  - `frame-glitch-title`, `frame-light-leak-cinema`, `frame-liquid-bg-hero`, `frame-logo-outro`, `frame-data-chart-nyt`, `frame-flowchart-sticky`, `frame-macos-notification`, `vfx-text-cursor`
- **Visual Design, Poster, Thumbnail & UI Skills** (`skills/`):
  - `impeccable-design-polish`, `ui-ux-pro-max`, `frontend-design`, `creative-director`, `color-expert`
  - `poster-hero`, `mockup-device-3d`, `ad-creative`, `brand-guidelines`, `brandkit`, `canvas-design`
  - `deck-swiss-international`, `deck-guizang-editorial`, `deck-open-slide-canvas`, `slides`, `pptx-generator`
  - `social-x-post-card`, `social-spotify-card`, `social-reddit-card`, `card-twitter`, `screenshots-marketing`
- **151 Brand Design Systems** (`design-systems/`):
  - Each folder contains `DESIGN.md` (and optional `tokens.css` / `manifest.json`), e.g. Linear, Stripe, Apple, Vercel, Notion, Figma, etc.
- **Rendering Templates** (`design-templates/`):
  - `design-templates/hyperframes/` (agent-native HTML + CSS + GSAP to MP4 HyperFrames workflows)
  - `design-templates/html-ppt-*/` (15 presentation deck templates + 36 themes)
- **93 Ready-to-Replicate Visual & Video Prompts** (`prompt-templates/`):
  - `prompt-templates/video/` (11 HyperFrames templates + 39 Seedance prompts)

## Paired Animation Engines (`claude-animation-skills`)

Installed directly into both `~/.gemini/config/skills/` and `~/.claude/skills/` from `C:\Users\FATHUR\.agent_repos\claude-animation-skills`:
- `/zach-d-films` & `/zach-3d-films` (3D Three.js character/props/shots explainer engine)
- `/stick-figure` (2D articulated stick-figure story engine with ElevenLabs TTS support)
- `/kurzgesagt`, `/low-poly`, `/minecraft`, `/dan-koe`, `/minimalistic-graphics`, `/graph`, `/map-route`, `/breakdown`
- Shared kit runtime at `C:\Users\FATHUR\.agent_repos\claude-animation-skills\kit\` (`anim.py`, `three`, `playwright`, `gsap.min.js`, `hyperframes@0.8.34`).

## Standard Workflow

1. **Choose the right lane**:
   - **Quick graphic / data / explainer animation (9:16 or 16:9 MP4)** -> Use the matching `claude-animation-skills` skill (`/graph`, `/map-route`, `/breakdown`, `/kurzgesagt`, `/low-poly`, `/minecraft`, `/dan-koe`, `/minimalistic-graphics`, `/stick-figure`, `/zach-d-films`) + HyperFrames / Playwright renderer.
   - **High-craft design, thumbnails, posters, UI mockups, decks, or custom HyperFrames motion design** -> Load the matching OpenDesign skill from `C:\Users\FATHUR\.agent_repos\open-design\skills\<skill>\SKILL.md` + optional `DESIGN.md` from `design-systems/`, and use the `open-design` MCP server or `od` CLI.
2. **Quality & Safety Rules (Windows)**:
   - Run headless/CLI-first; do not pop open desktop GUI windows unless the user explicitly asks to preview in a browser.
   - Apply `review-animations` / frame-by-frame contact-sheet QA (`kit/anim.py sheet` or `rea-video tiles`) before delivering any rendered MP4.
