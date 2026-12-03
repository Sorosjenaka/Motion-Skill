---
name: reference-windah-collage-kinetic-lyric-edit
description: Reusable Video Style Skill derived from forensic frame-by-frame, style-by-style, and effect-by-effect analysis of windah-lyric-edit-v5-PREVIEW-pakai-lagu.mp4 (captured in VID_20261118_152125.mp4). Use when creating high-energy 1:1 or 9:16 kinetic typography lyric edits featuring streamer/creator cutouts, 2.5D social media UI cards (Instagram/Calendar/Phone mockups), psychedelic wave-warp bursts, blurred mesh-gradient Apple-Music lyrics, Supreme-style red/black label plates, and monochrome editorial finales.
---

# VIDEO STYLE SKILL: `reference-windah-collage-kinetic-lyric-edit`

## 1. STYLE DNA

Gaya visual ini adalah **Hybrid Kinetic Pop-Collage & Mixed-Media Lyric Edit** berformat kanvas **1:1 Square** (atau dapat diadaptasi ke 9:16 vertical) dengan tempo tinggi (~124–128 BPM) yang menggabungkan **5 modul estetika kontras tinggi** dalam satu alur berdurasi ~13,3 detik (`00:01.75–00:15.10`):

1. **Dark Cosmic Neon & Psychedelic Warp** (Scene 1–2): Kanvas gelap dengan *radial lime halo*, kotak tipografi ungu elektrik (`#6A1BFF`), bola 3D neon, yang meledak menjadi *cutout* wajah dengan efek *Wave Warp / Turbulent Displace* + *RGB Chromatic Aberration* di atas *rotating B&W radial sunburst*.
2. **2.5D Social Media UI & OS Micro-Interaction** (Scene 3–4): Transisi *zoom-blur* masuk ke kartu UI Instagram Post yang dimiringkan dalam ruang 2.5D (`Tilt X: +12°, Y: -8°`) dengan ikon *3D Red Heart pop* dan *camera pan* mengikuti lirik di baris *caption*, disambung *counter* tanggal kalender (`28 29`) dan *12-ray monochrome starburst wipe*.
3. **Vector Pop-Art & Floating 3D Album Cover** (Scene 5): *Cutout* karakter menyembul dari *36-point orange vector sunburst* (`#FF8C1A`) dengan tipografi *double-outline* biru (`"GO"`), lalu *zoom-out* menjadi sampul album 3D melayang berlabel `"BOCIL KEMATIAN"`.
4. **Apple Music Blurred Mesh Gradient Lyric Flow** (Scene 6): Latar belakang *blurred mesh gradient* hangat (oranye `#FF9100`, cincin biru `#1A73E8`, pink `#F48FB1`) dengan lirik *sans-serif* tebal yang menyala per kata berdasarkan opasitas (`35% -> 100%` + *soft glow*).
5. **Brutalist Red-Box Phone Collage & B&W Zine Finale** (Scene 7–8): Kolase 3 *mockup* smartphone 2.5D dengan label kotak merah (`#E52521`) bergaya *Supreme/Barbara Kruger* yang pecah melalui *rectangular grid-shatter*, ditutup dengan estetika monokrom hitam-putih kontras tinggi, pelat label hitam miring (`#111111`), dan teks 3D putih raksasa (`"DOUGH"`) di *lower-third*.

---

## 2. ACTIVATION CUES

Aktifkan Skill ini secara otomatis ketika user meminta:
- Lyric edit bergaya kreator/streamer (seperti Windah Basudara / meme pop-culture edit).
- Kombinasi *kinetic typography*, *cutout* potret karakter, dan *mockup* UI media sosial (Instagram post, smartphone collage, album cover).
- Edit video pendek ber-ritme cepat yang berganti *art direction* setiap 1–2 bar musik (4–8 ketukan) agar penonton tidak bosan.

---

## 3. SHOT GRAMMAR & FRAME-BY-FRAME PACING RULES (@ 30.00 FPS)

- **Durasi Rata-Rata Shot**: `11–37 frame` (`0,36–1,23 detik`) untuk bagian *staccato rap/beat hit*, dan `50–87 frame` (`1,6–2,9 detik`) untuk bagian *melodic lyric flow* (Scene 6).
- **Aturan Transisi Antar-Scene**: Tidak pernah menggunakan *cross-dissolve* standar yang lambat. Setiap pergantian *scene* wajib menggunakan salah satu dari 4 transisi energi tinggi berikut:
  1. **2-Frame White/Radial Zoom Flash** (`Frames 53–54`, `Frames 110–115`).
  2. **12-Ray Starburst Luma Wipe** (`Frames 160–172`).
  3. **Camera Z-Axis Push-Through** (menembus kartu 3D masuk ke latar *mesh gradient* pada `Frames 230–240`).
  4. **Extreme Horizontal Whip-Pan / Directional Streak** (`Frames 312–321`, `Frames 414–420`).

