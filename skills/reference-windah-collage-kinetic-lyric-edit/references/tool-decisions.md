# Tool Decisions & CPU-Safe Rendering Pipeline — `reference-windah-collage-kinetic-lyric-edit`

> **Video Target Rekonstruksi:** `windah-lyric-edit-v5-PREVIEW-pakai-lagu.mp4` (kanvas internal **1:1 Square**, `30.00 fps`, direkam di dalam `VID_20261118_152125.mp4`).
> **Profil Hardware Target:** Laptop Windows x64 — **AMD Ryzen 5 7520U with Radeon Graphics** (4 Cores / 8 Logical Processors, iGPU hemat daya).
> **Kebijakan Render Wajib:** **100% CPU-Safe Mode (Tanpa Membebani GPU Laptop)**.

---

## 1. Mengapa Video Ini Ideal Direkonstruksi dengan EffectCraft + FilmCraft (atau Alternatif Programmatic/AE)

Video internal `windah-lyric-edit-v5-PREVIEW-pakai-lagu.mp4` bukan rekaman kamera biasa, melainkan **1:1 square kinetic lyric edit** yang dibuat secara *programmatic / AI-assisted motion graphics*. Seluruh 8 scene intinya tersusun dari elemen matematis dan layer terstruktur:
- Transformasi kartu 2.5D dengan *perspective tilt* & *overshoot spring/bezier* (Instagram UI card, album cover `"BOCIL KEMATIAN"`, kolase 3 mockup smartphone, plat label miring 2.5D).
- Distorsi prosedural & shader (*Wave Warp / Turbulent Displace*, *RGB Chromatic Aberration*, *Rectangular Mosaic Grid Shatter*).
- Generator vektor radial (*12-Ray Monochrome Starburst Wipe* dan *36-Point Orange Vector Sunburst*).
- *Blurred Mesh Gradient* dinamis dengan cincin konsentris biru/oranye serta *text animators* per-kata (opasitas `35% -> 100%` + *soft glow*).
- Pemotongan (*hard cut*, *whip-streak*, *2-frame flash*) yang terkunci ketat (`±1 frame`) ke *beat* dan *vocal onset* lagu (`~124–128 BPM`).

Karena sifatnya yang deterministik dan berbasis layer komposisi terpisah, arsitektur terbaik memisahkan **pembuatan komposisi motion graphics (8 scene)** dari **perakitan timeline & audio beat-sync**:

### Arsitektur Utama Pilihan: **EffectCraft + FilmCraft (Terintegrasi via MCP)**
1. **EffectCraft (`effectcraft-cli` / MCP `effectcraft`)** — *Pure-Rust Motion Graphics & Compositing Engine*:
   - Menangani pembuatan **8 komposisi kinetik terpisah** (Scene 1 hingga Scene 8) dalam proyek `.ecproj` / `.ectemplate`.
   - Mendukung manipulasi *keyframe* presisi per-frame oleh Sub-Agent Hydrogen via MCP (`--bridge 127.0.0.1:9876` atau headless CLI), *bezier easing* (`cubic-bezier(0.34, 1.56, 0.64, 1.0)`), tumpukan efek (*effect stack*) terurut (*Wave Warp -> RGB Split*, *Gaussian Blur 110–140px* untuk *mesh gradient*), animasi teks per-kata, dan transformasi kartu 2.5D.
2. **FilmCraft (`filmcraft-cli` / MCP `filmcraft`)** — *Pure-Rust Non-Linear Editor (NLE)*:
   - Menggabungkan 8 komposisi hasil EffectCraft (`.ectemplate` atau render per-scene) ke dalam *master timeline* `master.fcproj`.
   - Mengelola *beat markers* (`audio-beat-map.csv`), *hard cut* presisi 1 frame, sinkronisasi audio stereo `44.1 kHz`, *sidechain ducking* (jika memakai *wrapper reaction*), serta *final mastering* dan ekspor `.mp4`.

