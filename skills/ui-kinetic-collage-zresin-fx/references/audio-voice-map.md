# Audio Architecture: Beat-Locked Full Song + 4 Subtle Accent SFX

## 1. Core Principle (Hard Rule from Production Feedback)
- **Keep the real full song (`vocals + beat`)**: When a user supplies a reference video or music track, use `original.wav` (full song with vocals and beat) via `scripts/build_song_beatlocked_audio.py` — **never** strip vocals into bare stems unless explicitly asked, **never** apply muffling low-pass filters over main segments, and **never** use repetitive drum/beep SFX loops.

## 2. Seamless 22.00s Beat-Locked Arrangement (`146.25 BPM` Reference Track Pattern)
Reference song (`16.115s`) pulses at **`146.25 BPM`** (`1 beat = 0.4103s`, `1 bar = 1.6410s`, `4 bars = 6.5641s`):
- **Segment A (`0.000s -> 10.434s`)**: Full original song untouched from frame 0, stopping cleanly inside a silent vocal pocket (`9.95–10.50s`).
- **Segment B (`3.870s -> 16.110s`)**: Enters inside the bar-aligned silent vocal pocket (`3.80–3.90s`) via a **`30 ms` equal-power cosine/sine crossfade**.
- **Result**: Extends `16.11s` -> `22.00s` with zero cut syllables or rhythmic stutters, landing the song's own iconic bass drop outro right on **Beat 12 Finale (`~19.81s` vs visual `19.80s`)**, closing with a smooth **`0.25s` cosine tail fade-out (`21.75–22.00s`)**.
- Measure any new song's vocal gaps & beat autocorrelation first before picking `--splice-a-end` and `--splice-b-start`.

## 3. Ultra-Subtle Contextual SFX (Max 4 Accents, Never Repetitive)
Keep song bed normalized to `0.87` peak and tuck only 4 clean accents subtly beneath:

| Frame (`30fps`) | Time (`s`) | SFX Event | Gain | Visual Anchor |
| :--- | :--- | :--- | :--- | :--- |
| `134` | `4.47s` | Single crisp pill click | `0.22` | Cursor clicks `Code -> RLNC` |
| `324` | `10.80s` | Two-note Apple chime | `0.20` | `Ethereum Mainnet` Dynamic Island drop |
| `426` | `14.20s` | Dual-blade shutter snap | `0.26` | Camera HUD viewfinder entry |
| `564` | `18.80s` | Weighted metallic slam | `0.28` | `RLNC SPEED` caution triangle impact |

## 4. SoundCraft CLI + FFmpeg Anti-Makeup Mastering Chain
1. Resample intermediate WAV with `--bit-depth 16` (`soundcraft-cli.exe convert src.wav tmp_48k.wav --rate 48000 --bit-depth 16`) so `scipy.io.wavfile.read` loads exact normalized `int16` amplitudes without 24-bit scaling ambiguity.
2. Finalize pre-mix WAV via `soundcraft-cli.exe convert pre_master.wav sc_24b.wav --rate 48000 --bit-depth 24 --normalize`.
3. Master via CPU-safe FFmpeg (`-threads 4`) with explicit `level=disabled` on `alimiter` (preventing default auto-makeup from pushing `max_volume` back to `0.0 dB`):
   ```bash
   ffmpeg -y -threads 4 -i sc_24b.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=disabled:attack=2:release=40" -c:a libmp3lame -b:a 192k -ar 48000 master_22s.mp3
   ```
4. **Fast Lossless Video + Audio Remux** (when visuals already passed QC):
   ```bash
   ffmpeg -y -threads 4 -i raw_video.mp4 -i master_22s.mp3 -map 0:v:0 -map 1:a:0 -c:v copy -af "alimiter=limit=0.84:level=disabled:attack=2:release=40" -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart MASTER.mp4
   ```
- **Target Metering**: `mean_volume` around `-14.5 dB` to `-12.8 dB`, `max_volume <= -1.5 dB` (`-2.7 dB` observed in V2 master).