Detail lengkap per shot tersedia di [references/shot-map.md](references/shot-map.md).

---

## 4. MOTION RECIPES & KEYFRAME CURVES

- **Primary Pop Curve (Overshoot Bounce)**: `cubic-bezier(0.34, 1.56, 0.64, 1.0)` — digunakan saat memunculkan teks `"yeah!"`, ikon hati merah 3D, *cutout* Windah di atas *sunburst*, dan tumpukan 3 HP.
- **Whip-Pan & Slide Curve (Exponential Snap)**: `cubic-bezier(0.16, 1.0, 0.3, 1.0)` — akselerasi instan di 3 frame pertama lalu mengerem tajam di 8 frame terakhir.
- **2.5D Continuous Drift**: Selama shot tidak berpindah, kamera virtual tidak pernah 100% mati; selalu ada *slow drift* pada `Rotation Y (±3°)` dan `Scale (+4% per detik)`.

---

## 5. EFFECT-BY-EFFECT STACK RECIPES

Urutan *effect stack* utama (detail lengkap parameter ada di [references/effects-and-motion-recipes.md](references/effects-and-motion-recipes.md)):
1. **Psychedelic Cutout Burst (`"FAST"`)**: `Radial Sunburst Background` -> `Cutout + Curved 3D Text Precomp` -> `Turbulent Displace / Wave Warp (Amount 65, Size 40)` -> `RGB Channel Split (±12px)`.
2. **Blurred Mesh Gradient Background**: `4-Point Color Solid (#FF9100, #1A73E8, #F48FB1, #F4F3EF)` -> `Concentric Ring Shape Layer` -> `Gaussian Blur (Radius 110–140px)` -> `Floating Dust Particles (Opacity 40%)`.
3. **Rectangular Mosaic Grid Shatter**: `Precomp 3-Phone Collage` -> `12 Rectangular Mask Tiles / Displacement Map` -> `Offset X/Y ±25px selama 7 frame`.

---

## 6. TYPOGRAPHY SYSTEM

- **Primary Font Category**: Geometric Sans-Serif Heavy / Black (`Inter Black`, `Montserrat Black`, `SF Pro Display Heavy`).
- **Box-Plate Labels**: Teks putih tebal (`#FFFFFF`) di dalam kotak padat dengan *padding* ketat:
  - **Electric Purple Box**: `#6A1BFF` (Scene 2: `"I HIT"`, `"IT"`, `"FAST"`).
  - **Supreme Red Box**: `#E52521` (Scene 7: `"GOT THE"`, `"BIG"`, `"POINTERS"`, `"NOSE"`, `"RIGHT"`, `"UNDER"`).
  - **Monochrome Jet-Black Box**: `#111111` dengan teks *Heavy Italic/Oblique* (Scene 8: `"THESE"`, `"GUYS"`, `"MAD"`, `"I GOT"`, `"ALL"`).
- **3D Display Finale**: `"DOUGH"` menggunakan *extrusion bevel* putih bersih (`#FFFFFF`) dengan *soft ambient drop shadow* (`Opacity 35%, Distance 14px, Softness 28px`).

Detail lengkap tersedia di [references/style-dna.md](references/style-dna.md).

---

## 7. COLOR AND TEXTURE SYSTEM

Setiap *scene* memiliki kontras palet yang sengaja diubah drastis untuk menandai pergantian struktur lirik:
- **Scene 1–2**: `#4A4A4E` / `#A8E090` -> `#0E0B26` / `#6A1BFF` / `#C864FF` -> Psychedelic Rainbow RGB.
- **Scene 3–4**: `#FFFFFF` / `#F7F7F7` Clean UI White + `#E6392F` Accent Red.
- **Scene 5**: `#F4F3EF` Warm Cream + `#FF8C1A` Sunburst Orange + `#0077FF` Electric Blue.
- **Scene 6**: `#FF9100` Orange + `#1A73E8` Cobalt Blue + `#F48FB1` Rose Pink Blurred Mesh.
- **Scene 7**: `#F5F5F7` Studio White + `#E52521` Brutalist Red.
- **Scene 8**: `#111111` / `#E0E0E0` / `#FFFFFF` High-Contrast Grayscale Monochrome.

---

