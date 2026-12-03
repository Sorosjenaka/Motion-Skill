# Peta Shot & Bedah Frame-by-Frame (`shot-map.md`)

**Skill Referensi:** `reference-windah-collage-kinetic-lyric-edit`  
**ID Video Sumber:** `VID_20261118_152125.mp4`  
**File Edit Inti yang Direkam:** `windah-lyric-edit-v5-PREVIEW-pakai-lagu.mp4` (rasio kanvas **1:1 Square** di atas layar monitor macOS)  
**Overlay Caption Rekaman (Wrapper):** `claude terlalu gila🥹` (berada di luar kanvas edit 1:1 inti)

---

## 1. Spesifikasi Teknis Video Sumber

| Parameter Teknis | Nilai Terukur | Catatan Produksi |
| :--- | :--- | :--- |
| **Nama File Sumber** | `VID_20261118_152125.mp4` | Rekaman layar/kamera vertikal terhadap pemutaran preview di monitor macOS |
| **Resolusi Video Rekaman** | `480 × 848` px (Vertikal 9:16-ish) | Kanvas edit inti di dalam layar adalah **1:1 persegi** (target master rekonstruksi: `1080 × 1080` px) |
| **Frame Rate (CFR)** | `30.00 fps` | `1 frame = 33.33 ms` |
| **Total Frame** | `477 frames` (Indeks `0–477`) | `53 + 2 + 16 + 11 + 15 + 13 + 17 + 23 + 10 + 12 + 26 + 36 + 36 + 51 + 37 + 33 + 29 + 33 + 24 = 477` |
| **Durasi Total** | `15.90 detik` (`00:00.00 – 00:15.90`) | Durasi aktif edit inti (Scene 1–8B, Frames `55–453`) = **398 frame (`13.27 detik`)** |
| **Codec & Color Space** | `H.264 High`, `BT.709` | Standar Rec.709 / sRGB untuk konsistensi kode warna HEX |
| **Audio Stream** | `AAC 44.1 kHz Stereo` | Musik + vokal rap/lirik sebagai jangkar sinkronisasi kinetic typography |

> [!IMPORTANT]
> **Pemisahan Wrapper vs Kanvas Inti:** Saat melakukan rekonstruksi *Faithful Clone*, abaikan frame bezel monitor macOS dan teks wrapper `claude terlalu gila🥹` kecuali jika sengaja ingin meniru format *reaction/screen-preview*. Seluruh koordinat dan komposisi pada dokumen ini membedah **kanvas edit 1:1 persegi** yang aktif penuh mulai **Frame 55 (`00:01.83`) hingga Frame 453 (`00:15.10`)**, didahului **2-frame White Flash Reveal (`Frames 53–54`)**.

---

## 2. Ikhtisar Arsitektur Makro & Pacing Timeline

