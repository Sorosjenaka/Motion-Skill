# Effect-by-Effect & Motion Recipes — Windah Collage Kinetic Lyric Edit

**Video Referensi:** `VID_20261118_152125.mp4` (`windah-lyric-edit-v5-PREVIEW-pakai-lagu.mp4`)  
**Spesifikasi Sumber Terverifikasi:** `30 fps` (CFR `30/1`), `Rec.709`, komposisi utama playback `1:1` (direkam pada container portrait `480x848`, H.264 High, YUV 4:2:0 8-bit, Audio AAC 44.1 kHz Stereo).  
**Cakupan Dokumen:** Pembedahan lengkap **9 Effect Recipe Cards** (Frames `55–453` @ 30fps) meliputi *Effect Stack Order*, parameter terukur/terestimasi, kurva keyframe *Cubic Bezier*, serta implementasi lintas engine untuk **EffectCraft (CPU-Safe Mode)** dan **Adobe After Effects**.

---

## Panduan Global & Standar CPU-Safe Pipeline

1. **Basis Frame Rate & Timeline:** Seluruh nomor frame dan durasi pada dokumen ini mengacu pada **30 fps** (`1 frame = 33.33 ms`).
2. **Aturan Urutan Tumpukan Efek (*Effect Stack Order*):** Efek diproses secara sekuensial dari atas ke bawah (atau *Bottom-to-Top* pada layer stack komposisi, lalu *Top-to-Bottom* pada panel Effects). Mengubah urutan *Blur*, *Displace*, dan *Chromatic Aberration* akan menghasilkan tampilan yang berbeda drastis.
3. **Konvensi Sudut Blur (AE vs EffectCraft/CSS):**
   - Di **Adobe After Effects**, `Directional Blur > Direction` menggunakan `0°` = vertikal (atas-bawah) dan `90°` = horizontal (kiri-kanan).
   - Di **EffectCraft / CSS Vector Math**, sudut rotasi blur dapat mengikuti sumbu X (`0°` horizontal) atau sumbu AE tergantung node shader. Pada setiap resep di bawah, arah vektor ditulis eksplisit (**Horizontal / Vertikal**) agar bebas ambiguitas.
4. **Mode Wajib CPU-Safe (Laptop / Integrated GPU Safe):**
   - **EffectCraft (`effectcraft-cli`):** **DILARANG** menyertakan flag `--gpu`. Gunakan CPU software renderer bawaan; saat iterasi preview gunakan `--resolution half --quality draft`.
   - **FilmCraft (`filmcraft-cli`):** Wajib gunakan `--gpu-rendering off` saat ekspor.
   - **Adobe After Effects:** Gunakan *Software Only* (*Mercury Software Only*) apabila GPU laptop mengalami *thermal throttling*, aktifkan *Region of Interest (ROI)* saat preview blur berat (`Radius >= 60px`), dan lakukan *Pre-render / Proxy* untuk *Mesh Gradient 120px* serta *3D Extrude*.

---

## Ringkasan Peta Efek & Timeline (Frames 55–453 @ 30fps)

| No | Nama Resep Efek | Frame Range | Timestamp (30fps) | Durasi | Target Visual Utama | Kategori Dominan |
| :--- | :--- | :---: | :---: | :---: | :--- | :--- |
| 1 | Radial Aura Halo & Overshoot Scale Pop | `55–71` | `01.83s – 02.37s` | 16f | Teks `"yeah!"` + ring `#A8E090` | Glow/Blur + Scale Spring |
| 2 | Whip-Slide Kinetic Box Duplication & Directional Blur | `71–97` | `02.37s – 03.23s` | 26f | Box `"I HIT IT -> FAST"` | Transform + Motion Blur |
| 3 | Psychedelic Wave Warp + RGB Aberration + Sunburst | `97–110` | `03.23s – 03.67s` | 13f | Cutout Windah + `"FAST"` pink | Distortion + Channel Shift |
| 4 | 2.5D Instagram Card Perspective Pan & 3D Red Heart Pop | `110–150` | `03.67s – 05.00s` | 40f | Kartu IG `"I hit it slow"` + Heart | 3D Camera + Radial/Dir Blur |
| 5 | Monochrome 12-Ray Starburst Luma Matte Wipe | `160–172` | `05.33s – 05.73s` | 12f | Transisi wipe penuh layar | Matte/Mask Transition |
| 6 | Multi-Plane Parallax Album Cover & Mesh Gradient | `172–234` | `05.73s – 07.80s` | 62f | Kartu `"GO / BOCIL KEMATIAN"` | 2.5D Z-Depth + Mesh Blur |
| 7 | Opacity Lyric Reveal & Extreme Horizontal Whip-Streak | `234–321` | `07.80s – 10.70s` | 87f | Lirik `"you okay,"` + exit whip | Text Animator + Whip Blur |
| 8 | 3-Phone Collage Grid Shatter / Mosaic Slice | `321–358` | `10.70s – 11.93s` | 37f | `"GOT THE BIG POINTERS"` 3 HP | Displacement/Slice + Zoom |
| 9 | Monochrome B&W High-Contrast & 3D Extruded Slam | `391–453` | `13.03s – 15.10s` | 62f | `"THESE GUYS MAD / DOUGH"` | Color Grade + 3D Extrude |

---

## Kamus Konversi Kurva Keyframe (Cubic Bezier ↔ After Effects Graph)

| Nama Profil Gerak | CSS / EffectCraft `cubic-bezier` | Karakteristik Gerak | Ekuivalen After Effects (Speed / Value Graph) |
| :--- | :--- | :--- | :--- |
| **Overshoot Pop** | `cubic-bezier(0.34, 1.56, 0.64, 1)` | Meluncur cepat lalu melewati target (`108%`) sebelum memantul balik (`100%`) | Outgoing Velocity `~75%` Influence, Peak di `f+8`, Settle In `~65%` Influence (atau keyframe 3-titik `80% -> 108% -> 100%`) |
| **Snappy Expo Out** | `cubic-bezier(0.22, 1, 0.36, 1)` | Akselerasi instan di frame awal, lalu deselerasi panjang nan halus | Outgoing Influence `22–36%` (cepat), Incoming Influence `78–85%` (landai panjang) |
| **Whip Attack / Exit** | `cubic-bezier(0.70, 0, 0.84, 0)` | Diam sejenak (hold/anticipation) lalu melejit ekstrem di ujung interval | Outgoing Influence `70–84%`, Incoming Velocity tinggi di frame cut |
| **Hard Slam + Damping** | `cubic-bezier(0.16, 1, 0.30, 1)` | Tumbukan instan ke target dengan pengereman mikro | Outgoing Influence `16%`, Incoming Influence `70–80%` + ekspresi decay shake |

---

## Effect Recipe Cards (Detail Per Efek)

---

### Effect Recipe 1: Radial Aura Halo & Overshoot Scale Pop

