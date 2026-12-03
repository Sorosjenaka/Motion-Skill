# Quality Control (QC) & Fidelity Verification Checklist — `reference-windah-collage-kinetic-lyric-edit`

> **Target Verifikasi:** Rekonstruksi 1:1 Square dari `windah-lyric-edit-v5-PREVIEW-pakai-lagu.mp4` (bagian internal dari referensi `VID_20261118_152125.mp4`).
> **Standar Target:**
> - **Faithful Clone:** Skor Reference Fidelity terukur **≥ 95–98%** (diverifikasi secara visual per-frame dan metrik objektif, **dilarang mengklaim nilai tanpa pengukuran nyata**).
> - **Creative Upgrade / BANGER Pass:** Dipisahkan pada proyek/branch terpisah tanpa merusak *checkpoint* Faithful Clone.

---

## 1. Verifikasi Teknis & Integritas Pipeline (Pre-Flight Gate)

Luluskan seluruh pemeriksaan teknis berikut sebelum menghitung skor kualitas kreatif maupun fidelitas:

- [ ] **Resolusi & Aspect Ratio:** `1:1 Square` (mis. `1080x1080` untuk studio master; atau `480x848` jika merender *wrapper* 9:16 untuk perbandingan langsung *frame-diff* dengan `VID_20261118_152125.mp4`).
- [ ] **Frame Rate & Durasi:** `30.00 fps` Constant Frame Rate (CFR). Durasi segmen edit internal tepat `~13.37 detik` (`~401 frames`, dari `T00_01` frame `53` hingga `S08B` frame `453`) atau `15.90 detik` (`477 frames`) jika menyertakan pre-play & outro.
- [ ] **Kepatuhan CPU-Safe Render:**
  - [ ] `effectcraft-cli` dijalankan **TANPA** flag `--gpu`.
  - [ ] `filmcraft-cli` dijalankan **DENGAN** flag `--gpu-rendering off`.
  - [ ] Tidak terjadi *thermal throttling* ekstrem atau *dropped frames* akibat kelebihan beban CPU/GPU pada AMD Ryzen 5 7520U.
- [ ] **Frame Health Check:**
  - [ ] Nol (*0*) *black frames* tidak disengaja (selain *Pre-Play* `S00` dan *End Blackout* `S09` yang memang disengaja).
  - [ ] Nol (*0*) *frozen frames* saat gerakan kamera 2.5D atau transisi berlangsung.
  - [ ] Nol (*0*) *alpha halo* / pinggiran putih kasar pada 6 aset *cutout* karakter Windah.

---

## 2. Bobot Penilaian Reference Fidelity (Total 100%)

Gunakan tabel pembobotan resmi berikut saat menilai hasil render **Faithful Clone** terhadap frame referensi di `Video-Analyses/VID_20261118_152125/frames/`:

| Dimensi Fidelity | Bobot | Kriteria Lulus (Pass Threshold) | Metode Verifikasi |
| :--- | :---: | :--- | :--- |
| **1. Timing** | **25%** | Seluruh *hard cut*, *2-frame white flash*, dan kemunculan lirik jatuh tepat dalam toleransi **±1 frame** (`±33.3 ms` @ 30 fps) dibanding `shot-map.csv`. | Bandingkan timestamp `start_frame` & `end_frame` pada timeline `master.fcproj` dengan `shot-map.csv`. |
| **2. Composition** | **20%** | Posisi `(X, Y)`, skala (`%`), rotasi (`deg`), *layer depth* (BG/MG/FG), proporsi kartu UI Instagram, 3 mockup HP, dan jarak *safe area* sesuai referensi. | Overlay *50% difference blend* terhadap frame kunci `frame_01.80s.png` s.d. `frame_14.80s.png`. |
| **3. Typography** | **15%** | Teks persis sama (tidak ada typo), *line break* identik, bobot huruf tebal (*Geometric Sans Heavy/Black*), *padding* kotak label padat (`#6A1BFF`, `#E52521`, `#111111`), dan gaya 3D `"DOUGH"` tepat. | Inspeksi visual per-shot pada kata kunci & *glyph alignment*. |
| **4. Motion** | **15%** | Kurva *overshoot pop* (`cubic-bezier(0.34, 1.56, 0.64, 1.0)`), *exponential snap whip-pan* (`cubic-bezier(0.16, 1.0, 0.3, 1.0)`), *2.5D continuous drift*, dan arah *motion blur* sesuai. | Cek 1-frame step di titik transisi (`f53–54`, `f82–97`, `f110–127`, `f230–240`, `f312–321`, `f414–420`). |
| **5. Effects** | **10%** | Urutan *effect stack* benar: *Wave Warp + RGB Split* (S02C), *12-Ray Starburst* (S04B), *36-Point Sunburst* (S05A), *Mesh Gradient Blur 110–140px* (S06A/B), *Grid Shatter 12 tiles* (S07A). | Perbandingan visual *stack output* dengan frame referensi. |
| **6. Audio** | **10%** | *Clean master track* (`44.1 kHz Stereo`), sinkronisasi *beat drop* & *vocal transient* (`~124–128 BPM`), tanpa kebocoran *room noise* rekaman HP luar, bebas *clipping* (`< -1.0 dBTP`). | Cek waveform overlay pada `audio-beat-map.csv` & loudness meter. |
| **7. Color** | **5%** | Akurasi HEX latar & aksen per scene (`#4A4A4E`/`#A8E090`, `#0E0B26`/`#6A1BFF`, `#FFFFFF`/`#E6392F`, `#F4F3EF`/`#FF8C1A`/`#0077FF`, `#FF9100`/`#1A73E8`, `#F5F5F7`/`#E52521`, B&W `#111111`). | Color picker sampling pada hasil render vs palet `style-dna.md`. |

### Bukti Pengukuran Objektif (FFmpeg / Python)
Apabila membandingkan *cropped 1:1 inner region* hasil render dengan video referensi yang telah distabilkan/di-*crop*:
```powershell
# Hitung SSIM dan PSNR antara hasil render CPU-safe dan referensi (batas 4 threads)
ffmpeg -threads 4 -i render_final_cpu.mp4 -i ref_inner_cropped.mp4 -lavfi "[0:v][1:v]ssim;[0:v][1:v]psnr" -f null -
```
*(Catat skor SSIM/PSNR/LPIPS aktual apa adanya; jangan membulatkan atau mengarang angka.)*

---

## 3. Checklist Verifikasi Seluruh 8 Scene (`reference-windah-collage-kinetic-lyric-edit`)

> **Konteks Pembuka & Penutup (`S00`, `T00_01`, `S09`):**
> - [ ] `T00_01` (`f53–54`, `00:01.75–00:01.80`): White flash 2 frame penuh (`#FFFFFF`) memicu masuk ke Scene 1 *(acuan: `frame_01.80s.png`)*.
> - [ ] `S09` (`f453–477`, `00:15.10–00:15.90`): Hard blackout cut (`#08080A`) menutup Scene 8 dengan bersih tanpa sisa elemen grafis.

### Scene 1 — `S01`: `yeah!` Radial Aura Reveal (`f55–71` | `00:01.83–00:02.36` | `16 fr`)
- [ ] Latar abu-abu gelap (`#4A4A4E`) dengan cincin aura radial hijau limau lembut (`#A8E090`) tepat di tengah.
- [ ] Partikel debu halus melayang di *background*.
- [ ] Teks huruf kecil tebal `"yeah!"` (`#FFFFFF`) melakukan *scale pop* overshoot dari pusat dan stabil sebelum hard cut ke Scene 2A.

### Scene 2 — `S02A / S02B / S02C`: Cosmic Purple Box -> `FAST` Psychedelic Wave Warp (`f71–110` | `00:02.36–00:03.66` | `39 fr`)
- [ ] **`S02A` (`f71–82`):** Latar biru dongker luar angkasa (`#0E0B26`), partikel bintang, bola 3D magenta (`#FF2EB8`) bercahaya di kanan bawah, kotak ungu elektrik (`#6A1BFF`) miring `-4°` berisi teks `"I HIT"`.
- [ ] **`S02B` (`f82–97`):** Kotak bertumpuk `"I HIT"` / `"IT"` melakukan *whip-slide* horizontal dengan *directional motion blur* kuat, lalu digantikan zoom ekstrem kotak `"FAST"` *(acuan: `frame_02.80s.png`, `frame_03.20s.png`)*.
- [ ] **`S02C` (`f97–110`):** Latar *rotating B&W radial sunburst*, cutout wajah Windah di tengah-bawah dengan teks 3D pink melengkung `"FAST"` di atas kepala. Urutan stack benar: `Cutout + Text -> Wave Warp / Turbulent Displace -> RGB Chromatic Aberration` *(acuan: `frame_03.50s.png`)*.
- [ ] Transisi keluar menggunakan *Radial Zoom-Blur White Flash* (`f110–115`).