| ID Shot | Babak (*Act*) | Nama Scene | Rentang Frame | Timecode (`30.00 fps`) | Durasi | Fungsi Naratif & Ritme |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S00** | Act 0 — Pre-Play | Pre-Play Dark Canvas | `0–52` | `00:00.00–00:01.73` | `53 fr` (`1.77s`) | Kanvas gelap (`#0D0D12`) sebelum klik playback |
| **T00_01** | Act 0 — Transisi | White Flash Reveal | `53–54` | `00:01.75–00:01.80` | `2 fr` (`0.07s`) | Kilatan putih 2 frame pembuka ledakan edit |
| **S01** | Act 1 — Opening Hook | `"yeah!"` Radial Aura Reveal | `55–71` | `00:01.83–00:02.36` | `16 fr` (`0.53s`) | Hook pembuka minimalis dengan aura limau |
| **S02A** | Act 2 — Kinetic Impact | `"I HIT"` Cosmic Purple Box | `71–82` | `00:02.36–00:02.73` | `11 fr` (`0.37s`) | Akselerasi awal ke ruang angkasa ungu-magenta |
| **S02B** | Act 2 — Kinetic Impact | `"I HIT IT -> FAST"` Kinetic Box Slide | `82–97` | `00:02.73–00:03.23` | `15 fr` (`0.50s`) | Whip-slide horizontal cepat ke kotak zoom raksasa |
| **S02C** | Act 2 — Kinetic Impact | `"FAST"` Psychedelic Wave Warp Portrait | `97–110` | `00:03.23–00:03.66` | `13 fr` (`0.43s`) | Puncak energi psikedelik + cutout wajah |
| **S03A** | Act 3 — Social Media UI | Instagram Post Card Pull-Out | `110–127` | `00:03.66–00:04.25` | `17 fr` (`0.57s`) | Pembalikan ritme ke kartu UI 2.5D bersih |
| **S03B** | Act 3 — Social Media UI | `"I hit it slow"` 3D Tilted Caption Pan | `127–150` | `00:04.25–00:05.00` | `23 fr` (`0.77s`) | Tilt kamera 3D + pan cepat melintasi caption |
| **S04A** | Act 4 — Minimalist Reset | `"28 29"` Calendar Date Counter | `150–160` | `00:05.00–00:05.33` | `10 fr` (`0.33s`) | Reset mikro tercepat (`333 ms`) pada kanvas putih |
| **S04B** | Act 4 — Minimalist Reset | Monochrome Starburst Luma Wipe | `160–172` | `00:05.33–00:05.73` | `12 fr` (`0.40s`) | Transisi optik 12-sinar putih di atas hitam pekat |
| **S05A** | Act 5 — Collage & Card | Sunburst Cutout Portrait Reveal | `172–198` | `00:05.73–00:06.60` | `26 fr` (`0.87s`) | Reveal potret cutout di atas sunburst oranye 36-titik |
| **S05B** | Act 5 — Collage & Card | `"GO / BOCIL KEMATIAN"` 3D Floating Album Cover | `198–234` | `00:06.60–00:07.80` | `36 fr` (`1.20s`) | Ekspansi tipografi `"GO"` lalu zoom-out ke kartu 3D |
| **S06A** | Act 6 — Lyrical Space | `"Gotta get ready, tonight is my show"` Apple-Music Glow | `234–270` | `00:07.80–00:09.00` | `36 fr` (`1.20s`) | Ruang bernapas lirik ala Apple Music (word highlight) |
| **S06B** | Act 6 — Lyrical Space | `"if you okay,"` Lyric Slide & Whip-Streak Exit | `270–321` | `00:09.00–00:10.70` | `51 fr` (`1.70s`) | Shot terpanjang; hold lirik lalu whip-streak (`00:10.50`) |
| **S07A** | Act 7 — Multi-Phone Collage | `"GOT THE BIG POINTERS"` 3-Phone Collage & Grid Shatter | `321–358` | `00:10.70–00:11.95` | `37 fr` (`1.23s`) | Kolase 3 mockup ponsel + label merah + patahan kisi |
| **S07B** | Act 7 — Multi-Phone Collage | `"RIGHT UNDER YOUR NOSE"` Close-Up Whip Zoom | `358–391` | `00:11.95–00:13.05` | `33 fr` (`1.10s`) | Whip-zoom ke mata kaget ponsel tengah + label slam |
| **S08A** | Act 8 — B&W Climax | `"THESE GUYS MAD"` B&W Suit Cutout & 2.5D Plates | `391–420` | `00:13.05–00:14.00` | `29 fr` (`0.97s`) | Klimaks monokrom kontras tinggi + pelat flip di mata |
| **S08B** | Act 8 — B&W Climax | `"I GOT ALL THE DOUGH"` Bowl Cutout & 3D Text Slam | `420–453` | `00:14.00–00:15.10` | `33 fr` (`1.10s`) | Cutout top-down + watermark `"DONASI"` + slam `"DOUGH"` 3D |
| **S09** | Act 9 — Outro | End Blackout & Live Creator Reaction Outro | `453–477` | `00:15.10–00:15.90` | `24 fr` (`0.80s`) | Blackout penutup (`#08080A`) & reaksi live kreator |

**Metrik Pacing Terukur:**
- **Rata-rata panjang shot aktif (S01–S08B, 16 segmen):** `24.88 frame` (`0.83 detik`).
- **Shot terpendek:** `S04A` (`10 frame` / `333 ms`) — bertindak sebagai *micro-beat punctuation*.
- **Shot terpanjang:** `S06B` (`51 frame` / `1700 ms`) — bertindak sebagai pelepasan ketegangan sebelum ledakan Act 7.

---

## 3. Bedah Shot-by-Shot & Frame-by-Frame

### Scene 0 — Pre-Play Dark Canvas & White Flash Reveal (`Frames 0–54`)