- **Kategori:** Light/Blur + Spatial Transform (Kinetic Pop)
- **Lokasi Frame (@ 30fps):** `Frame 55 – 71` (`00:01.83 – 00:02.37`, durasi `16 frames`)
- **Target Layer:** Teks `"yeah!"` (putih bold lowercase, center-aligned), Ring Shape `#A8E090`, Partikel debu/bokeh halus, dan Background slate-grey.
- **Status Verifikasi:** *Verified* (ring hijau `#A8E090` dengan blur tebal di belakang `"yeah!"` dan partikel debu teramati langsung pada `frame_02.20s.png`; nilai radius/overshoot *Inferred* terukur dari proporsi frame).

#### Effect Stack Order (Bottom-to-Top Layer + Effects)
1. **Layer 1 (Bottom) — Solid Background:** Warna abu-abu gelap/slate dengan *Radial Vignette* tipis di tepi frame.
2. **Layer 2 — Shape Layer (`Aura_Ring`):** Lingkaran kosong (*Stroke only*, `#A8E090`) di belakang teks.
   - *Effect 2A:* **Gaussian Blur** (`Radius: 60px`, *Repeat Edge Pixels: Off*) — **WAJIB** diterapkan pada ring terlebih dahulu sebelum komposit agar pinggiran aura menyebar lembut tanpa batas keras.
   - *Blend Mode:* `Screen` / `Add` (opacity `75–90%`) agar warna hijau pastel berpendar di atas slate background.
3. **Layer 3 — Dust / Bokeh Micro-Particles:** Partikel titik putih acak berukuran `2–4px` dengan sedikit *motion streak*.
4. **Layer 4 (Top) — Text Layer (`"yeah!"`):** Font geometric sans-serif bold (`#FFFFFF`), bersih tanpa blur (tetap tajam sebagai *focal point*).

#### Parameter & Keyframe Exact
- **Ring `#A8E090`:**
  - *Stroke Width:* `28–36px` (sebelum blur), *Diameter:* `~58%` lebar komposisi.
  - *Gaussian Blur Radius:* `60px` konstan (atau animasi `40px -> 60px` pada `f55–f63`).
  - *Scale Ring:* `70%` (`f55`) → `112%` (`f63`) → `102%` (`f71`), berdenyut sedikit lebih besar daripada teks untuk efek *shockwave aura*.
- **Teks `"yeah!"`:**
  - *Scale:* `80%` (`f55`) → `108%` (`f63`, puncak overshoot) → `100%` (`f71`, settle).
  - *Opacity:* `0%` (`f55`) → `100%` (`f58`).
- **Keyframe Bezier Curve:** `cubic-bezier(0.34, 1.56, 0.64, 1)` pada kurva skala `f55 -> f71`.

#### Implementasi Lintas Engine
- **EffectCraft (CPU-Safe Mode):**
  - Gunakan node `Ellipse` (stroke `#A8E090`, fill `transparent`) → pasang node `GaussianBlur { radius: 60.0, quality: "medium" }` → komposit dengan `blend: "screen"`.
  - Terapkan keyframe `scale` pada teks dengan fungsi easing `cubic_bezier(0.34, 1.56, 0.64, 1)` (atau 3 keyframe eksplisit `0.80 -> 1.08 -> 1.00` jika curve >1.0 di-clamp).
  - **Optimasi CPU:** Pre-rasterize `Aura_Ring` yang sudah di-blur pada resolusi half (`--resolution half`) saat draft, atau gunakan *cached radial gradient texture* (3 stop warna `#A8E090` alpha `0 -> 0.55 -> 0`) untuk menggantikan `GaussianBlur 60px` real-time sehingga render CPU **3–4x lebih cepat** dengan hasil visual identik.
- **Adobe After Effects:**
  - Buat *Shape Layer* lingkaran (`Ellipse Path`, tanpa Fill, `Stroke: #A8E090`, `Width: 32px`).
  - Terapkan `Effect > Blur & Sharpen > Gaussian Blur` (`Blurriness: 60`, centang *Legacy* atau matikan *Repeat Edge Pixels*). Set *Blending Mode* layer ke `Screen`.
  - Pada Text Layer `"yeah!"`, pasang keyframe `Scale`: `f55 = [80,80]`, `f63 = [108,108]`, `f71 = [100,100]`. Tekan `F9` (*Easy Ease*), buka *Graph Editor (Speed Graph)* dan tarik handle keluar `f55` ke `~60%` dan handle masuk `f63` ke `~75%` untuk pantulan halus.

---

### Effect Recipe 2: Whip-Slide Kinetic Box Duplication & Directional Motion Blur

- **Kategori:** Kinetic Typography + Directional Motion Blur
- **Lokasi Frame (@ 30fps):** `Frame 71 – 97` (`00:02.37 – 00:03.23`, durasi `26 frames`)
- **Target Layer:** Strip/kotak teks ungu elektrik (`"I HIT IT"` bertumpuk vertikal dengan duplikasi kotak horizontal + objek bola ungu di kanan bawah + transisi menuju `"FAST"`).
- **Status Verifikasi:** *Verified* (terlihat jelas pada `frame_02.80s.png`: strip kotak ungu dengan teks putih tebal `"I HIT"` / `"IT"`, streak blur horizontal kuat, dan bola ungu di pojok kanan bawah).

#### Effect Stack Order (Bottom-to-Top Layer + Effects)
1. **Layer 1 (Bottom) — Deep Dark Purple/Black Background:** Warna dasar gelap keunguan agar kotak ungu menyala kontras.
2. **Layer 2 — Accent Sphere / Geometric Prop:** Lingkaran/bola bergradasi ungu-lavender di kanan bawah yang ikut bergeser sebagai penyeimbang komposisi.
3. **Layer 3 — Kinetic Text Box Group (`"I HIT IT"` & Duplikatnya):**
   - *Sub-layer 3A:* Kotak solid ungu (`Fill`) dengan teks putih kapital tebal (*Condensed/Heavy Sans*).
   - *Sub-layer 3B:* Duplikat kotak (offset X/Y bertingkat dan *Repeater/Tile* horizontal).
   - *Effect 3A (Parent/Adjustment Layer):* **Directional Blur** (arah **Horizontal**, `0°` CSS / `90°` AE) yang diikat pada puncak kecepatan translasi.
   - *Effect 3B:* **Motion Blur** komposisi dengan *Shutter Angle `180°`*.

#### Parameter & Keyframe Exact
- **Translasi Posisi X (Masuk & Geser):**
  - *Masuk Cepat (`f71–f79`):* `X = -480px` (atau luar frame kiri) → `X = +40px` (settle area tengah-kiri).
  - *Duplikat Box Stagger:* Offset antar-baris `2–3 frames` (baris kedua `"IT"` tertinggal `2f` dan offset `Y = +95px`).
  - *Whip Exit ke `"FAST"` (`f91–f97`):* Percepatan ekstrem ke kiri/kanan sejauh `±650px`.
- **Directional Blur:**
  - *Direction:* Horizontal (`0°` vektor X / `90°` di panel AE).
  - *Blur Length:* `0px` (saat diam) → `45px` (puncak velocity pada `f73–f76` dan `f93–f96`) → `0px` (saat berhenti).
