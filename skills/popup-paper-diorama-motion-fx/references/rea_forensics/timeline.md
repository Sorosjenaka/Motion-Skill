---
videomd: 1
part: timeline
shots: 3
tokens: 402
---

# Timeline

One shot per line: `#<n> start-end (s) | key value | …`. A key ending in `~` is the tools' inference; keys without it are visible on screen or measured directly.
`story` job in the story and the point · `seen` what is on screen · `act` acting (emotion, strength, face) · `camera` camera move · `overlay` overlays · `made~` how it was made (inferred) · `material~` where the material came from (inferred) · `remake` remake route · `flag` needs a second look
Full detail for a shot is in `video/shots/<n>.md` (e.g. `video/shots/07.md`).

```videomd-timeline
#01 0.0-25.3 | story grab attention, Opens with a celebratory papercr… | seen 3D CGI tabletop pop-up paper diorama panning smoothly left-t… | camera smooth move | overlay subtitle, text, title | made~ 3D render 71% · runner-up stop motion 9% | material~ rendered by the creator | remake AI generation / 3D render · G1
#02 25.3-31.6 | story turn, Contrasts daytime biomes with a high-contr… | seen 3D CGI tabletop paper diorama (Biome 5, night theme): camera… | camera smooth move | transition slide 1.1s | overlay title | made~ 3D render 71% · runner-up stop motion 9% | material~ rendered by the creator | remake AI generation / 3D render · G2
#03 31.6-43.0 | story call to action, Brings the full cast together at… | seen Two-part climax and credit finale in the 3D tabletop pop-up … | camera smooth move | transition slide 1.1s | overlay text | made~ 3D render 68% · runner-up stop motion 10% | material~ rendered by the creator; references for … | remake AI generation / 3D render · G3
```