### Scene 3 — `S03A / S03B`: Instagram Post Card & 3D Tilted Caption Pan (`f110–150` | `00:03.66–00:05.00` | `40 fr`)
- [ ] **`S03A` (`f110–127`):** Kartu UI postingan Instagram 2.5D menampilkan foto Windah berbaju oranye tersenyum, lengkap dengan ikon *Heart, Comment, Share, Bookmark* *(acuan: `frame_03.80s.png`, `frame_04.20s.png`)*.
- [ ] **`S03B` (`f127–150`):** Kamera miring 3D (`Tilt X: +12°, Y: -8°`) melakukan *zoom-in* ke area caption bawah; ikon **hati merah 3D** (`#E62429`) pop di sisi kiri saat kamera melakukan *horizontal pan* cepat melewati teks `"Liked by bocilkematian and 67,020 others"` dan `"windahbasudara I hit it slow."` dengan *horizontal motion blur* *(acuan: `frame_04.50s.png`, `frame_04.80s.png`)*.

### Scene 4 — `S04A / S04B`: Calendar Date Counter & Monochrome Starburst Wipe (`f150–172` | `00:05.00–00:05.73` | `22 fr`)
- [ ] **`S04A` (`f150–160`):** Kanvas putih bersih minimalis (`#F7F7F7`) dengan badge lingkaran merah (`#E6392F`) bertuliskan `"28"` dan angka abu gelap (`#333338`) `"29"` bergeser horizontal presisi dalam 10 frame *(acuan: `frame_05.20s.png`)*.
- [ ] **`S04B` (`f160–172`):** *12-Ray Monochrome Starburst* putih memancar dari titik pusat di atas latar hitam pekat (`#08080A`) sebagai *luma wipe* berkecepatan tinggi *(acuan: `frame_05.50s.png`)*.

### Scene 5 — `S05A / S05B`: Orange Sunburst Cutout & `BOCIL KEMATIAN` 3D Album Card (`f172–234` | `00:05.73–00:07.80` | `62 fr`)
- [ ] **`S05A` (`f172–198`):** Latar krem hangat (`#F4F3EF`), *36-point orange vector sunburst* (`#FF8C1A`), dan cutout Windah bertopi hitam + jaket olive membesar (*scale-up*) dari tengah *(acuan: `frame_06.20s.png`)*.
- [ ] **`S05B` (`f198–234`):** Teks raksasa biru *double-outline* `"GO"` (`#0077FF`) muncul di belakang cutout; seluruh komposisi kemudian *zoom-out* menjadi kartu sampul album 3D melayang berlabel `"BOCIL KEMATIAN"` di atas latar *blurred mesh gradient* oranye/biru *(acuan: `frame_06.80s.png`, `frame_07.30s.png`)*.
- [ ] Transisi Z-axis mulus mempertahankan kontinuitas latar *mesh gradient* ke Scene 6A.

### Scene 6 — `S06A / S06B`: Apple-Music Style Blurred Mesh Gradient Lyrics (`f234–321` | `00:07.80–00:10.70` | `87 fr`)
- [ ] **`S06A` (`f234–270`):** Latar *mesh gradient* blur (`Radius 110–140px`, oranye `#FF7B39`/`#FF9100`, biru `#0077FF`/`#1A73E8`, pink `#FF4D94`) + partikel debu halus. Lirik `"Gotta get ready, tonight is my show"` tersorot kata demi kata (`35% -> 100%` opacity + *soft glow*) tepat mengikuti ritme vokal *(acuan: `frame_08.30s.png`)*.
- [ ] **`S06B` (`f270–321`):** Lirik `"if you okay,"` terpusat di atas cincin konsentris biru/oranye yang diblurkan, lalu keluar dengan *extreme horizontal whip-streak* (*light streak motion blur*) pada `00:10.50` *(acuan: `frame_09.50s.png`, `frame_10.50s.png`)*.