- **Shutter Settings:** *Shutter Angle:* `180°`, *Shutter Phase:* `-90°`.
- **Keyframe Bezier Curve:** `cubic-bezier(0.22, 1, 0.36, 1)` untuk fase masuk (*snappy deceleration*), dan `cubic-bezier(0.70, 0, 0.84, 0)` untuk fase keluar menuju frame `97`.

#### Implementasi Lintas Engine
- **EffectCraft (CPU-Safe Mode):**
  - Kelompokkan kotak ungu dan teks ke dalam *Precomp / Group Node* `KineticBoxGroup`, duplikat 2–3 instance dengan `position.x` dan `position.y` berbeda (`stagger: 2f`).
  - Daripada menyalakan *multi-sample temporal motion blur* (16–32 samples per pixel yang berat di CPU), gunakan `DirectionalBlur { angle: 0.0, length: animated(0 -> 45 -> 0) }` yang dieksekusi dalam 1 pass konvolusi 1D. Ini meniru *180° shutter streak* dengan biaya CPU sangat rendah.
- **Adobe After Effects:**
  - Susun *Shape Layer* persegi panjang ungu + *Text Layer* putih, parent keduanya ke `Null_Box_1` (lalu duplikasi untuk baris ke-2 dan ke-3).
  - Aktifkan sakelar **Motion Blur** pada layer & komposisi; atur di `Composition Settings > Advanced > Shutter Angle: 180°, Shutter Phase: -90°`.
  - Tambahkan *Adjustment Layer* di atas grup dengan `Effect > Blur & Sharpen > Directional Blur`: set `Direction: 90°` (horizontal), keyframe `Blur Length`: `0` (`f71`) → `45` (`f74`) → `0` (`f80`), lalu naik lagi ke `45` (`f95`) sebelum hard cut di `f97`.

---

### Effect Recipe 3: Psychedelic Wave Warp + RGB Chromatic Aberration + Rotating Sunburst

- **Kategori:** Distortion + Color/Channel Shift + Procedural Background
- **Lokasi Frame (@ 30fps):** `Frame 97 – 110` (`00:03.23 – 00:03.67`, durasi `13 frames`)
- **Target Layer:** Cutout kepala/bahu Windah + teks pink `"FAST"` di atas latar radial sunburst hitam-putih.
- **Status Verifikasi:** *Verified* (terlihat sangat jelas pada `frame_03.50s.png`: 18 garis radial hitam-putih berpusat di tengah, cutout wajah Windah terdistorsi gelombang vertikal/horizontal kuat, teks pink `"FAST"` di dahi, dan separasi RGB merah/hijau/biru yang ekstrem di seluruh tepi cutout dan garis sunburst).

#### Effect Stack Order (URUTAN MUTLAK — Dari Bawah ke Atas Komposisi)
1. **Layer 1 (Background) — 18-Ray Venetian/Radial Sunburst (B&W):**
   - Pola 18 sinar radial bergantian hitam-putih (pusat tepat di tengah frame), berotasi `+45°` secara kontinu dari `f97` ke `f110`.
2. **Layer 2 (Midground Precomp) — `Precomp_Windah_FAST`:**
   - Di dalam precomp: Cutout Windah (bawah) + Teks tebal pink `"FAST"` melengkung/miring di atas kepala (atas).
3. **Effect Stack pada Adjustment Layer / Precomp Gabungan (Diproses Top-to-Bottom):**
   - **Urutan 3 — Turbulent Displace / Wave Warp:** *WAJIB sebelum RGB Shift!* Mengubah geometri cutout, teks `"FAST"`, dan pinggiran menjadi bergelombang psikedelik. (Catatan visual: di `frame_03.50s.png`, sunburst juga ikut sedikit terimbas chromatic fringe, artinya *Adjustment Layer* RGB Shift berada di paling atas mencakup background+foreground, sementara *Wave Warp* dominan kuat di Layer 2).
   - **Urutan 4 (Paling Atas) — RGB Channel Shift / Chromatic Aberration:** Memisahkan kanal Merah (`R`), Hijau (`G`), dan Biru (`B`) setelah objek terdistorsi, sehingga tepi gelombang memancarkan fringe kuning-merah-cyan-hijau yang tajam.

#### Parameter & Keyframe Exact
- **Sunburst Background:**
  - *Ray Count:* `18 rays` (18 sektor putih + 18 sektor hitam, atau 18 siklus penuh `360° / 18 = 20°` per pasang).
  - *Rotation:* `0°` (`f97`) → `+45°` (`f110`), linear/konstan.
- **Turbulent Displace / Wave Warp (pada Cutout + `"FAST"`):**
  - *Amount / Wave Height:* `65` (puncak distorsi di `f100–f107`, bisa masuk `0 -> 65 -> 20`).
  - *Size / Wave Width:* `40`.
  - *Evolution:* `0°` (`f97`) → `180°` (`f110`) untuk riak gelombang cepat.
- **RGB Channel Shift / Chromatic Aberration (Top Pass):**
  - *Red Channel Offset:* `X = +12px`, `Y = 0px`.
  - *Blue Channel Offset:* `X = -12px`, `Y = 0px`.
  - *Green Channel Offset:* `X = 0px`, `Y = +8px`.
- **Keyframe Bezier Curve:** `linear` untuk `Sunburst Rotation` dan `Evolution`; `cubic-bezier(0.22, 1, 0.36, 1)` untuk *scale pop* cutout saat masuk di `f97`.

#### Implementasi Lintas Engine
- **EffectCraft (CPU-Safe Mode):**
  - **Layer 1:** Gunakan *SVG/Procedural Polar Stripes* (18 sinar) atau PNG pre-rendered 18-ray sunburst berukuran `1.5x` kanvas agar tidak terpotong saat rotasi `0° -> +45°`.
  - **Layer 2:** Bungkus Cutout + Teks `"FAST"` dalam satu grup, terapkan `WaveWarp / TurbulentDisplace { amount: 65.0, size: 40.0, evolution: 0..180 }`.
  - **Layer 3 (Top FX):** Terapkan `ChromaticAberration / ChannelShift { red: [+12, 0], green: [0, +8], blue: [-12, 0] }`. Karena `ChannelShift` CPU hanya berupa *3x array index offset* tanpa blur tambahan, performanya sangat ringan di CPU.