---

## 2. Tool Decision Report (Evaluasi Kebutuhan & Alternatif)

| Kebutuhan Produksi | Tool Pilihan Utama | Alasan Pemilihan | Alternatif Valid | Apa yang Tidak Diperlukan |
| :--- | :--- | :--- | :--- | :--- |
| **8 Komposisi Motion Graphics & VFX** (2.5D cards, wave warp, chromatic aberration, sunburst, mesh gradient, text animators) | **EffectCraft (`effectcraft-cli` / MCP)** | Ringan (native Rust), dapat diotomasi penuh oleh Sub-Agent Hydrogen lewat MCP, dan mendukung **CPU-only renderer** tanpa GPU laptop. | **Remotion** (React/TypeScript programmatic video), **HTML5 Canvas / WebCodecs**, atau **Adobe After Effects** (ekosistem Adobe). | **Blender / Cinema 4D / Three.js raytracing** (terlalu berat untuk GPU iGPU; efek 2.5D & teks `"DOUGH"` cukup memakai transformasi 2.5D + *extrude bevel*). |
| **Assembly Timeline & Audio Beat-Sync** | **FilmCraft (`filmcraft-cli` / MCP)** | Manajemen *multi-track* NLE, penempatan *timeline markers* pada ketukan `~124–128 BPM`, pemotongan presisi frame, dan ekspor CPU-safe (`--gpu-rendering off`). | **Adobe Premiere Pro** atau **FFmpeg concat/filter_complex** untuk assembly otomatis. | **DaVinci Resolve Studio GPU pipeline** (berisiko membebani VRAM terintegrasi AMD Radeon 7520U). |
| **Cutout Subjek PNG Transparan** (6 aset potret Windah) | **Python `rembg` / Photoshop** | Menghasilkan *alpha matte* bersih untuk potongan potret di Scene 2C, 5A/B, 7A/B, dan 8A/B tanpa rotoscoping manual yang lambat. | **EffectCraft Masking / AE Roto Brush** (hanya jika foto sumber memiliki latar kompleks/bergerak). | **3D LiDAR / Depth AI video** (sumber aset utama berupa foto diam / *still cutouts*). |
| **Forensik Frame, Beat Onset & QC** | **FFprobe / FFmpeg + Python (`librosa` / `OpenCV`)** | Ekstraksi frame presisi, deteksi *onset* musik, perhitungan SSIM/PSNR/Frame-Diff, dan *re-encoding* hemat thread (`-threads 4`). | **Audacity / Reaper** untuk inspeksi waveform manual. | **Plugin analyzer berat berbasis DAW GPU**. |

- **Dependencies Terverifikasi:**
  - `effectcraft-cli.exe` (`v0.24.1` windows-x64-portable) — Terhubung via MCP (`effectcraft`).
  - `filmcraft-cli.exe` (`v0.20.1` windows-x64-portable) — Terhubung via MCP (`filmcraft`).
  - `ffmpeg` / `ffprobe` (CLI Windows) & Python (`rembg`, `librosa`, `opencv-python` opsional untuk QC).
- **Kemandirian Ekosistem:** **Ya — 100% proyek dapat dibangun penuh menggunakan EffectCraft + FilmCraft** (atau sebagai alternatif setara menggunakan **Remotion / HTML5 Canvas** maupun **Adobe After Effects + Premiere Pro** jika user memilih jalur non-MCP).
- **Confidence Level:** **Tinggi (95%)** — seluruh efek inti (2.5D tilt, sunburst vektor, wave warp, chromatic aberration, blurred mesh gradient, dan beat-cut) terpetakan langsung ke kapabilitas 2D/2.5D compositor standar tanpa memerlukan *full 3D raytracing*.

---

## 3. Pipeline Rendering 100% CPU-Safe (AMD Ryzen 5 7520U)

