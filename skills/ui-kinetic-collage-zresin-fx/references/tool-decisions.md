# Tool Decisions, Windows Gotchas & CPU-Safe Pipeline

## 1. Selected Production Toolchain
- **Video Forensics (`rea-video`)**: `C:\Users\FATHUR\.rea-video\.venv\Scripts\rea-video.exe` (`decompose`, `review`, `apply-review`, `summary`, `tiles`, `compare`). Note `rea-video tiles` outputs up to 48 tiles per batch; split longer `0.10s` inspection windows (e.g., `14.0–18.7s` and `18.0–20.5s`).
- **Compositor / Renderer**: **Remotion `4.0.290`** (`React 18` + `TypeScript 5.6`) for pixel-exact OS chrome, SVG curve animation, vector bounding boxes, 3D transforms, and frame-locked timing. Use `npx remotion bundle src/index.ts --out-dir out/qa/v2_bundle --concurrency=2` once, then pass the bundle dir to `npx remotion still` and `npx remotion render` so webpack isn't rebuilt repeatedly.
- **PBR Texture Baking (`texturecraft-cli.exe 0.6.1`)**: `C:\Users\FATHUR\.storytold\bin\texturecraft\texturecraft-0.6.1-windows-x64-portable\texturecraft-cli.exe` (`new builtin:plane` -> `batch <file.json>` -> `export --format png --size 1024`).
- **Audio Mastering (`soundcraft-cli.exe 0.20.1`)**: `C:\Users\FATHUR\.storytold\bin\soundcraft\soundcraft-0.20.1-windows-x64-portable\soundcraft-cli.exe` (`convert ... --rate 48000 --bit-depth 16/24 --normalize`).
- **Cutout Processing**: Python (`cv2`, `numpy`, `PIL`, `scipy`).
- **Video/Audio Mux & Loudness**: **FFmpeg `9.0.1`** with `-threads 4`.

## 2. Critical Windows & CPU-Safe Rules
1. **CPU-Safe Execution Only**:
   - Remotion `Config.setConcurrency(2)`, H.264 `crf(16)`, `yuv420p`.
   - Always pass `-threads 4` to `ffmpeg`.
   - Never launch desktop GUI windows; if using `filmcraft-cli.exe export`, pass `--gpu-rendering off`; omit `--gpu` on `effectcraft-cli.exe`.
2. **PowerShell 5.1 Batch JSON Quoting Trap**:
   - Inline JSON arguments passed to `texturecraft-cli run` get quotes stripped by Windows PowerShell 5.1. Always serialize a UTF-8 no-BOM JSON file (`New-Object System.Text.UTF8Encoding($false)`) and invoke `texturecraft-cli batch $batchFile`.
   - Avoid Bash-style `&&` and `? :` ternary operators in `.ps1` scripts; check `$LASTEXITCODE` explicitly.
3. **FFmpeg `alimiter` Auto-Makeup Trap**:
   - `alimiter=limit=0.84` alone keeps default `level=enabled`, normalizing peaks back up toward `0.0 dB`. Always pass `alimiter=limit=0.84:level=disabled:attack=2:release=40`.