- **Adobe After Effects:**
  - **Sunburst Layer:** Buat Solid putih → terapkan `Effect > Generate > Venetian Blinds` (`Transition Completion: 50%`, `Width: ~40`, `Direction: 0°`) → diikuti `Effect > Distort > Polar Coordinates` (`Interpolation: 100%`, `Type of Conversion: Rect to Polar`). Animasi `Transform > Rotation` dari `0°` (`f97`) ke `+45°` (`f110`). *(Alternatif: Shape Layer Star 18-points/Repeater radial).*
  - **Precomp Cutout + `"FAST"`:** Terapkan `Effect > Distort > Turbulent Displace` (`Displacement: Turbulent`, `Amount: 65`, `Size: 40`, `Complexity: 1–2`, keyframe `Evolution: 0x +0° -> 0x +180°`).
  - **Adjustment Layer Teratas (`RGB_Split`):** Terapkan 3x `Effect > Channel > Shift Channels` (atau plugin `VR Chromatic Aberration` / `Transform` per kanal dengan mode `Add` pada 3 duplikat precomp):
    - *Red Pass:* `Transform` offset `[+12, 0]` (ambil R saja, G/B Off).
    - *Green Pass:* `Transform` offset `[0, +8]` (ambil G saja, R/B Off).
    - *Blue Pass:* `Transform` offset `[-12, 0]` (ambil B saja, R/G Off), komposit dengan `Add`.

---

### Effect Recipe 4: 2.5D Instagram Card Perspective Pan & 3D Red Heart Pop

- **Kategori:** 2.5D Camera / Spatial Card + Transition Blur + Pop Icon
- **Lokasi Frame (@ 30fps):** `Frame 110 – 150` (`00:03.67 – 00:05.00`, durasi `40 frames`)
- **Target Layer:** Kartu mock-up UI Instagram (`"I hit it slow"`) dengan foto Windah berbaju oranye, bar ikon (comment, paper plane, bookmark), teks `"liked by ... and 67,020 others"`, serta ikon **3D Red Heart** yang memantul di sudut kiri bawah kartu.
- **Status Verifikasi:** *Verified* (kartu IG miring 2.5D beserta footer dan jumlah likes `67,020 others` terlihat pada `frame_04.20s.png`; close-up pan ke area footer & ikon hati merah dengan motion blur terlihat jelas pada `frame_04.80s.png`).

#### Effect Stack Order (Bottom-to-Top Layer + Effects)
1. **Layer 1 — Clean Off-White Canvas Background:** Putih pudar (`#F4F4F0`) untuk memberi kontras kartu.
2. **Layer 2 — 3D Precomp `IG_Post_Card` (Switch 3D Aktif):**
   - Berisi: Frame kartu putih + Drop Shadow lembut + Foto/Clip Windah + UI Icons + Caption `"liked by bocilkem... and 67,020 others"`.
   - *Effect 2A (Transisi Masuk `f110–f116`):* **Radial Zoom Blur** singkat untuk menyambung cut dari scene psikedelik `"FAST"`.
3. **Layer 3 — 3D Red Heart Icon (`Heart_Pop`):**
   - Berada di `Z` sedikit lebih depan dari kartu (`Z = -15px`) pada area ikon hati kiri bawah agar memunculkan kedalaman 2.5D saat kamera melakukan panning.
4. **Layer 4 — Camera / Adjustment Motion Blur Pass:**
   - **Directional Blur** sinkron dengan pergerakan pan kamera horizontal ke kanan/bawah menuju footer kartu (`f132–f148`).

#### Parameter & Keyframe Exact
- **Transisi Masuk (`f110–f116`):**
  - *Radial Blur (Zoom):* `Amount: 45` (`f110`) → `0` (`f116`).
- **Orientasi 3D Kartu (`IG_Post_Card`):**
  - *X Rotation:* `+12°` (condong ke belakang/atas).
  - *Y Rotation:* `-8°` (menghadap sedikit ke kanan-depan).
  - *Drop Shadow:* `Opacity: 28%`, `Distance: 18px`, `Softness: 32px`.
- **Camera X-Pan & Zoom (`f116–f150`):**
  - *Camera/Anchor X-Pan:* `X = 120` → `X = 380` (bergeser menyusuri lebar kartu dan mendekat ke pojok kiri-bawah footer pada `f134–f150` seperti terlihat pada `frame_04.80s.png`).
  - *Directional Blur saat Pan:* `Length: 0px -> 22px -> 0px` sejajar vektor pan kamera.
- **3D Red Heart Pop (`f130–f145`):**
  - *Scale:* `0%` (`f130`) → `125%` (`f136`) → `100%` (`f142`).
  - *Color:* Merah cerah (`#FF2A4B` / `#ED4956`) dengan highlight/bevel tipis.
- **Keyframe Bezier Curve:** `cubic-bezier(0.22, 1, 0.36, 1)` pada Camera X-Pan (`X=120 -> 380`); `cubic-bezier(0.34, 1.56, 0.64, 1)` pada Red Heart Pop.

#### Implementasi Lintas Engine
- **EffectCraft (CPU-Safe Mode):**
  - Gunakan *2.5D Perspective Transform / Homography Matrix* pada `IG_Post_Card` (`rot_x: +12deg`, `rot_y: -8deg`) daripada *ray-traced 3D camera* untuk menjaga beban CPU tetap rendah.
  - Animasi pan kamera cukup menggerakkan `camera_offset_x: 120 -> 380` dengan kurva `cubic_bezier(0.22, 1, 0.36, 1)` + `DirectionalBlur` dinamis saat turunan kecepatan (velocity) melewati threshold.
  - Untuk transisi masuk `f110–f116`, gunakan `RadialBlur { mode: "zoom", amount: 45 -> 0 }` pada draft `--resolution half` agar tidak lambat.
- **Adobe After Effects:**
  - Masukkan seluruh elemen UI IG ke dalam precomp `IG_Card`, aktifkan **3D Layer (ikon kubus)**, lalu set `X Rotation = +12°`, `Y Rotation = -8°`.
  - Tambahkan `Layer > New > Camera` (35mm atau 50mm) dan `Null_Cam_Ctrl`. Animasi `Position X` dari `120` ke `380` (serta sedikit push-in Z untuk framing footer di `frame_04.80s.png`) menggunakan *Graph Editor* (`Outgoing Influence ~25%`, `Incoming Influence ~78%`).
  - Terapkan `Effect > Blur & Sharpen > CC Radial Blur` (`Type: Zoom`, `Amount: 45 -> 0`) di 6 frame awal (`f110–f116`), serta `Drop Shadow` lembut pada layer kartu.

---

### Effect Recipe 5: Monochrome 12-Ray Starburst Luma Matte Wipe

- **Kategori:** Matte / Mask Transition (Geometric Wipe)
- **Lokasi Frame (@ 30fps):** `Frame 160 – 172` (`00:05.33 – 00:05.73`, durasi `12 frames`)
- **Target Layer:** Transition Matte penuh layar antara segmen Instagram Card menuju segmen `"GO / BOCIL KEMATIAN"`.
- **Status Verifikasi:** *Verified* (terlihat jelas pada `frame_06.20s.png`: starburst monokrom 12-ray putih tajam memancar dari titik pusat di atas latar hitam pekat dengan sedikit *motion blur* radial pada ujung-ujung sinarnya).