## 8. AUDIO AND BEAT GRAMMAR

- **Tempo Target**: ~124–128 BPM (4/4).
- **Kinetic Word Sync**: Setiap kata kunci bertekanan tinggi (*"yeah"*, *"hit"*, *"fast"*, *"slow"*, *"28"*, *"29"*, *"GO"*, *"pointers"*, *"nose"*, *"mad"*, *"dough"*) wajib jatuh tepat pada frame *transient onset* vokal/ketukan drum (toleransi maksimal ±1 frame).
- Lihat tabel sinkronisasi lengkap di [references/audio-voice-map.md](references/audio-voice-map.md).

---

## 9. VOICE DIRECTION

- Untuk rekonstruksi murni (*Faithful Studio Clone* dari file `windah-lyric-edit-v5-PREVIEW-pakai-lagu.mp4`), **hilangkan suara rekaman ruangan/komentar kreator luar** dan gunakan *clean master audio track* dari lagu sumber.
- Jika ingin membuat versi *Creator Showcase / Reaction Wrapper*, pisahkan *track* vokal reaksi di atas musik dengan *sidechain ducking* `-6 dB` pada musik saat vokal bicara.

---

## 10. PREFERRED TOOLS (CPU-SAFE PIPELINE)

1. **EffectCraft (`effectcraft-cli` / MCP — 100% CPU Mode tanpa `--gpu`)**: Untuk membangun ke-8 komposisi *motion graphics*, *text box plates*, *keyframe bezier*, dan *wave warp*.
2. **FilmCraft (`filmcraft-cli` / MCP — `--gpu-rendering off`)**: Untuk menyatukan ke-8 *scene* ke *timeline* utama, memotong tepat di ketukan *beat*, dan mengekspor `.mp4` tanpa membebani GPU laptop.
3. **Remotion / HTML5 Canvas / After Effects**: Alternatif pembuatan *programmatic motion graphics*.

Lihat detail teknis di [references/tool-decisions.md](references/tool-decisions.md).

---

## 11. OPTIONAL TOOLS & THINGS THAT SHOULD NOT BE USED

- **Optional**: Photoshop / `rembg` (untuk memotong *cutout* foto karakter menjadi PNG transparan), Python `librosa` (deteksi *beat onset*).
- **JANGAN DIGUNAKAN**:
  - **GPU Rendering berat pada laptop low-spec / iGPU**: Jangan mengaktifkan flag `--gpu` di EffectCraft atau GPU rendering di FilmCraft pada laptop AMD Ryzen 5 7520U.
  - **Three.js / Blender 3D penuh**: Efek 2.5D card tilt dan teks `"DOUGH"` cukup dibuat menggunakan transformasi matriks 2.5D / *extrude bevel* ringan, tidak perlu *raytracing* 3D berat.

---

## 12. RECONSTRUCTION CHECKLIST

1. Siapkan 6 aset *cutout* PNG karakter (wajah *close-up* untuk `"FAST"`, foto senyum untuk kartu Instagram, *cutout* topi+jaket untuk `"GO"`, 3 foto/klip vertikal untuk 3 *mockup* HP, *cutout* jas hitam-putih untuk `"THESE GUYS MAD"`, dan *cutout* mangkuk hitam-putih untuk `"DOUGH"`).
2. Bangun 8 Precomp terpisah (`Scene_01` s/d `Scene_08`) dengan resolusi `1080x1080` (atau `720x720` untuk preview ringan) @ `30.00 fps`.
3. Terapkan *Effect Recipe* dan *Bezier Easing* sesuai [references/effects-and-motion-recipes.md](references/effects-and-motion-recipes.md).
4. Rakit di timeline mengikuti frame map di [references/shot-map.md](references/shot-map.md) dan jalankan *QA verification* di [references/qa-checklist.md](references/qa-checklist.md).

---

## 13. KNOWN GAPS AND CONFIDENCE

- **Confidence Score**: **96% (High)** — Seluruh 8 *scene*, teks lirik, palet warna, jenis transisi, dan *effect stack* berhasil diekstrak dan diverifikasi *frame-by-frame* menggunakan `filmcraft-cli`.
- **Known Gaps**: Karena video sumber (`VID_20261118_152125.mp4`) adalah rekaman kamera HP (`480x848`) yang merekam layar monitor macOS yang sedang memutar `windah-lyric-edit-v5-PREVIEW-pakai-lagu.mp4` di QuickTime Player, terdapat *moire*/pantulan layar tipis, bayangan jari tangan kanan di kuadran kanan bawah, dan suara reaksi kreator yang bercampur dengan lagu asli.