### Scene 7 — `S07A / S07B`: 3-Phone Mockup Collage, Red Labels & Grid Shatter (`f321–391` | `00:10.70–00:13.05` | `70 fr`)
- [ ] **`S07A` (`f321–358`):** Kanvas putih studio (`#F5F5F7`) berisi 3 *mockup* smartphone 2.5D bertumpuk dan pelat label merah bertumpuk (`#E52521`) bertuliskan `"GOT THE"` / `"BIG"` / `"POINTERS"` *(acuan: `frame_11.30s.png`)*.
- [ ] Di akhir `S07A` (`00:11.80`), muncul patahan kisi persegi panjang (*12-tile rectangular mosaic grid shatter*) dengan *offset* X/Y ±25px selama transisi ke `S07B` *(acuan: `frame_11.80s.png`)*.
- [ ] **`S07B` (`f358–391`):** *Whip-zoom* agresif masuk ke close-up mata terbelalak pada ponsel tengah; kotak label merah `"NOSE"` di kanan atas dan `"RIGHT"` / `"UNDER"` di kiri bawah menghantam masuk dengan *directional motion blur* *(acuan: `frame_12.30s.png`, `frame_12.80s.png`)*.

### Scene 8 — `S08A / S08B`: Monochrome B&W Climax & `DOUGH` 3D Slam (`f391–453` | `00:13.05–00:15.10` | `62 fr`)
- [ ] **`S08A` (`f391–420`):** Potret B&W kontras tinggi Windah mengenakan jas (`#D8D8D8` / `#111111`); pelat label hitam (`#111111`) dengan teks putih *heavy italic* `"THESE"` / `"GUYS"` / `"MAD"` berputar (*2.5D card flip*) melintasi area mata kanan *(acuan: `frame_13.30s.png`, `frame_13.80s.png`)*.
- [ ] **`S08B` (`f420–453`):** Cutout B&W sudut atas-bawah memegang mangkuk + *watermark* halus `"DONASI"` / `"bocil"`; pelat hitam `"I GOT"` / `"ALL"` muncul di kiri bawah disusul hantaman (*slam*) teks 3D-extruded putih raksasa `"DOUGH"` di sepertiga bawah sebelum *hard blackout cut* *(acuan: `frame_14.30s.png`, `frame_14.80s.png`)*.

---

## 4. Checklist Creative Quality (Penilaian Independen & BANGER Pass)

Evaluasi terpisah dari Fidelity untuk memastikan hasil akhir terasa setara produksi komersial profesional:

- [ ] **Hook (0–2 detik pertama):** *2-frame white flash* -> `"yeah!"` -> `"I HIT"` langsung mengunci perhatian tanpa jeda kosong.
- [ ] **Readability (Keterbacaan Lirik):** Semua teks cepat (termasuk `"I hit it slow"`, `"Gotta get ready"`, `"POINTERS"`, `"DOUGH"`) tetap terbaca jelas minimal selama *hold frame* puncaknya meski ada *motion blur* saat masuk/keluar.
- [ ] **Pacing & Tension-Release:** Kontras energi terjaga — *staccato* cepat di Scene 1–5, ruang napas melodik (*breathing space*) di Scene 6, lalu eskalasi klimaks brutalist & monokrom di Scene 7–8.
- [ ] **Visual Coherence:** Walaupun berganti 5 modul estetika, setiap transisi memakai penghubung optik (*zoom-blur flash*, *starburst wipe*, *Z-axis card push-through*, *whip-streak*, *grid shatter*) sehingga tidak terasa seperti tempelan acak.
- [ ] **Audio Clarity & Mixing:** Vokal rap terdengar bersih di atas *kick/bass*, tanpa *room tone* luar, dan terkompresi rapi di target loudness media sosial (`-14 LUFS` integrated, *true peak* `≤ -1.0 dBTP`).
- [ ] **Professional Finish (Creative Upgrade Options — Jangan Campur ke Faithful Clone):**
  - *Opsional BANGER Pass:* Menambahkan *custom SFX risers/whoosh/sub-impact* berlapis pada tiap transisi Scene 1–8, *subtle camera shake* saat `"FAST"` & `"DOUGH"` slam, dan *optical film grain* 35mm tipis (`2–3%`) untuk menyatukan tekstur seluruh komposisi.