#### Effect Stack Order (Bottom-to-Top Layer + Effects)
1. **Layer 1 (Incoming Scene / Underlay) — Scene 6 (`"GO / BOCIL KEMATIAN"`):** Menunggu di bawah matte.
2. **Layer 2 (Matte Source — `Starburst_Luma_Matte`):**
   - Solid hitam `#000000` di bawah Shape Layer Star 12-point putih `#FFFFFF` (berpusat di `[center_x, center_y]`).
   - *Effect 2A:* **Radial / Motion Blur** tipis (atau *CC Radial Fast Blur* `Amount: 10–15`) agar tepi sinar tampak dinamis seperti sapuan kuas/cahaya cepat (sesuai tampilan di `frame_06.20s.png`).
3. **Layer 3 (Track Matte Target):** Scene berikutnya menggunakan `Starburst_Luma_Matte` sebagai **Luma Matte** (Putih = Terlihat, Hitam = Transparan).

#### Parameter & Keyframe Exact
- **Geometri Starburst:** `12 points` (12 sinar putih simetris dari pusat dengan *Inner Radius* sangat kecil `~2–5%` sehingga membentuk jarum/segitiga tajam di titik tengah).
- **Scale Expansion:**
  - `f160`: `0%` (tertutup hitam penuh)
  - `f166` (midpoint ~`06.20s`): `~115%` (sinar putih memanjang menyentuh tepi kanvas, menyisakan sektor hitam di antaranya)
  - `f172`: `280%` (menutup/membuka seluruh kanvas hingga solid putih, transisi selesai 100% — *catatan:* `Inner Radius` atau *Stroke/Radius expansion* ikut melebar di 3 frame terakhir `f169–f172` agar celah hitam antar-sinar tertutup penuh).
- **Keyframe Bezier Curve:** `cubic-bezier(0.22, 1, 0.36, 1)` atau *Exponential Scale Out* agar ledakan pembukaan terasa eksplosif di awal dan menutup cepat.

#### Implementasi Lintas Engine
- **EffectCraft (CPU-Safe Mode):**
  - Gunakan node `PolygonStar { points: 12, inner_radius: animated(2 -> 180), outer_radius: animated(0 -> 280%) }` berwarna `#FFFFFF` di atas latar `#000000`, lalu hubungkan ke `LumaMatte` node.
  - **Optimasi CPU:** Hindari `Polar Coordinates` per-frame pada resolusi penuh bila node vektor `PolygonStar` tersedia; rasterisasi masker vektor 12-sudut hanya memakan waktu sub-milidetik per frame di CPU.
- **Adobe After Effects:**
  - **Metode 1 (Vector Star — Paling Presisi & Ringan):** Buat *Shape Layer* `Polystar` (`Type: Star`, `Points: 12`, `Inner Radius: 5px`, `Outer Radius: 300px`). Animasi `Transform > Scale`: `0%` (`f160`) → `280%` (`f172`), serta animasi `Inner Radius`: `5px` (`f166`) → `400px` (`f172`) agar area hitam benar-benar terhapus bersih di frame 172. Tambahkan `Effect > Blur & Sharpen > CC Radial Fast Blur` (`Amount: 12`).
  - **Metode 2 (Polar Coordinates):** Buat Solid hitam + 12 garis vertikal putih (`Venetian Blinds`), animasi `Transition Completion` `100% -> 0%`, lalu terapkan `Effect > Distort > Polar Coordinates` (`Interpolation: 100%`, `Rect to Polar`).
  - Gunakan precomp tersebut sebagai **Luma Track Matte** untuk menyingkap scene berikutnya.

---

### Effect Recipe 6: Multi-Plane Parallax Album Cover Zoom-Out & Mesh Gradient Background

- **Kategori:** 2.5D Multi-Plane Depth + Generative Mesh Gradient
- **Lokasi Frame (@ 30fps):** `Frame 172 – 234` (`00:05.73 – 00:07.80`, durasi `62 frames`)
- **Target Layer:** Kartu Album Cover `"GO / BOCIL KEMATIAN"` (di `f172–f200` penuh layar lalu zoom-out menjadi kartu miring 3D di atas latar *Mesh Gradient* warna-warni biru/oranye/krem seperti terlihat pada `frame_06.80s.png` dan `frame_07.30s.png`).
- **Status Verifikasi:** *Verified* (cutout bertopi hitam di depan starburst oranye bergerigi terlihat di `frame_06.80s.png`; zoom-out menjadi kartu kotak 3D dengan teks stroke biru `"GO"`, label hitam `"BOCIL KEMATIAN"` di kanan bawah, drop shadow, dan latar mesh blur oranye-biru terlihat jelas di `frame_07.30s.png`).

#### Effect Stack Order (Dua Tingkat Komposisi)

**A. Di Dalam Precomp `Album_Cover_Card` (Z-Space Multi-Plane):**
1. **Card Canvas Background (`Z = +80`):** Solid putih-krem (`#F5F4EE`).
2. **Orange Jagged Sunburst (`Z = +50`):** Starburst oranye (`#FF9E1B`, ~40–48 sinar runcing tak beraturan) di belakang subjek.
3. **Windah Cap Cutout (`Z = 0`):** Cutout Windah bertopi hitam dan jaket olive/abu-abu, bertindak sebagai bidang fokus utama (`0` depth).
4. **Hollow `"GO"` Typography (`Z = -30`):** Huruf tebal `"GO"` hanya berupa *Stroke* biru elektrik (`#1D6FE8`, tanpa Fill, ketebalan stroke `~14px`) sehingga tubuh Windah memotong/tampak di dalam rongga huruf `"O"` dan `"G"`.
5. **Parental-Advisory Style Badge (`Z = -35`):** Kotak label hitam kecil `"BOCIL KEMATIAN"` di pojok kanan bawah kartu.

**B. Di Master Comp (3D Card + Mesh Background):**
1. **Layer 1 (Bottom) — Animated Mesh Gradient Background:**
   - Solid/Shape beberapa blob warna (4-Color Gradient: Oranye `#FF9E1B`, Biru `#3B82F6`, Merah-Coral `#F27A6E`, Krem `#F3EFE6`) → diterapkan **Gaussian Blur (`Radius: 120px`, *Repeat Edge Pixels: On*)** untuk menghasilkan efek *frosted mesh gradient* yang sangat lembut.
2. **Layer 2 (Top) — `Album_Cover_Card` (3D Layer Aktif + Collapse Transformations):**
   - *Effect 2A:* **Drop Shadow** (`Color: #000000`, `Opacity: 30%`, `Distance: 20px`, `Softness: 45px`).

#### Parameter & Keyframe Exact
- **Z-Space Separation (dalam Precomp):**
  - Orange Sunburst: `Z = +50px`
  - Windah Cutout: `Z = 0px`
  - Hollow `"GO"` Stroke: `Z = -30px`
  - *(Parallax aktif saat kamera/kartu berotasi; di AE wajib mengaktifkan ikon **Collapse Transformations / Continuously Rasterize** pada layer precomp di Master Comp).*
- **3D Card Zoom-Out & Rotation (`f185–f210`, lalu hold/drift hingga `f234`):**
  - *Scale:* `105%` (full frame saat `f172–f185`) → `62%` (ukuran kartu album pada `f205–f234`).
  - *Rotation Y:* `0°` → `-15°` (sisi kanan menjauh, sisi kiri mendekat).
  - *Rotation X:* `0°` → `+8°` (bagian atas agak miring ke belakang).