#### `S00`: Pre-Play Dark Canvas
- **Batas Frame & Timecode:** `Frames 0–52` | `00:00.00–00:01.73` | **53 frame** (`1767 ms`)
- **Palet Warna Terukur:** `#0D0D12` (kanvas gelap pre-play), wrapper luar menampilkan teks `#FFFFFF` (`claude terlalu gila🥹`).
- **Komposisi & Layer Stack:**
  - `L1 (Background)`: Kanvas gelap solid `#0D0D12` di dalam area player 1:1 pada monitor macOS.
  - `L2 (Wrapper Context)`: Area rekaman luar dengan caption atas `claude terlalu gila🥹`.
- **Kinematika & Efek:** Statis sebelum klik tombol *play* di monitor. Tidak ada animasi internal pada timeline edit 1:1.

#### `T00_01`: White Flash Reveal (Transisi Pembuka)
- **Batas Frame & Timecode:** `Frames 53–54` | `00:01.75–00:01.80` | **2 frame** (`67 ms`)
- **Referensi Frame:** `frames/frame_01.80s.png` (ujung transisi masuk ke Scene 1)
- **Mekanisme Teknis:** Layar penuh berubah menjadi putih solid (`#FFFFFF`) tepat selama 2 frame untuk menciptakan kontras kejut maksimal dari `#0D0D12` menuju kanvas abu-abu gelap di Scene 1.

---

### Scene 1 — `"yeah!"` Radial Aura Reveal (`Frames 55–71`)
- **Batas Frame & Timecode:** `Frames 55–71` | `00:01.83–00:02.36` | **16 frame** (`533 ms`)
- **Referensi Frame:** `frames/frame_01.80s.png`, `frames/frame_02.20s.png`
- **Palet Warna Terukur:** Background `#4A4A4E` (abu-abu gelap), Cincin Aura `#A8E090` (hijau limau lembut), Teks `#FFFFFF`.
- **Teks di Layar:** `yeah!` (huruf kecil seluruhnya, *bold sans-serif*, rata tengah).
- **Komposisi & Layer Stack:**
  - `L1`: Background solid `#4A4A4E`.
  - `L2`: Cincin aura radial melingkar (`#A8E090`) dengan tepi *soft blur* di pusat kanvas.
  - `L3`: Partikel titik debu (*floating dust dots*) tersebar lembut dengan kedalaman ambient.
  - `L4`: Tipografi `"yeah!"` tepat di *focal point* tengah.
- **Kinematika & Efek:** Masuk dari peluruhan kilatan putih `Frames 53–54`. Teks `"yeah!"` melakukan *center pop* cepat (ekspansi skala dari tengah menuju 100% dalam beberapa frame awal lalu settle). Cincin hijau limau menggunakan *Radial Glow / Gaussian Blur* lembut.
- **Transisi Keluar:** *Hard cut* tepat di Frame 71 ke latar luar angkasa Scene 2A.

---

### Scene 2A — `"I HIT"` Cosmic Purple Box (`Frames 71–82`)
- **Batas Frame & Timecode:** `Frames 71–82` | `00:02.36–00:02.73` | **11 frame** (`367 ms`)
- **Referensi Frame:** `frames/frame_02.50s.png`
- **Palet Warna Terukur:** Background `#0E0B26` (biru dongker luar angkasa), Kotak Teks `#6A1BFF` (ungu elektrik), Bola 3D aksen magenta bercahaya, Teks `#FFFFFF`.
- **Teks di Layar:** `I HIT` (kapital tebal di dalam kotak ungu).
- **Komposisi & Layer Stack:**
  - `L1`: Kanvas biru dongker luar angkasa (`#0E0B26`) + taburan partikel bintang kecil.
  - `L2`: Bola 3D magenta bercahaya (*glowing magenta sphere*) sebagai jangkar kedalaman di kuadran kanan bawah.
  - `L3`: Kotak persegi panjang ungu elektrik (`#6A1BFF`) dengan sudut rotasi terukur **`-4°`**.
  - `L4`: Teks putih tebal `"I HIT"` terpusat di dalam kotak ungu.
- **Kinematika & Efek:** Durasi super singkat (`11 frame` / `367 ms`) sebagai *setup* kata pertama sebelum *kinetic slide* di Scene 2B.
- **Transisi Keluar:** *Kinetic Whip-Slide* horizontal ke Scene 2B pada Frame 82.

---

