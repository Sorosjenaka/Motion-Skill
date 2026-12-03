---
trigger: always_on
---

# Wajib Variasi Pose & Gaya Karakter (Zero Static Pose Recycling)

Setiap kali membuat video atau animasi yang menampilkan satu atau beberapa karakter (maskot, chibi, avatar 3D, maupun ilustrasi 2D):

1. **Dilarang Daur Ulang 1 Pose Statis**:
   - Jangan pernah menggunakan 1 pose/PNG yang persis sama berulang kali di berbagai shot jika karakter tersebut tampil lebih dari 1 kali (kecuali memang hanya muncul 1 kali sebagai cameo/outro).
   - Video wajib terasa hidup, ekspresif, dan bervariasi antar-adegan.

2. **Minimal 2–4 Pose/Gaya Berbeda per Karakter Utama**:
   - Sebelum menyusun timeline atau komposisi video, siapkan paket variasi pose untuk setiap karakter utama menggunakan `image-generator` (atau variasi aset bersih yang benar-benar berbeda pose & gesturnya):
     - `<hero>_editorial.png` — Pose santai/percaya diri untuk sampul zine atau poster (tangan di saku/pinggang, menoleh, menunjuk).
     - `<hero>_action.png` — Pose aksi dinamis 3/4 (melompat, memegang properti/senjata, bersandar agresif, gestur hype).
     - `<hero>_portrait.png` — Ekspresi close-up/semi-close berbeda (tersenyum, mengedip, menyentuh kacamata/topi, peace/thumbs-up) untuk kartu, vinyl disc hub, atau viewfinder.
     - `<hero>_walk.png` — Pose melangkah/stride tampak samping atau serong untuk strip walk / siluet stop-motion.
     - `<hero>_outro.png` — Pose perayaan atau barisan squad penutup bila karakter hadir pada shot finale.

3. **Kunci Konsistensi Identitas & Matting Bersih**:
   - Saat menghasilkan pose baru lewat `image-generator`, jaga ketat ciri khas karakter (wajah, proporsi chibi/tubuh, palet warna, topi/topeng/kacamata, jaket, senjata/properti).
   - Render di latar belakang studio **solid polos kontras tinggi** (tanpa gradien ramai, tanpa teks tambahan), lalu isolasi alpha-nya memakai `birefnet-general-lite` + dekontaminasi warna tepi RGB agar `0%` halo di kanvas gelap maupun terang.

4. **Pre-Render Pose Audit Gate**:
   - Sebelum menjalankan render final, audit mapping seluruh shot video untuk memastikan tidak ada karakter utama yang memakai file pose yang persis sama secara berurutan atau mendominasi seluruh durasi tanpa variasi gestur/sudut pandang.

5. **Wajib Tawarkan Rekomendasi Pemasukan Karakter Setelah Setiap Analisis Video**:
   - Setiap kali selesai menganalisis video referensi (lewat `rea-video` maupun inspeksi langsung), **WAJIB** selalu sertakan bagian khusus **"Rekomendasi Pemasukan Karakter"** di bagian akhir jawaban dan langsung tawarkan opsinya kepada user:
     - **Jumlah karakter ideal (rekomendasi utama)** beserta alasan struktural sesuai jumlah slot *shot*, *card*, *panel*, atau durasi rata-rata tiap adegan pada video asli.
     - **Opsi alternatif** (misalnya versi minimalis `1–2` karakter vs versi *squad* `3–4+` karakter) lengkap dengan estimasi kebutuhan pose unik (`0%` daur ulang).
     - **Usulan mapping karakter ke *shot/beat* utama** (misal memakai *lineup squad* user yang aktif saat itu, atau terbuka diganti).
     - **Tawaran interaktif singkat** agar user bisa langsung memilih opsi jumlah/susunan karakter yang diinginkan sebelum lanjut ke tahap produksi atau *remake*.