- **Mesh Background:**
  - *4-Color Gradient* + *Gaussian Blur Radius:* `120px` (dengan rotasi/pergeseran posisi blob pelan sepanjang 62 frames).
- **Keyframe Bezier Curve:** `cubic-bezier(0.22, 1, 0.36, 1)` untuk transformasi Zoom-Out dan Rotasi `Y=-15°, X=+8°`.

#### Implementasi Lintas Engine
- **EffectCraft (CPU-Safe Mode):**
  - **KRITIS untuk CPU-Safe:** `GaussianBlur` dengan `Radius: 120px` secara real-time di setiap frame sangat mahal bagi CPU (`O(r)` per pixel atau multi-pass mipmap). **Wajib pre-bake** `4-Color Gradient + Gaussian Blur 120px` menjadi 1 file gambar PNG/JPG resolusi `480x480` atau `540x540` sekali saja, lalu hanya meng-animasikan `Rotation / Scale` gambar pre-baked tersebut! Ini menghemat ~80% beban CPU tanpa mengurangi kualitas visual.
  - Untuk kartu 3D (`Z=+50, 0, -30`), gunakan proyeksi 2.5D dengan menggeser posisi X/Y layer dalam kartu sebanding dengan `Z * sin(rotY)` saat kartu miring ke `Y=-15°, X=+8°`, lalu bungkus menjadi kartu kotak dengan *Drop Shadow*.
- **Adobe After Effects:**
  - Buat `Precomp_Album_Card`: aktifkan **3D Layer** pada Sunburst (`Z=+50`), Cutout (`Z=0`), dan `"GO"` (`Z=-30`).
  - Tarik `Precomp_Album_Card` ke Master Comp, aktifkan **3D Layer** AND **Collapse Transformations (ikon matahari)** agar kedalaman Z-space di dalam precomp ikut bereaksi saat kartu dirotasi ke `Y Rotation: -15°`, `X Rotation: +8°` dan skala turun ke `~62%`.
  - Di background, buat Solid → `Effect > Generate > 4-Color Gradient` → `Effect > Blur & Sharpen > Gaussian Blur` (`Blurriness: 120`, centang **Repeat Edge Pixels**).

---

### Effect Recipe 7: Opacity-Driven Lyric Reveal & Extreme Horizontal Whip-Streak

- **Kategori:** Text Animator + Glow + Extreme Whip Transition
- **Lokasi Frame (@ 30fps):** `Frame 234 – 321` (`00:07.80 – 00:10.70`, durasi `87 frames`)
- **Target Layer:** Teks lirik bersih (`"you okay,"`, dll.) di atas kelanjutan latar *Mesh Gradient* warna-warni (terlihat pada `frame_09.50s.png`, termasuk lapisan teks sebelumnya yang memudar lembut di belakang).
- **Status Verifikasi:** *Verified* (teks putih `"you okay,"` dengan pendaran cahaya halus di atas mesh gradient oranye/biru/pink serta bayangan teks transisi sebelumnya terlihat di `frame_09.50s.png`; parameter spesifik Glow dan Whip Blur `140px` *Inferred* terukur dari panjang streak).

#### Effect Stack Order (Bottom-to-Top Layer + Effects)
1. **Layer 1 (Background) — Continuing Mesh Gradient + Dust Bokeh:** Melanjutkan latar dari Recipe 6 dengan pergerakan warna lambat.
2. **Layer 2 (Previous Lyric Ghost Layer) — Faded Echo:** Lapisan lirik sebelumnya turun opasitas ke `15–25%` dan mengalami blur halus saat lirik baru masuk.
3. **Layer 3 (Active Lyric) — Text Layer (`"you okay,"`):**
   - *Text Animator:* Per-Word Opacity reveal.
   - *Effect 3A:* **Soft Glow** (`Threshold: 70%`, `Radius: 35px`, `Intensity: 0.6–0.8`).
   - *Effect 3B (Exit `f313–f321`):* **Directional Blur** ekstrem arah **Horizontal** (`Blur Length: 140px`) + pergeseran posisi X cepat untuk *whip exit* menuju scene 3-Phone Collage.

#### Parameter & Keyframe Exact
- **Per-Word Opacity Reveal:**
  - *Opacity Animator:* `35%` (unrevealed/pending word) → `100%` (active word on-beat), durasi transisi per kata `4–6 frames`.
  - *Scale/Y Micro-nudge (opsional halus):* `Y +6px -> 0px`.
- **Soft Glow:**
  - *Glow Threshold:* `70%`
  - *Glow Radius:* `35px`
  - *Glow Intensity:* `0.7`
- **Extreme Horizontal Whip-Streak (`f313–f321`, 8 frames terakhir):**
  - *Directional Blur Angle:* **Horizontal** (`90°` di Adobe After Effects / `0°` vektor X di EffectCraft).
  - *Blur Length:* `0px` (`f313`) → `140px` (`f319–f321`).
  - *Position X Exit:* `Center` (`f313`) → `Center - 850px` (`f321`).
- **Keyframe Bezier Curve:** `cubic-bezier(0.22, 1, 0.36, 1)` untuk reveal kata; `cubic-bezier(0.70, 0, 0.84, 0)` untuk whip exit akselerasi eksponensial.

#### Implementasi Lintas Engine
- **EffectCraft (CPU-Safe Mode):**
  - Pecah kalimat lirik per kata (*word tokens*) dengan stagger timing sesuai beat onset, animasikan `opacity: 0.35 -> 1.0`.
  - Untuk *Glow*, gunakan `Bloom/Glow { threshold: 0.70, radius: 35.0, intensity: 0.7 }` (hanya diterapkan pada *bounding box* teks, bukan seluruh frame, agar CPU hanya memproses area kecil!).
  - Pada 8 frame akhir (`f313–f321`), aktifkan `DirectionalBlur { angle: 0.0 (horizontal), length: 0..140.0 }` bersamaan dengan translasi X cepat.
- **Adobe After Effects:**
  - Tambahkan `Text > Animate > Opacity`, atur nilai `Opacity: 35%`. Di bawah `Range Selector > Advanced`, ubah `Based On` menjadi **Words**, dan animasikan `Start: 0% -> 100%` mengikuti ketukan kata.
  - Terapkan `Effect > Stylize > Glow`: `Glow Threshold: 70%`, `Glow Radius: 35`, `Glow Intensity: 0.7`, `Composite Original: On Top`.
  - Tambahkan *Adjustment Layer* khusus whip di `f313–f321` dengan `Effect > Blur & Sharpen > Directional Blur` (`Direction: 90°` = horizontal, keyframe `Blur Length: 0 -> 140`) + `Transform > Position X` keluar layar.

---

### Effect Recipe 8: 3-Phone Collage Grid Shatter / Mosaic Slice Displacement