### Scene 2B — `"I HIT IT -> FAST"` Kinetic Box Slide (`Frames 82–97`)
- **Batas Frame & Timecode:** `Frames 82–97` | `00:02.73–00:03.23` | **15 frame** (`500 ms`)
- **Referensi Frame:** `frames/frame_02.80s.png`, `frames/frame_03.20s.png`
- **Palet Warna Terukur:** Melanjutkan `#0E0B26` (background), `#6A1BFF` (kotak ungu), `#FFFFFF` (teks).
- **Teks di Layar:** `I HIT` / `IT` (kotak bertumpuk) $\rightarrow$ `FAST` (kotak raksasa ter-zoom).
- **Komposisi & Kinematika:**
  - Kotak ungu bertumpuk `"I HIT"` dan `"IT"` melakukan *whip-slide* horizontal cepat melintasi bingkai.
  - Pergeseran menghasilkan *Directional Motion Blur* horizontal yang kuat, lalu disusul ekspansi skala (*zoom-in* agresif) ke kotak raksasa bertuliskan `"FAST"`.
- **Transisi Keluar:** Potongan kinetik cepat (*cut/warp*) pada Frame 97 ke Scene 2C.

---

### Scene 2C — `"FAST"` Psychedelic Wave Warp Portrait (`Frames 97–110`)
- **Batas Frame & Timecode:** `Frames 97–110` | `00:03.23–00:03.66` | **13 frame** (`433 ms`)
- **Referensi Frame:** `frames/frame_03.20s.png`, `frames/frame_03.50s.png`
- **Palet Warna Terukur:** Latar sunburst hitam-putih (`#000000` / `#FFFFFF`), teks 3D merah muda (*pink*), fringing RGB (*Chromatic Aberration*).
- **Teks di Layar:** `FAST` (tipografi 3D berwarna merah muda melengkung di atas kepala subjek).
- **Komposisi & Layer Stack:**
  - `L1`: Latar *radial sunburst rays* hitam-putih yang terus berputar.
  - `L2`: Cutout wajah Windah Basudara terpusat di tengah-bawah.
  - `L3`: Teks 3D merah muda `"FAST"` tepat di atas kepala.
- **Efek Terukur:**
  1. *Rotating B&W Radial Sunburst* pada latar.
  2. *Turbulent Displace / Wave Warp* intensitas berat yang mendistorsi kontur wajah cutout dan teks 3D.
  3. *RGB Chromatic Aberration* (*prism fringe* di tepi kontras tinggi).
- **Transisi Keluar:** *Radial Zoom-Blur White Flash* masuk ke Scene 3A pada Frame 110.

---

### Scene 3A — Instagram Post Card Pull-Out (`Frames 110–127`)
- **Batas Frame & Timecode:** `Frames 110–127` | `00:03.66–00:04.25` | **17 frame** (`567 ms`)
- **Referensi Frame:** `frames/frame_03.80s.png`, `frames/frame_04.20s.png`
- **Palet Warna Terukur:** Antarmuka kartu UI putih (`#FFFFFF`), aksen baju oranye subjek foto, ikon garis gelap.
- **Elemen UI di Layar:** Bingkai postingan Instagram 2.5D lengkap dengan foto Windah tersenyum berbaju oranye serta baris ikon aksi (`Heart`, `Comment`, `Share`, `Bookmark`).
- **Kinematika & Efek:**
  - Dibuka oleh transisi *radial zoom-blur white flash* dari Scene 2C.
  - Kartu postingan melakukan gerakan *pull-out* 2.5D dari titik zoom menuju pembingkaian utuh yang terbaca jelas dalam `17 frame`.
- **Transisi Keluar:** *3D Camera Tilt & Zoom-In* berkesinambungan (tanpa hard cut) menuju area caption di Scene 3B pada Frame 127.

---

### Scene 3B — `"I hit it slow"` 3D Tilted Caption Pan (`Frames 127–150`)
- **Batas Frame & Timecode:** `Frames 127–150` | `00:04.25–00:05.00` | **23 frame** (`767 ms`)
- **Referensi Frame:** `frames/frame_04.20s.png`, `frames/frame_04.50s.png`, `frames/frame_04.80s.png`
- **Teks Persis di Layar:**
  - Baris likes: `Liked by bocilkematian and 67,020 others`
  - Baris caption: `windahbasudara I hit it slow.`
