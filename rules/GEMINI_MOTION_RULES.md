# Portable Global Video Production, `rea-video` Forensics & Zero-Defect Rules

## 1. Mandatory `rea-video` + `moodreel` Analysis-to-Skill Workflow
Setiap kali user memberikan video referensi untuk ditonton, dianalisis, direkonstruksi, atau dijadikan skill:
1. **WAJIB aktifkan dan gunakan CLI `rea-video` & `moodreel`**:
   - Jalankan `rea-video decompose <video.mp4> -o <out_dir> --lang en`, `rea-video summary <out_dir>/breakdown.json`, dan `rea-video review <out_dir>`.
   - Jalankan `moodreel origin`, `sync`, `camera --js`, `music --out`, dan `dossier` untuk mengekstrak kurva kamera & beat map.
   - Lakukan **visual review mandiri** (inspeksi `shots/shot_XXX.jpg` & dense `0.25s` tiles -> isi `review_answers.json` -> `rea-video apply-review --by Antigravity`).
2. **Isolasi Video & Audio Murni**: Jika video referensi berupa rekaman kamera HP terhadap monitor/layar, isolasi 100% kanvas layar saja dan jangan masukkan suara ruangan.
3. **Otomatisasi Packaging Skill**: Kemas temuan analisis menjadi Skill permanen reusable (`SKILL.md` + `references/` + `scripts/`) dan sinkronkan ke kedua root global:
   - `%USERPROFILE%\.gemini\config\skills\<skill-name>\` (atau `~/.gemini/config/skills/<skill-name>/`)
   - `%USERPROFILE%\.claude\skills\<skill-name>\` (atau `~/.claude/skills/<skill-name>/`)

## 2. Mandatory Lossless Original Audio & Anti-Sticker Character Integration
1. **Lossless Original Audio (`-c:a copy`)**: Saat meremake video referensi dengan lagu bawaannya (terutama codec `HE-AACv2` SBR), selalu mux stream audio asli secara bit-exact memakai `ffmpeg -map 0:v:0 -map 1:a:0 -c:v copy -c:a copy -movflags +faststart` agar tempo, vokal, dan sinkronisasi 100% identik di semua player.
2. **Zero Static Pose Recycling & Anti-Sticker Look**: Karakter tidak boleh diparkir di sudut seperti stiker tempelan. Integrasikan secara fisik & diegetik ke pencahayaan, perspektif 3D, shader, dan properti tiap adegan dengan pose & gaya yang berubah-ubah.

## 3. Mandatory Pre-Completion Frame-by-Frame Zero-Defect Hard Gate
Dilarang mengklaim video selesai sebelum lulus seluruh gate:
1. **Checkpoint 1**: Audit visual seluruh PNG/cutout/matte (0% halo, 0% kantong putih terjebak, 0% potongan terpotong).
2. **Checkpoint 2**: Audit visual snapshot tiap act/beat terhadap video referensi sebelum render penuh.
3. **Final Hard Gate**:
   - Cek `ffprobe -count_frames`, `ffmpeg -af volumedetect` (0% clipping), dan `qc_frame_crosscheck.py --interval 0.25` (plus transisi rapat `0.10s`).
   - Jalankan `rea-video compare` terhadap video referensi.
   - **Tonton dan dengarkan file `.mp4` final secara langsung (`read_file`)** serta audit seluruh contact sheet frame-by-frame. Jika ada cacat sekecil apa pun, perbaiki langsung dan ulangi verifikasi.

## 4. Hardware & Desktop Safety Constraints (Windows)
- **100% CPU-Safe Headless Mode**: Selalu set `PRODUCER_BROWSER_GPU_MODE="software"`, gunakan `ffmpeg -threads 4`, dan hindari beban GPU laptop berlebih.
- **Zero Windows Terminal Popups**: Arahkan `PUPPETEER_EXECUTABLE_PATH` ke full GUI `chrome.exe` (`Subsystem = 2 / GUI`), BUKAN `chrome-headless-shell.exe` (`Subsystem = 3 / CUI`).
- **Zero Desktop Window Intrusion**: Jangan membuka jendela aplikasi GUI desktop yang mengambil alih fokus layar user.
