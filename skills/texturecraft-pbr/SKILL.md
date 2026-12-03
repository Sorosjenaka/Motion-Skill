---
name: texturecraft-pbr
description: Headless 3D PBR texture authoring and mesh-map baking using the installed Windows `texturecraft-cli.exe` (`C:\Users\FATHUR\.storytold\bin\texturecraft\texturecraft-0.6.1-windows-x64-portable\texturecraft-cli.exe`). Use for procedural material layering, normal/AO/curvature baking, and exporting clean PBR texture maps (albedo, roughness, bump, normal) without GUI windows.
---

# TextureCraft CLI Skill

## Installed Binary (Windows x64)
- CLI: `C:\Users\FATHUR\.storytold\bin\texturecraft\texturecraft-0.6.1-windows-x64-portable\texturecraft-cli.exe`
- Mode: Always run `texturecraft-cli.exe` headless from CLI (never launch `texturecraft.exe` GUI desktop window).

## Key Commands
- Inspect project or mesh: `texturecraft-cli.exe info <project.tcraft|mesh.glb>`
- List engine commands: `texturecraft-cli.exe commands [--filter <text>]`
- Run single edit: `texturecraft-cli.exe run <input> <command-id> [params-json] -o <out.tcraft>`
- Batch pipeline: `texturecraft-cli.exe batch <script.json>`
- Bake mesh maps: `texturecraft-cli.exe bake <input> -o <out.tcraft> --resolution 1024`
- Export PBR maps: `texturecraft-cli.exe export <input> <out_dir> --format png --size 1024`
