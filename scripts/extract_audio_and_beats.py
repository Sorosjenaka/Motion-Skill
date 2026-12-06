import os, json, subprocess, wave
import numpy as np
from scipy.signal import stft, find_peaks

REFS = r"D:\Video Experiment\ae_clone_21_23\refs"
AUDIO_DIR = r"D:\Video Experiment\ae_clone_21_23\audio"
os.makedirs(AUDIO_DIR, exist_ok=True)
CF = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0

VIDS = [
    ("v21", "21.mp4", 30.0),
    ("v22", "22.mp4", 24.0),
    ("v23", "23.mp4", 20.0),
]

meta = {}
for vid, fn, fps in VIDS:
    src = os.path.join(REFS, fn)
    wav_path = os.path.join(AUDIO_DIR, f"{vid}_raw.wav")
    m4a_path = os.path.join(AUDIO_DIR, f"{vid}_master.m4a")
    subprocess.run([
        "ffmpeg", "-y", "-threads", "4", "-i", src,
        "-vn", "-ar", "48000", "-ac", "2",
        "-af", "loudnorm=I=-14.0:TP=-1.5:LRA=11",
        "-c:a", "aac", "-b:a", "192k", m4a_path
    ], capture_output=True, creationflags=CF, check=True)
    subprocess.run([
        "ffmpeg", "-y", "-threads", "4", "-i", m4a_path,
        "-ac", "1", "-ar", "22050", "-f", "wav", wav_path
    ], capture_output=True, creationflags=CF, check=True)

    with wave.open(wav_path, "rb") as w:
        sr = w.getframerate()
        n = w.getnframes()
        y = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
    dur = len(y) / sr
    f_bins, t_bins, Zxx = stft(y, fs=sr, nperseg=1024, noverlap=768)
    mag = np.abs(Zxx)
    flux = np.maximum(0, np.diff(mag, axis=1, prepend=mag[:, :1])).sum(axis=0)
    flux_norm = flux / (np.max(flux) + 1e-8)
    min_dist = max(4, int(0.18 / (t_bins[1] - t_bins[0])))
    peaks, _ = find_peaks(flux_norm, height=0.22, distance=min_dist)
    beats = [round(float(t_bins[p]), 3) for p in peaks]

    n_steps = int(np.ceil(dur * 60))
    spec_24 = []
    wave_16 = []
    rms_60 = []
    edges = np.geomspace(40, 10000, 25)
    for step in range(n_steps):
        t0 = step / 60.0
        idx = int(np.clip(t0 * sr, 0, len(y) - 1024))
        seg = y[idx:idx+1024]
        if len(seg) < 1024:
            seg = np.pad(seg, (0, 1024 - len(seg)))
        win = seg * np.hanning(1024)
        fft_mag = np.abs(np.fft.rfft(win))
        freqs = np.fft.rfftfreq(1024, 1.0 / sr)
        bands = []
        for b in range(24):
            mask = (freqs >= edges[b]) & (freqs < edges[b+1])
            val = float(np.mean(fft_mag[mask])) if np.any(mask) else 0.0
            bands.append(round(min(1.0, val / 35.0), 3))
        spec_24.append(bands)
        sub = seg[::64][:16]
        wave_16.append([round(float(v), 3) for v in sub])
        rms_60.append(round(float(np.sqrt(np.mean(seg**2))), 4))

    meta[vid] = {"duration": round(dur, 3), "fps": fps, "beat_count": len(beats), "beats": beats}
    with open(os.path.join(AUDIO_DIR, f"{vid}_reactive.json"), "w") as rf:
        json.dump({
            "duration": round(dur, 3), "beats": beats,
            "spec_24_60hz": spec_24, "wave_16_60hz": wave_16, "rms_60hz": rms_60
        }, rf)
    os.remove(wav_path)
    print(f"{vid}: dur={dur:.2f}s beats={len(beats)} reactive_frames={len(spec_24)}", flush=True)

with open(os.path.join(AUDIO_DIR, "all3_audio_meta.json"), "w") as f:
    json.dump(meta, f, indent=2)
print("AUDIO EXTRACTION COMPLETE!")
