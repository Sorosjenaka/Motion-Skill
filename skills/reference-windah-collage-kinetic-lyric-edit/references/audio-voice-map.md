# Audio, Beat Sync & Sound Design Map — `reference-windah-collage-kinetic-lyric-edit`

> **Sumber Referensi:** `VID_20261118_152125.mp4`
> **Spesifikasi Audio Sumber:** AAC, 44.1 kHz, Stereo, Durasi `15.90s` (Timeline Video `30 fps` / `~477 frames`)
> **Track Sumber Edit Internal:** `windah-lyric-edit-v5-PREVIEW-pakai-lagu.mp4`
> **Status Pengukuran:** Timestamp & transkrip terverifikasi dari analisis sumber; estimasi BPM (`~124–128 BPM`) merupakan perkiraan ritmik berdasarkan interval ketukan (*quarter-note beat* `~0.47s–0.48s`).

---

## 1. Dual-Layer Audio Forensics

Audio pada rekaman referensi `VID_20261118_152125.mp4` bukan merupakan *direct export* dari NLE, melainkan **rekaman dual-layer** (layar playback yang direkam menggunakan kamera/mikrofon smartphone di ruangan). Untuk rekonstruksi studio (*Faithful Clone* maupun *Creative Upgrade*), kedua lapisan ini harus dipisahkan secara tegas.

### Layer 1 — Outer Room / Creator Reaction Audio (Mikrofon Smartphone)
Rekaman *live room microphone* yang menangkap suara reaksi kreator dalam Bahasa Indonesia, *room ambience*, serta bunyi klik fisik perangkat pemutar:

| Rentang Waktu | Frame @ 30fps | Tipe Event | Transkrip / Deskripsi Forensik | Catatan Teknis |
| :--- | :--- | :--- | :--- | :--- |
| `00:00.0–00:01.7` | `0–51` | Reaction Opening Hook | *"Hasilnya, lihat-lihat-lihat hasilnya ya!"* | Vokal antusias jarak dekat (*close-to-mid mic*), terdapat *room tone* ruangan. |
| `00:01.73` | `52` | Physical Trigger Transient | Klik mouse / tombol spacebar fisik memulai pemutaran video edit. | Transien tajam (*impulsive click*) yang menandai titik nol *playback* edit internal. |
| `00:03.2–00:05.8` | `96–174` | Reaction Overlay 1 | *"Aduh gila banget! Aduh..."* | Bertumpuk di atas segmen smash zoom `"FAST!"` hingga transisi Instagram Card & Calendar. |
| `00:07.0–00:12.2` | `210–366` | Reaction Overlay 2 | *"Setara After Effects man! Gila banget, gila banget Claude gila banget sumpah!"* | Reaksi memuncak di atas segmen `"BOCIL KEMATIAN"`, lyric glow, hingga grid shatter 3 HP. |
| `00:14.0–00:15.9` | `420–477` | Reaction Outro | *"Aduh... gokil parah."* | Penutup reaksi setelah final slam `"DOUGH!"` dan *cut to black* (`00:15.10`). |

### Layer 2 — Inner Source Edit Music Track (`windah-lyric-edit-v5-PREVIEW-pakai-lagu.mp4`)
Track musik utama yang menjadi penggerak ritme (*music-led kinetic lyric edit*):

- **Genre & Karakter:** High-energy Hip-Hop / Pop-Rap dengan vokal *chant*, *ad-lib* tajam, *staccato rap delivery*, serta aksen *kick-snare* yang presisi untuk memicu *hard cut* dan *typography slam*.
- **Estimasi Tempo:** **~124–128 BPM** (perkiraan; setara **~0.47s–0.48s per quarter-note beat**).
  - *Catatan Ritmik:* Pada bagian rap cepat atau transisi tertentu terasa sinkopasi *off-beat* / *eighth-note* (`~0.23s–0.24s`), sementara transisi lirik melambat (`"I hit it... slow."`) memanfaatkan tarikan vokal (*vocal drawl*) sebelum masuk kembali ke *beat drop*.
- **Time Signature:** `4/4`.
- **Implikasi Produksi:** Saat membangun ulang video secara bersih (*clean studio render*), **Layer 1 wajib dibuang/dimute** agar tidak terjadi kebocoran *room noise* dan tabrakan frekuensi dengan vokal rap utama, kecuali jika kreator memang menginginkan format video *reaction/showcase* terpisah.

---

## 2. Tabel Sinkronisasi Lirik & Beat-ke-Visual (30 fps)

Setiap perubahan shot, kemunculan tipografi kinetik, dan efek distorsi dikunci langsung ke transien vokal, *downbeat*, atau *off-beat* track musik:

| Timestamp | Frame @ 30fps | Layer | Kategori Event | Lirik / Audio Event | Visual Sync Trigger |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `00:01.73` | `52` | Layer 1 | Playback Trigger Click | Klik mouse / spacebar fisik | 2-frame white flash reveal memulai segmen edit. |
| `00:02.00` | `60` | Layer 2 | Vocal Ad-lib | *"Yeah!"* | Teks `"yeah!"` scale pop + lime aura ring pulse. |
| `00:02.45` | `73` | Layer 2 | Downbeat | *"I hit..."* | Hard cut ke purple box `"I HIT"`. |
| `00:02.80` | `84` | Layer 2 | Off-beat | *"...it"* | Rapid horizontal slide & box duplication `"IT"`. |
| `00:03.20` | `96` | Layer 2 | Beat 1 Accent | *"FAST!"* | Smash zoom ke `"FAST"` + psychedelic Wave Warp & RGB split pada cutout Windah. |
| `00:03.75` | `112` | Layer 2 | Transition Transient | Transien antar-bar | White radial zoom-blur masuk ke 2.5D Instagram Post card. |
| `00:04.25` | `127` | Layer 2 | Beat Accent | *"I hit it..."* | 3D red Heart pop + fast camera tilt-pan melintasi caption Instagram. |
| `00:04.75` | `142` | Layer 2 | Vocal Drawl | *"...slow."* | Kamera berhenti presisi (*settle*) pada `"windahbasudara I hit it slow."` |
| `00:05.10` | `153` | Layer 2 | Vocal Count | *"28, 29..."* | Calendar counter `"28 29"` horizontal slide. |
| `00:05.50` | `165` | Layer 2 | Pre-Drop Wipe | Transisi akhir hitungan | 12-ray starburst wipe membuka transisi menuju drop. |
| `00:05.80` | `174` | Layer 2 | Beat Drop / Reveal | Beat drop utama | Orange sunburst + Windah cutout pop. |
| `00:06.80` | `204` | Layer 2 | Vocal Shout | *"GO!"* | Blue double-outline `"GO"` scale in & zoom out ke 3D `"BOCIL KEMATIAN"` album card. |
| `00:08.00` | `240` | Layer 2 | Lyric Phrase | *"Gotta get ready, tonight is my show"* | Word-by-word opacity glow highlight di atas blurred mesh gradient. |
| `00:09.30` | `279` | Layer 2 | Lyric Phrase | *"if you okay,"* | Horizontal slide-in elemen lirik & frame. |
| `00:10.50` | `315` | Layer 2 | Transition Exit | Akhir frasa lirik | Whip blur exit membersihkan layar sebelum segmen staccato. |
| `00:10.90` | `327` | Layer 2 | Rap Staccato | *"Got the big pointers"* | 3 phones fan out + red boxes `"GOT THE"` / `"BIG"` / `"POINTERS"` slam. |
| `00:11.80` | `354` | Layer 2 | Impact / Shatter | Aksen akhir bar rap | Grid shatter memecah layout 3 HP. |
| `00:12.10` | `363` | Layer 2 | Rap Punchline | *"...right under your nose"* | Whip-zoom ke mata kaget (*shocked eyes*) + red plates `"NOSE"` / `"RIGHT"` / `"UNDER"`. |
| `00:13.10` | `393` | Layer 2 | Rap Phrase | *"These guys mad"* | Cut ke B&W suit portrait + black italic plates `"THESE GUYS MAD"` 2.5D flip. |
| `00:14.10` | `423` | Layer 2 | Rap Finale | *"I got all the..."* | Whip-pan ke B&W bowl cutout + plates `"I GOT ALL"`. |
| `00:14.70` | `441` | Layer 2 | Final Bass Hit | *"...DOUGH!"* | Massive 3D white `"DOUGH"` lower-third slam. |
| `00:15.10` | `453` | Layer 2 | Outro Cut | Ekor reverb / decay bass | Cut to black (sisa durasi s.d. `00:15.90` adalah ekor *room audio* Layer 1). |

---

## 3. Rekomendasi Sound Design & Mixing (Clean Studio Reconstruction)

Untuk merekonstruksi versi studio yang jernih tanpa *room mic noise*, terapkan prinsip **selective SFX layering**—setiap SFX harus memperkuat gerakan fisik/UI atau aksen beat tanpa menumpuk frekuensi secara berlebihan.