> **ATURAN KERAS HARDWARE:** Prosesor laptop **AMD Ryzen 5 7520U** (4 Cores / 8 Threads dengan iGPU terintegrasi) **DILARANG** dipaksa menjalankan rendering GPU berat (`wgpu` compute/shader overload) agar sistem Windows tidak *lag*, *freeze*, atau *thermal throttle*. Seluruh eksekusi render **WAJIB** menggunakan mode CPU berikut:

### A. EffectCraft (`effectcraft-cli`) — Jalankan TANPA Flag `--gpu`
Secara bawaan, `effectcraft-cli` menjalankan *CPU software renderer* apabila flag `--gpu` **tidak disertakan**. Jangan pernah menambahkan `--gpu` pada perintah CLI atau konfigurasi batch render.

1. **Render Preview Cepat (Draft / Half Resolution — CPU-Only):**
   ```powershell
   effectcraft-cli --project project.ecproj render --out preview_cpu.mp4 --resolution half --quality draft
   ```
2. **Render Final Per-Scene / Komposisi (Full Resolution / Best Quality — CPU-Only):**
   ```powershell
   effectcraft-cli --project project.ecproj render --out scene.mp4 --format h264 --resolution full --quality best
   ```
   *(Jika dibutuhkan kanal transparansi alpha antar komposisi sebelum masuk FilmCraft, gunakan format intermediate lossless/ProRes 4444 jika didukung, atau rakit langsung via `.ectemplate`.)*

### B. FilmCraft (`filmcraft-cli`) — Jalankan DENGAN Flag `--gpu-rendering off`
Pada `filmcraft-cli`, *compositor* default dapat mencoba memakai `wgpu` GPU acceleration (seperti tercatat di `analysis.fcproj`: `"FilmCraft GPU Acceleration (wgpu)"`). Oleh karena itu, setiap proses ekspor **WAJIB** memaksa CPU reference renderer dengan flag `--gpu-rendering off`:

1. **Ekspor Preview Ringan (50% Scale — CPU-Only):**
   ```powershell
   filmcraft-cli --project master.fcproj export preview_cpu.mp4 --format h264 --gpu-rendering off --scale 0.5
   ```
2. **Ekspor Final Master (100% Scale — CPU-Only):**
   ```powershell
   filmcraft-cli --project master.fcproj export final.mp4 --format h264 --gpu-rendering off
   ```

### C. FFmpeg Throttled CPU Encoding & Kompilasi Lokal
Apabila melakukan *transcoding*, *concat*, *muxing* audio bersih, atau ekstraksi frame QC lewat FFmpeg, batasi thread ke separuh total logical processor (`-threads 4` dari 8 logical processors pada Ryzen 5 7520U):
```powershell
ffmpeg -threads 4 -i input.mp4 -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k output_safe.mp4
```
Jika melakukan build tool Rust lokal (`cargo build`), batasi paralelisme dengan `-j 4`.

---

## 4. Perbandingan Opsi Alternatif (Jika Tidak Menggunakan EffectCraft/FilmCraft)

1. **Remotion / HTML5 Canvas (Programmatic Web Stack):**
   - *Cocok jika:* Tim lebih nyaman menulis animasi berbasis kode React/CSS/Canvas 2D.
   - *Catatan CPU-Safe:* Gunakan `concurrency=2` atau `concurrency=4` saat `npx remotion render` dengan `--gl=swiftshader` / software rendering agar headless Chromium tidak membebani iGPU Ryzen 5 7520U.
2. **Adobe After Effects + Premiere Pro:**
   - *Cocok jika:* User ingin mengedit manual secara visual dengan *interface* Adobe.
   - *Catatan CPU-Safe:* Atur *Project Settings -> Video Rendering and Effects* ke **Mercury Playback Engine Software Only** (AE & Premiere) dan batasi *Multi-Frame Rendering* RAM/CPU allocation agar laptop tetap responsif.