- **Komposisi & Kinematika Kamera 3D:**
  - Kamera 3D melakukan kemiringan (*tilt*) terukur **`+12°` pada sumbu X** dan **`-8°` pada sumbu Y** sambil melakukan *zoom-in* ke area caption bawah kartu Instagram.
  - Objek hati 3D merah raksasa (*giant red 3D heart*) muncul *pop* di sisi kiri.
  - Bersamaan dengan itu, kamera menggeser (*pan*) ke kanan melintasi teks `"Liked by bocilkematian and 67,020 others"` dan `"windahbasudara I hit it slow."` dengan *horizontal motion blur* yang jelas pada lintasan geseran.
- **Transisi Keluar:** *Hard cut* di Frame 150 menuju kanvas putih minimalis Scene 4A.

---

### Scene 4A — `"28 29"` Calendar Date Counter (`Frames 150–160`)
- **Batas Frame & Timecode:** `Frames 150–160` | `00:05.00–00:05.33` | **10 frame** (`333 ms`)
- **Referensi Frame:** `frames/frame_05.20s.png`
- **Palet Warna Terukur:** Kanvas putih bersih `#F7F7F7`, badge lingkaran merah `#E6392F` (angka `28` putih), angka `29` abu-abu gelap `#333338`.
- **Teks di Layar:** `28` (di dalam badge lingkaran merah `#E6392F`) | `29` (`#333338`).
- **Komposisi & Kinematika:** Shot terpendek di seluruh video (`10 frame`). Kedua angka meluncur horizontal secara presisi (*clean vector counter slide*) sebagai jeda visual minimalis sebelum starburst.
- **Transisi Keluar:** *Hard cut* di Frame 160 ke Scene 4B.

---

### Scene 4B — Monochrome Starburst Luma Wipe (`Frames 160–172`)
- **Batas Frame & Timecode:** `Frames 160–172` | `00:05.33–00:05.73` | **12 frame** (`400 ms`)
- **Referensi Frame:** `frames/frame_05.50s.png`
- **Palet Warna Terukur:** Hitam pekat `#08080A`, Putih solid `#FFFFFF`.
- **Komposisi & Kinematika:** **12 sinar radial putih tajam** memancar dari pusat kanvas di atas latar hitam pekat `#08080A`, mengembang cepat dalam `12 frame` sebagai *luma wipe* grafis untuk membuka Scene 5A.

---

### Scene 5A — Sunburst Cutout Portrait Reveal (`Frames 172–198`)
- **Batas Frame & Timecode:** `Frames 172–198` | `00:05.73–00:06.60` | **26 frame** (`867 ms`)
- **Referensi Frame:** `frames/frame_06.20s.png`
- **Palet Warna Terukur:** Background krem `#F4F3EF`, Sunburst vektor oranye `#FF8C1A`.
- **Komposisi & Layer Stack:**
  - `L1`: Latar krem solid `#F4F3EF`.
  - `L2`: Sunburst vektor oranye **36-titik** (`#FF8C1A`) di belakang subjek.
  - `L3`: Cutout Windah Basudara (memakai topi hitam dan jaket olive) terpusat.
- **Kinematika:** Subjek cutout membesar (*scale-up*) dari titik pusat secara halus selama `26 frame`, membangun energi visual sebelum teks latar belakang muncul di Scene 5B.
- **Transisi Keluar:** Kontinuitas subjek langsung ke Scene 5B pada Frame 198.

---

### Scene 5B — `"GO / BOCIL KEMATIAN"` 3D Floating Album Cover (`Frames 198–234`)
- **Batas Frame & Timecode:** `Frames 198–234` | `00:06.60–00:07.80` | **36 frame** (`1200 ms`)
- **Referensi Frame:** `frames/frame_06.80s.png`, `frames/frame_07.30s.png`
- **Palet Warna Terukur:** Teks double-outline biru `#0077FF`, elemen sunburst/krem `#FF8C1A` / `#F4F3EF`, latar luar *blurred mesh gradient* oranye & biru.
- **Teks di Layar:** `GO` (raksasa, gaya *double-outline* biru `#0077FF` di belakang cutout) | `BOCIL KEMATIAN` (badge pada kartu album).
- **Komposisi & Kinematika:**
  1. Awal shot: Tipografi raksasa `"GO"` berwarna biru `#0077FF` bergaya *double-outline* muncul tepat di belakang cutout Windah (lapisan antara sunburst/background dan subjek).
  2. Transformasi utama: Seluruh komposisi persegi tersebut melakukan **zoom-out** menjadi sebuah **kartu sampul album 3D melayang** (*3D floating album card*) lengkap dengan badge `"BOCIL KEMATIAN"`.
  3. Ruang luar kartu menampilkan latar *vibrant blurred mesh gradient* kombinasi oranye dan biru yang menjadi jembatan mulus ke Act 6.