- **Kategori:** Spatial Collage + Displacement / Slice Masking + Whip Zoom
- **Lokasi Frame (@ 30fps):** `Frame 321 – 358` (`00:10.70 – 00:11.93`, durasi `37 frames`)
- **Target Layer:** Kolase 3 mockup smartphone berbingkai tipis yang tumpang-tindih di atas latar putih pudar + badge merah `"GOT THE"` (`"GOT THE BIG POINTERS"`).
- **Status Verifikasi:** *Verified* (3 frame smartphone bertumpuk dengan klip berbeda di tiap layar serta badge merah bergerak dengan motion blur di atasnya terlihat jelas pada `frame_11.30s.png`; parameter grid 12-blok `±25px` selama `7 frames` merupakan resep transisi shatter/slice sebelum zoom masuk ke HP tengah).

#### Effect Stack Order (Bottom-to-Top Layer + Effects)
1. **Layer 1 (Background) — Off-White Minimalist Canvas:** Warna `#F2F1EC` dengan sedikit vignette tepi.
2. **Layer 2 (Left & Right Flanking Phones) — `Phone_Left` & `Phone_Right`:**
   - Smartphone kiri (skala lebih kecil, `Z = +40`, rotasi sedikit ke kiri) dan kanan (`Z = +20`, rotasi sedikit ke kanan) dengan *Drop Shadow*.
3. **Layer 3 (Center Focal Phone) — `Phone_Center`:**
   - Berada di depan (`Z = 0`), berisi klip ekspresi kaget Windah ber-headset biru, menjadi target *whip-zoom* di akhir segmen.
4. **Layer 4 (Kinetic Badge) — `"GOT THE"` Red Plate:**
   - Kotak merah `#E62E2D` miring ringan di atas kolase HP dengan teks putih + *Directional Blur* horizontal saat melintas.
5. **Layer 5 (Adjustment / Shatter Pass `f321–f328` atau `f348–f355`) — Mosaic Slice / Grid Displacement:**
   - Menggeser 12 blok persegi panjang (*3x4* atau *4x3* rectangular grid slices) sebesar `±25px X/Y` selama 7 frames untuk efek *shatter/glitch slice* sebelum melakukan whip-zoom masuk ke layar HP tengah.

#### Parameter & Keyframe Exact
- **3-Phone Layout:**
  - *Phone Left:* Scale `~65%`, X offset `-85px`, Rotation `-4°`, Drop Shadow halus.
  - *Phone Center:* Scale `~95%`, X offset `0px`, Rotation `+2°` (tegak fokus).
  - *Phone Right:* Scale `~85%`, X offset `+105px`, Rotation `+6°`.
- **Grid Shatter / Mosaic Slice Displacement (`7 frames`):**
  - *Grid Subdivision:* `12 rectangular blocks` (`4 kolom x 3 baris` atau `3 kolom x 4 baris`).
  - *Displacement Offset:* Acak/bergantian antara `-25px` hingga `+25px` pada sumbu `X` dan `Y` selama 7 frames (`f321–f328` saat masuk atau `f345–f352` sebelum zoom), lalu kembali ke `0px` (atau langsung tersapu whip-zoom).
- **Whip-Zoom ke Center Phone (`f350–f358`):**
  - *Scale:* `100%` (`f350`) → `320%` (`f358`, layar HP tengah memenuhi frame penuh).
  - *Radial/Directional Blur:* `0 -> 35px` di puncak zoom.
- **Keyframe Bezier Curve:** `linear` / `step` per-2-frame untuk *Grid Slice Displacement*; `cubic-bezier(0.70, 0, 0.84, 0)` (akselerasi tajam) untuk *Whip-Zoom*.

#### Implementasi Lintas Engine
- **EffectCraft (CPU-Safe Mode):**
  - Buat **Displacement Map Texture** statis berukuran kecil (grid `4x3 = 12` kotak abu-abu dengan tingkat kecerahan berbeda antara `25%` dan `75%` untuk nilai X dan Y), lalu hubungkan ke node `DisplacementMap { scale_x: animated(25 -> 0), scale_y: animated(25 -> 0) }` selama 7 frames. Ini jauh lebih ringan bagi CPU daripada menduplikasi 12 layer video terpisah dengan 12 mask!
  - Untuk whip-zoom akhir, animasikan `camera_scale: 1.0 -> 3.2` menuju titik anchor `Phone_Center`.
- **Adobe After Effects:**
  - **Metode Displacement Map (Paling Efisien):** Buat komposisi `Map_Grid_12`: buat grid `4x3` kotak warna acak di kanal Red (untuk geser X) dan Green (untuk geser Y) menggunakan `Mosaic` (`Horizontal Blocks: 4, Vertical Blocks: 3`) di atas `Noise` / `Fractal Noise` (`Block` type). Pada Master Adjustment Layer, terapkan `Effect > Distort > Displacement Map`: arahkan ke `Map_Grid_12`, keyframe `Max Horizontal Displacement: 25 -> 0` dan `Max Vertical Displacement: 25 -> 0` dalam 7 frames.
  - **Metode Slice Masking (Alternatif Presisi):** Duplikasi precomp 3-Phone menjadi beberapa strip/blok dengan *Rectangular Mask*, geser posisi X/Y tiap blok `±25px`, lalu animasikan kembali ke `[0,0]`.
  - Untuk whip-zoom ke HP tengah (`f350–f358`), parent ketiga HP ke `Null_Zoom` dengan Anchor Point tepat di wajah pada `Phone_Center`, animasi `Scale: 100% -> 320%` dengan *Motion Blur* aktif.

---

### Effect Recipe 9: Monochrome B&W High-Contrast Grade & 3D Extruded Text Slam

- **Kategori:** Color Grading + 2.5D Plate Flip + 3D Extruded Typography + Camera Shake
- **Lokasi Frame (@ 30fps):** `Frame 391 – 453` (`00:13.03 – 00:15.10`, durasi `62 frames`)
- **Target Layer:** Potret Windah hitam-putih kontras tinggi (`"THESE GUYS MAD / I GOT ALL THE DOUGH"`), watermark latar pudar (`"DONASI"`, `"BOCIL"`, `"BASUDARA"`), pelat label hitam miring (`"I GOT"`, `"ALL"`), serta teks besar 3D `"DOUGH"` yang menghantam masuk dari bawah.
- **Status Verifikasi:** *Verified* (potret B&W kontras tinggi dengan vignette putih bawah, tag watermark pudar, dan pelat hitam miring `"I GOT"` / `"ALL"` terlihat di `frame_14.30s.png`; teks tebal putih `"DOUGH"` berbayang 3D/drop-shadow di bagian bawah layar terlihat jelas di `frame_14.80s.png`).

#### Effect Stack Order (Bottom-to-Top Layer + Effects)
1. **Layer 1 (Subject Footage) — Windah Portrait:**
   - *Effect 1A:* **Tint / Black & White** (`Amount: 100%` desaturasi, bobot Red/Yellow sedikit dinaikkan agar kulit wajah tetap terang bersih).
   - *Effect 1B:* **Curves (S-Curve High Contrast)** — menurunkan shadow (`input 64 -> output 42`) dan mengangkat highlight (`input 192 -> output 222`) untuk karakter editorial monokrom tajam.
