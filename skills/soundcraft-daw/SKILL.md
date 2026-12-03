---
name: soundcraft-daw
description: Headless digital audio workstation automation using the installed Windows `soundcraft-cli.exe` (`C:\Users\FATHUR\.storytold\bin\soundcraft\soundcraft-0.20.1-windows-x64-portable\soundcraft-cli.exe`). Use for multi-track mixing, resampling, LUFS loudness normalization, MIDI synthesis, EQ/compression, and audio stem rendering without opening GUI windows.
---

# SoundCraft CLI Skill

## Installed Binary (Windows x64)
- CLI: `C:\Users\FATHUR\.storytold\bin\soundcraft\soundcraft-0.20.1-windows-x64-portable\soundcraft-cli.exe`
- Mode: Always use `soundcraft-cli.exe` headless in CPU-safe mode (never launch `soundcraft.exe` GUI desktop window).

## Key Commands
- Inspect session or audio file: `soundcraft-cli.exe info <file.wav|session.scraft>`
- Convert/resample/normalize audio: `soundcraft-cli.exe convert <in> <out> ...`
- Discover engine commands: `soundcraft-cli.exe commands` / `describe <id>`
- Run command script: `soundcraft-cli.exe script <commands.txt>` or `run ...`
- Built-in MCP server: `soundcraft-cli.exe mcp`