---

### Scene 6A — `"Gotta get ready, tonight is my show"` Apple-Music Style Lyric Glow (`Frames 234–270`)
- **Batas Frame & Timecode:** `Frames 234–270` | `00:07.80–00:09.00` | **36 frame** (`1200 ms`)
- **Referensi Frame:** `frames/frame_08.30s.png`
- **Palet Warna Terukur:** *Full-bleed blurred mesh gradient* kombinasi oranye, biru, dan merah muda (*pink*); teks putih.
- **Teks Persis di Layar:** `Gotta get ready, tonight is my show`
- **Mekanisme Tipografi & Efek:**
  - Mengadopsi gaya lirik **Apple Music** di atas latar *mesh gradient* blur penuh layar.
  - **Sistem Opasitas Kata-demi-Kata (*Word-by-Word Highlight*):** Kata yang sedang aktif dinyanyikan menyala pada **`100%` opacity** (dengan pendar cahaya lembut), sedangkan kata yang belum/sudah lewat ditahan pada **`35%` opacity**.

---

### Scene 6B — `"if you okay,"` Lyric Slide & Whip-Streak Exit (`Frames 270–321`)
- **Batas Frame & Timecode:** `Frames 270–321` | `00:09.00–00:10.70` | **51 frame** (`1700 ms`)
- **Referensi Frame:** `frames/frame_09.50s.png`, `frames/frame_10.50s.png`
- **Teks Persis di Layar:** `if you okay,`
- **Komposisi & Kinematika:**
  - Shot berdurasi terpanjang (`51 frame`). Teks `"if you okay,"` diposisikan di tengah di atas latar **cincin konsentris biru/oranye yang diblurkan** (*concentric blurred blue/orange rings*).
  - Menjelang akhir shot (terukur pada **`00:10.50`**, sekitar frame 315–321), seluruh elemen keluar melalui sapuan **extreme horizontal motion-blur light streak** sebagai *whip-streak exit* yang bertenaga menuju latar putih Scene 7A.

---

### Scene 7A — `"GOT THE BIG POINTERS"` 3-Phone Mockup Collage & Grid Shatter (`Frames 321–358`)
- **Batas Frame & Timecode:** `Frames 321–358` | `00:10.70–00:11.95` | **37 frame** (`1233 ms`)
- **Referensi Frame:** `frames/frame_11.30s.png`, `frames/frame_11.80s.png`
- **Palet Warna Terukur:** Kanvas putih `#F5F5F7`, pelat label merah `#E52521`, teks putih `#FFFFFF`.
- **Teks di Layar:** Pelat label merah bertumpuk: `GOT THE` / `BIG` / `POINTERS`.
- **Komposisi & Layer Stack:**
  - `L1`: Kanvas putih bersih `#F5F5F7`.
  - `L2`: **3 mockup smartphone 2.5D** yang saling bertumpuk (*overlapping*).
  - `L3`: Pelat label persegi panjang merah bertumpuk (`#E52521`) bertuliskan `"GOT THE"` / `"BIG"` / `"POINTERS"`.
- **Transisi Keluar Terukur:** Pada **`00:11.80`** (menjelang Frame 358), komposisi pecah menggunakan efek **rectangular mosaic grid slice displacement** (pergeseran irisan kisi persegi panjang) menuju zoom ekstrem di Scene 7B.

---