2. **Layer 2 (Fade & Watermark Layer):**
   - Gradient mask putih (`#ECECE8`) dari bawah layar ke tengah (`Mask Feather ~140px`) + lapisan teks watermark abu-abu pudar (`"DONASI"`, `"BOCIL"`, `"BASUDARA"`, opacity `15–25%`, miring acak).
3. **Layer 3 (2.5D Flipping Black Label Plates):**
   - Kotak hitam pekat (`#141414`) dengan teks putih italic tebal (`"I GOT"`, `"ALL"`), miring (`Skew/Rotation -6°`), masuk dengan animasi flip `X Rotation: -90° -> 0°`.
4. **Layer 4 (Top Hero) — 3D Extruded Text `"DOUGH"`:**
   - Teks putih kapital tebal dengan **3D Bevel / Extrude Depth `12px`** (bayangan ekstrusi abu-abu gelap `#555555` / `#888888` di bawah/belakang huruf agar terpisah jelas dari vignette putih).
   - Menghantam masuk dari `Y = +120px` (bawah) ke posisi target dengan overshoot mikro dan memicu **Camera Shake** pada seluruh komposisi saat titik tumbukan.

#### Parameter & Keyframe Exact
- **Monochrome Grade:**
  - *Saturation:* `-100%` (`Tint` / `Black & White`), *Curves:* S-curve kontras tinggi (`Midtone contrast +25%`).
- **2.5D Black Label Plates (`"I GOT"`, `"ALL"`):**
  - *3D X Rotation Flip:* `-90°` → `+8°` (overshoot) → `0°` (settle dalam `8–10 frames`, stagger `3 frames` antara `"I GOT"` dan `"ALL"`).
  - *2D Tilt/Skew:* `-5°` hingga `-8°` (memberi kesan dinamis seperti stiker/potongan majalah).
- **3D Text `"DOUGH"` Slam (`f435–f453`, terlihat penuh di `~14.80s`):**
  - *Extrude Depth:* `12px` (arah belakang-bawah).
  - *Bevel Depth:* `2–3px` (halus pada tepi depan).
  - *Position Y Slam:* `Target_Y + 120px` → `Target_Y` (dalam `5–6 frames`, sangat cepat).
  - *Camera Shake (on-impact `f440–f450`):* Amplitudo awal `±14px` Y / `±8px` X, frekuensi `~22 Hz`, meluruh (*decay*) ke `0px` dalam `10 frames`.
- **Keyframe Bezier Curve:** `cubic-bezier(0.34, 1.56, 0.64, 1)` untuk flip 2.5D label plates; `cubic-bezier(0.16, 1, 0.30, 1)` (*hard slam*) untuk `"DOUGH"` + sinusoidal decay untuk *Camera Shake*.

#### Implementasi Lintas Engine
- **EffectCraft (CPU-Safe Mode):**
  - **Color Grade:** Gunakan `ColorMatrix / Desaturate` + `CurvesLUT` (1D lookup table sangat cepat di CPU).
  - **3D Extrude `12px` CPU-Safe:** Jangan menyalakan *3D Ray-traced Mesh Extrusion* penuh jika berat di CPU. Simulasikan ekstrusi `12px` dengan **Stacked Offset Copies** (6–12 salinan teks berwarna `#666666` digeser `1px–2px` per langkah ke arah `(+0.5, +1.0)`) atau shader *Directional Shadow Extrude* 1-pass, lalu taruh teks utama `#FFFFFF` dengan stroke tipis di paling atas. Hasilnya identik dengan ekstrusi `12px` pada `frame_14.80s.png` dan 100% CPU-safe!
  - **Camera Shake:** Bungkus seluruh scene ke *Master Root Transform*, pasang ekspresi/keyframe `position + sin(t * 138) * 14 * exp(-t * 8)` saat frame tumbukan `"DOUGH"`.
- **Adobe After Effects:**
  - **Grade:** Pada footage Windah, pasang `Effect > Color Correction > Black & White` (naikkan *Reds* & *Yellows* ke `+55`) → diikuti `Effect > Color Correction > Curves` (tarik S-curve).
  - **Flipping Plates:** Aktifkan **3D Layer** pada masing-masing grup kotak hitam `"I GOT"` / `"ALL"`, atur Anchor Point di sisi bawah/tengah kotak, animasi `X Rotation: -90° -> +8° -> 0°`.
  - **3D Extrude `"DOUGH"` (Opsi CPU-Safe vs Classic 3D):**
    - *Opsi CPU-Safe (Disarankan untuk laptop):* Terapkan `Effect > Perspective > Bevel Alpha` tipis (`Edge Thickness: 2`) + `Effect > Stylize > CC RepeTile` atau 12 layer duplikat offset `1px` (`+0.5X, +1Y`) dengan `Tint` abu-abu gelap untuk membuat *12px pseudo-extrude* tanpa memindahkan *Renderer* ke *Cinema 4D 3D* (yang berat di CPU/GPU).
    - *Opsi Cinema 4D Renderer:* Ubah `Composition Settings > 3D Renderer > Cinema 4D`, aktifkan 3D Layer pada `"DOUGH"`, lalu di `Geometry Options` atur `Extrusion Depth: 12`, `Bevel Style: Angular`, `Bevel Depth: 2`.
  - **Camera Shake:** Terapkan `Effect > Distort > Transform` pada Adjustment Layer paling atas (aktifkan *Motion Tile* di atasnya dengan `Mirror Edges: On` jika guncangan besar agar tepi frame tidak bocor hitam), lalu pada `Position` tambahkan ekspresi:
    ```javascript
    // Shake 10 frames mulai dari frame tumbukan (mis. t0 = 440/30)
    var t0 = 440 / 30;
    var dt = time - t0;
    if (dt >= 0 && dt < 0.35) {
      var decay = Math.exp(-dt * 10);
      value + [Math.sin(dt * 120) * 8 * decay, Math.cos(dt * 145) * 14 * decay];
    } else {
      value;
    }
    ```

---

## Checklist Quality Control (Verifikasi Implementasi)

- [ ] Seluruh timing keyframe menggunakan basis **30 fps** (`1 frame = 33.33 ms`) sesuai spesifikasi `VID_20261118_152125.mp4`.
- [ ] Urutan efek **Recipe 3** tetap menjaga `Wave Warp / Turbulent Displace` **sebelum** `RGB Channel Shift`.
- [ ] **Recipe 6** menggunakan *Pre-baked Mesh Gradient* (`Gaussian Blur 120px`) pada mode CPU-Safe EffectCraft dan mengaktifkan *Collapse Transformations* pada precomp 3D di After Effects.
- [ ] Render preview dan final EffectCraft berjalan **tanpa `--gpu`** (`effectcraft-cli --project ... render`), dan ekspor FilmCraft menyertakan **`--gpu-rendering off`**.
