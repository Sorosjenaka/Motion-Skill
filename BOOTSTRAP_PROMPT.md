# Prompt Siap Copy-Paste untuk Pindah ke Laptop / Device Baru

Cukup copy-paste prompt di bawah ini ke AI Agent (**Antigravity / Claude Code / Gemini CLI**) di laptop baru kamu — agent akan otomatis meng-clone repo backup, mengaktifkan **seluruh 65 Motion & VFX skills + global rules**, meng-install **semua repo GitHub & tools pendukungnya**, dan langsung siap produksi video motion!

---

## Prompt Versi Lengkap (Rekomendasi — Auto-Install Semua Skill + Semua Repo GitHub)

```text
Halo, saya baru pindah ke laptop baru. Tolong setup seluruh environment Motion Video, VFX, 3D Animation, & Forensics Studio saya dari repo backup GitHub ini:
https://github.com/Sorosjenaka/Motion-Skill

Baca `README.md`, `TOOLS_MANIFEST.md`, dan `mcp_config.template.json` di repo tersebut, lalu jalankan setup otomatis secara menyeluruh:
1. Clone `https://github.com/Sorosjenaka/Motion-Skill` ke `%USERPROFILE%\Motion-Skill` (atau `~/Motion-Skill` di macOS/Linux).
2. Jalankan `install.ps1 -InstallTools` (Windows) atau `install.sh` (macOS/Linux) untuk:
   - Menyalin & menyinkronkan seluruh 65 Motion & VFX skills ke `.gemini/config/skills/` DAN `.claude/skills/`.
   - Menyalin seluruh global rules (`character-pose-variety.md`, `session-continuity.md`, dan menggabungkan `GEMINI_MOTION_RULES.md` ke `GEMINI.md`).
   - Meng-clone & meng-install semua repo GitHub pendukung yang terdaftar di `TOOLS_MANIFEST.md`:
     * `https://github.com/JuneYaooo/rea-video` (`.rea-video`)
     * `https://github.com/gnipbao/moodreel` (`.moodreel`)
     * `https://github.com/nexu-io/open-design` (`.agent_repos/open-design`)
     * `https://github.com/artemnovitckii/claude-animation-skills` (`.agent_repos/claude-animation-skills`)
     * `hyperframes` (`npm install -g hyperframes`) + full GUI Chrome (`npx @puppeteer/browsers install chrome@stable`) agar 0 popup terminal hitam di Windows.
     * Cek/install `ffmpeg`, `node`, `python`, dan paket Python (`opencv-python`, `pillow`, `numpy`, `rembg`, `onnxruntime`).
     * (Opsional jika diminta / bila butuh Craft CLI) Download rilis portable terbaru Storytold Craft Suite (`storytold/effectcraft`, `storytold/filmcraft`, `storytold/soundcraft`, `storytold/texturecraft`, `storytold/vectorcraft`) ke `.storytold/bin/` dan sesuaikan `mcp_config.json` dari `mcp_config.template.json`.
3. Terapkan permanen seluruh standar produksi kita:
   - Selalu gunakan `rea-video` + `moodreel` untuk analisis video referensi & simpan skill baru ke `.gemini` + `.claude`.
   - Karakter wajib bervariasi pose & gaya visual (0% daur ulang pose, borderless & menyatu fisik/diegetik ke adegan, nol kesan stiker tempelan).
   - Saat meremake video referensi dengan lagu bawaan, wajib mux audio asli secara lossless (`-c:a copy`) memakai `scripts/mux_lossless_original_audio.ps1`.
   - Selalu jalankan Zero-Defect Frame-by-Frame Hard Gate (`ffprobe`, `qc_frame_crosscheck.py`, `rea-video compare`, dan tonton langsung `.mp4` final) + CPU-safe headless tanpa popup terminal Windows.
4. Setelah selesai, tampilkan tabel ringkasan status setiap tool/repo & konfirmasi bahwa seluruh 65 skill motion & VFX sudah ter-load dan siap dipakai membuat video!
```

---

## Prompt Versi Ringkas (Kalau Tools Sudah Terpasang, Cuma Mau Sync Skill Terbaru)

```text
Pull update terbaru dari https://github.com/Sorosjenaka/Motion-Skill lalu jalankan `install.ps1` (atau `install.sh`) untuk menyinkronkan seluruh skill motion/VFX dan rules terbaru ke `.gemini/config/skills/` dan `.claude/skills/`, lalu konfirmasi jumlah skill aktifnya.
```