### Scene 7B — `"RIGHT UNDER YOUR NOSE"` Close-Up Whip Zoom (`Frames 358–391`)
- **Batas Frame & Timecode:** `Frames 358–391` | `00:11.95–00:13.05` | **33 frame** (`1100 ms`)
- **Referensi Frame:** `frames/frame_12.30s.png`, `frames/frame_12.80s.png`
- **Palet Warna Terukur:** Kanvas putih `#F5F5F7`, kotak label merah `#E52521`, teks putih `#FFFFFF`.
- **Teks di Layar:** `NOSE` (kanan atas) | `RIGHT` / `UNDER` (kiri bawah). *(Catatan: kata `YOUR` tersirat dalam konteks visual frasa atau tidak tercantum sebagai kotak label terpisah; elemen label terukur yang menghantam masuk adalah `NOSE` dan `RIGHT` / `UNDER`).*
- **Komposisi & Kinematika:**
  - Kamera melakukan **whip-zoom** langsung ke dalam layar ponsel bagian tengah yang memperlihatkan **ekspresi mata kaget/terbelalak** (*shocked eyes*).
  - Kotak label merah `"NOSE"` (pojok kanan atas) dan `"RIGHT"` / `"UNDER"` (pojok kiri bawah) menghantam masuk (*slam-in*) disertai *directional motion blur*.
- **Transisi Keluar:** *Hard cut* di Frame 391 ke babak monokrom Scene 8A.

---

### Scene 8A — `"THESE GUYS MAD"` B&W Suit Cutout & 2.5D Extruded Plates (`Frames 391–420`)
- **Batas Frame & Timecode:** `Frames 391–420` | `00:13.05–00:14.00` | **29 frame** (`967 ms`)
- **Referensi Frame:** `frames/frame_13.30s.png`, `frames/frame_13.80s.png`
- **Palet Warna Terukur:** Hitam-putih kontras tinggi (*High-Contrast B&W*), pelat label hitam `#111111`, teks putih miring `#FFFFFF`.
- **Teks di Layar:** `THESE` / `GUYS` / `MAD` (gaya *white italic* di atas pelat hitam `#111111`).
- **Komposisi & Kinematika:**
  - Potret B&W kontras tinggi Windah mengenakan jas mengisi kanvas.
  - Pelat label hitam 2.5D (`#111111`) bertuliskan `"THESE"` / `"GUYS"` / `"MAD"` dalam huruf miring putih melakukan animasi **flip/berputar** tepat di atas area **mata kanan** subjek, menciptakan sensor grafis bergaya editorial/komik gelap.
- **Transisi Keluar:** *Hard cut* di Frame 420 ke Scene 8B.

---

### Scene 8B — `"I GOT ALL THE DOUGH"` Monochrome Bowl Cutout & 3D Text Slam (`Frames 420–453`)
- **Batas Frame & Timecode:** `Frames 420–453` | `00:14.00–00:15.10` | **33 frame** (`1100 ms`)
- **Referensi Frame:** `frames/frame_14.30s.png`, `frames/frame_14.80s.png`
- **Palet Warna Terukur:** Monokrom abu-abu/B&W, pelat hitam `#111111`, teks putih `#FFFFFF`.
- **Teks di Layar:** Watermark `DONASI` | Pelat kiri bawah `I GOT` / `ALL` | Teks 3D raksasa `DOUGH`.
- **Komposisi & Kinematika:**
  - Cutout hitam-putih sudut pandang atas-bawah (*top-down*) Windah memegang mangkuk dengan watermark `"DONASI"`.
  - Pelat hitam `"I GOT"` / `"ALL"` muncul di pojok kiri bawah.
  - Klimaks penutup edit: Teks raksasa putih bergaya **3D-extruded** bertuliskan **`"DOUGH"`** menghantam masuk (*slam*) melintasi sepertiga bawah layar (*lower third*).
- **Transisi Keluar:** *Hard blackout cut* di Frame 453 ke Scene 9.

---

### Scene 9 — End Blackout & Live Creator Reaction Outro (`Frames 453–477`)
- **Batas Frame & Timecode:** `Frames 453–477` | `00:15.10–00:15.90` | **24 frame** (`800 ms`)
- **Palet Warna Terukur:** Hitam pekat `#08080A`.
- **Komposisi & Catatan:** Timeline edit 1:1 berakhir dengan pemadaman layar penuh (`#08080A`) pada Frame 453 dan bertahan selama `24 frame` (`800 ms`) hingga Frame 477, memperlihatkan reaksi langsung kreator pada rekaman monitor macOS di luar kanvas edit.

---

## 4. Peta Mekanisme Transisi Antar-Scene