### A. Peta Penempatan SFX (Layered Sound Design)
1. **Sub-Bass Hits / 808 Impact (`35–80 Hz`, decay pendek `250–400 ms`)**:
   - Letakkan tepat pada **Beat Drop (`00:05.80` / F174)**, **Vocal Shout `"GO!"` (`00:06.80` / F204)**, **Red Box Slam `"POINTERS"` (`00:10.90` / F327)**, dan **Final Slam `"DOUGH!"` (`00:14.70` / F441)**.
   - *Catatan Mixing:* Gunakan sidechain atau high-pass pada sub-bass SFX bila berbenturan dengan kick/808 bawaan lagu agar fase low-end tidak *muddy*.
2. **Fast Paper / Card Whooshes & Whip Swipes (`200 Hz–4 kHz`)**:
   - Gunakan whoosh pendek dan kering (*tight transient*, durasi `120–220 ms`) pada:
     - Horizontal slide & duplication `"IT"` (`00:02.80` / F84).
     - Tilt-pan cepat di atas Instagram Post card (`00:04.25` / F127).
     - Calendar counter `"28 29"` slide (`00:05.10` / F153).
     - Whip blur exit (`00:10.50` / F315).
     - 3 phones fan out (`00:10.90` / F327).
     - Whip-zoom ke shocked eyes (`00:12.10` / F363), 2.5D flip `"THESE GUYS MAD"` (`00:13.10` / F393), dan whip-pan ke B&W bowl cutout (`00:14.10` / F423).
3. **Camera Shutter Click & Tactile UI Pop (`1.5–6 kHz`)**:
   - **Camera Shutter / Snap Click** ringan pada kemunculan **2.5D Instagram Post card (`00:03.75` / F112)** dan **3 phones fan out (`00:10.90` / F327)**.
   - **Soft UI Pop / Bubble Click** pada **3D red Heart pop (`00:04.25` / F127)** serta kemunculan awal `"yeah!"` (`00:02.00` / F60).
4. **Glitch, Digital Riser & Grid Shatter (`500 Hz–10 kHz`)**:
   - **Psychedelic Texture / Tape Warble + Short Glitch Zip** di `00:03.20` (F96) untuk mendukung Wave Warp & RGB split pada `"FAST!"`.
   - **Short Tension Riser (`00:11.30–00:11.80` / F339–F354)** yang memuncak tepat ke **Digital Glass / Grid Shatter Impact** di `00:11.80` (F354).

### B. Mixing, Signal Processing & Loudness Mastering
| Bus / Track | Processing Chain yang Disarankan | Parameter Target |
| :--- | :--- | :--- |
| **Music Track (Clean Source)** | EQ (potong sedikit sub `< 30 Hz`), Stereo Imaging tetap lebar pada mid-high, mono di bawah `100 Hz`. | Level nominal `-16` s.d. `-14 LUFS` sebelum SFX sum. |
| **SFX Bus (Whoosh / Click / Shatter)** | High-pass filter `100–120 Hz` (kecuali Sub-Bass Hits), Transient Shaper ringan, bus compression `2:1`. | Duduk `-6 dB` hingga `-9 dB` di bawah vokal utama musik agar lirik tetap jelas. |
| **Sub-Bass Hit Bus** | Low-pass `120 Hz`, mono-summed, ducking singkat (`50–80 ms` release) terhadap bass lagu saat impact terjadi. | Puncak energi tepat di F174, F204, F327, F441. |
| **Creator Reaction VO (Opsional — Versi BTS/Reaction)** | Spectral De-noise (hapus room hum), HPF `90 Hz`, De-esser `6 kHz`, Compressor `3.5:1`, Auto-Duck musik `-5 dB` saat VO aktif. | Jangan dicampur ke *Clean Studio Master*; simpan sebagai track alternatif. |
| **Master Bus Mastering** | True Peak Limiter di slot paling akhir. | **Integrated Loudness: `-14.0 LUFS`**, **True Peak Max: `-1.0 dBTP`**, Sample Rate `44.1 kHz` / `48 kHz` AAC `192–320 kbps`. |

### C. Pemisahan Versi Output
- **Faithful Clone (Studio Clean):** Gunakan track lagu bersih + SFX esensial (shutter click, whoosh tipis, bass impact sesuai ritme asli) pada `-14 LUFS`, **tanpa** Layer 1 room noise dan **tanpa** penambahan ad-lib buatan.
- **Creative Upgrade / BANGER Pass:** Pertajam transien *riser-to-shatter* di `00:11.80`, tambahkan *sub-drop* sinematik pada `"DOUGH!"` (`00:14.70`), dan berikan otomatisasi *stereo widening* pada chorus/drop `00:05.80`.