| Perpindahan | Frame / Timecode | Tipe Transisi | Karakteristik Teknis |
| :--- | :--- | :--- | :--- |
| `S00 -> S01` | `Frames 53–54` (`00:01.75–00:01.80`) | **2-Frame White Flash** | Layar `#FFFFFF` penuh 2 frame memutus pre-play gelap `#0D0D12` |
| `S01 -> S02A` | `Frame 71` (`00:02.36`) | **Hard Cut** | Pergantian instan kontras abu-abu ke biru dongker luar angkasa |
| `S02A -> S02B` | `Frame 82` (`00:02.73`) | **Whip-Slide Horizontal** | Pergeseran kotak ungu dengan *Directional Motion Blur* |
| `S02B -> S02C` | `Frame 97` (`00:03.23`) | **Zoom Cut + Warp** | Dari zoom kotak `"FAST"` langsung meledak ke portrait *Wave Warp* |
| `S02C -> S03A` | `Frame 110` (`00:03.66`) | **Radial Zoom-Blur White Flash** | Kilatan zoom-blur radial putih menuju kartu postingan IG |
| `S03A -> S03B` | `Frame 127` (`00:04.25`) | **Continuous 3D Camera Tilt/Zoom** | Kamera berputar `+12° X, -8° Y` & zoom ke area caption |
| `S03B -> S04A` | `Frame 150` (`00:05.00`) | **Hard Cut** | Pemutusan mendadak dari gerak 3D ke vektor bersih `#F7F7F7` |
| `S04A -> S04B` | `Frame 160` (`00:05.33`) | **Hard Cut ke Luma Wipe** | Masuk ke 12 sinar putih starburst di atas `#08080A` |
| `S04B -> S05A` | `Frame 172` (`00:05.73`) | **Starburst Luma Wipe Reveal** | Sinar starburst membuka kanvas krem `#F4F3EF` & cutout |
| `S05A -> S05B` | `Frame 198` (`00:06.60`) | **Graphic Layer Reveal** | Teks `"GO"` muncul di belakang cutout lalu zoom-out ke kartu 3D |
| `S05B -> S06A` | `Frame 234` (`00:07.80`) | **Mesh Gradient Continuity** | Kartu album keluar/hilang, menyisakan latar mesh blur penuh |
| `S06A -> S06B` | `Frame 270` (`00:09.00`) | **Lyric Flow Transition** | Pergantian baris lirik ke cincin konsentris biru/oranye blur |
| `S06B -> S07A` | `Frame 315–321` (`00:10.50–00:10.70`) | **Extreme Whip-Streak Exit** | Garis cahaya motion blur horizontal ekstrem pada `00:10.50` |
| `S07A -> S07B` | `Frame 354–358` (`00:11.80–00:11.95`) | **Mosaic Grid Slice + Whip-Zoom** | Patahan kisi persegi panjang (`00:11.80`) diikuti whip-zoom ke mata |
| `S07B -> S08A` | `Frame 391` (`00:13.05`) | **Hard Cut** | Masuk langsung ke grading B&W kontras tinggi berjas |
| `S08A -> S08B` | `Frame 420` (`00:14.00`) | **Hard Cut** | Potongan sudut pandang dari portrait jas ke top-down mangkuk |
| `S08B -> S09` | `Frame 453` (`00:15.10`) | **Hard Blackout Cut** | Pemadaman penuh ke `#08080A` |

---

## 5. Panduan Rekonstruksi Timeline (*Faithful Clone*)

1. **Pengaturan Komposisi Master:** Buat komposisi persegi **1:1** (`1080 × 1080` px) pada **`30.00 fps`**, warna `Rec.709 / sRGB`.
2. **Pemangkasan (*Trimming*) Pre-Roll & Outro:** Jika memproduksi *clean master* (tanpa rekaman monitor macOS), segmen aktif dimulai dari `T00_01` (**Frame 53 / `00:01.75`**) hingga akhir `S08B` (**Frame 453 / `00:15.10`**), total durasi aktif edit **400 frame (`13.33 detik`)** termasuk 2 frame *flash* pembuka. Untuk sinkronisasi 1:1 terhadap file sumber `VID_20261118_152125.mp4`, pertahankan offset tepat `53 frame` (`1.77s`) di awal dan `24 frame` (`0.80s`) blackout di akhir.
3. **Penguncian Marker Frame:** Pasang marker timeline pada seluruh batas exact frame: `53, 55, 71, 82, 97, 110, 127, 150, 160, 172, 198, 234, 270, 321, 358, 391, 420, 453, 477`. Jangan menggeser *cut boundary* lebih dari $\pm 1$ frame agar ritme *micro-beat* (`10–17 frame` pada Act 1–4) tidak kehilangan hentakannya.
