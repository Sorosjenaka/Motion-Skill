import os
import subprocess
import tempfile
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 48000
FPS = 30.0
DURATION_SEC = 22.00
N_SAMPLES = int(SR * DURATION_SEC)

SOUNDCRAFT_CLI = (
    r"C:\Users\FATHUR\.storytold\bin\soundcraft\soundcraft-0.20.1-windows-x64-portable\soundcraft-cli.exe"
)
SRC_SONG = (
    r"C:\Users\FATHUR\.gemini\antigravity\brain\a6f85481-b240-4163-af7a-417c3e1c288b\scratch\ref2_fashion_analysis\stems\original.wav"
)


def to_float_stereo(raw: np.ndarray) -> np.ndarray:
    if raw.dtype == np.int16:
        arr = raw.astype(np.float64) / 32768.0
    elif raw.dtype == np.int32:
        arr = raw.astype(np.float64) / 2147483648.0
    else:
        arr = raw.astype(np.float64)
    if arr.ndim == 1:
        arr = np.column_stack([arr, arr])
    elif arr.shape[1] > 2:
        arr = arr[:, :2]
    return arr


def concat_equal_power(seg_a: np.ndarray, seg_b: np.ndarray, xf_samples: int) -> np.ndarray:
    """Concatenate two stereo arrays using an equal-power sin/cos crossfade."""
    xf = min(xf_samples, len(seg_a) // 4, len(seg_b) // 4)
    t = np.linspace(0.0, np.pi * 0.5, xf)[:, None]
    fade_out = np.cos(t)
    fade_in = np.sin(t)
    mid = seg_a[-xf:] * fade_out + seg_b[:xf] * fade_in
    return np.vstack([seg_a[:-xf], mid, seg_b[xf:]])


def add_stereo(buf: np.ndarray, start_sec: float, sig: np.ndarray, gain: float) -> None:
    idx0 = int(round(start_sec * SR))
    if idx0 >= N_SAMPLES:
        return
    if idx0 < 0:
        sig = sig[-idx0:]
        idx0 = 0
    end = min(N_SAMPLES, idx0 + len(sig))
    length = end - idx0
    if length <= 0:
        return
    buf[idx0:end, 0] += sig[:length] * gain
    buf[idx0:end, 1] += sig[:length] * gain


def sfx_shutter_click(rng: np.random.Generator) -> tuple[np.ndarray, float]:
    n = int(SR * 0.085)
    t = np.arange(n) / SR
    sos = butter(3, [1200, 6800], btype="bandpass", fs=SR, output="sos")
    burst = sosfilt(sos, rng.standard_normal(n))
    env = np.exp(-t * 170.0) + 0.72 * np.where(
        t >= 0.028, np.exp(-(t - 0.028) * 175.0), 0.0
    )
    return (burst * env * 0.52).astype(np.float64), 0.002


def sfx_page_flip(rng: np.random.Generator) -> tuple[np.ndarray, float]:
    dur = 0.28
    peak_at = 0.13
    n = int(SR * dur)
    t = np.arange(n) / SR
    sos = butter(3, [320, 3600], btype="bandpass", fs=SR, output="sos")
    noise = sosfilt(sos, rng.standard_normal(n))
    env = np.where(t < peak_at, (t / peak_at) ** 2.1, np.exp(-(t - peak_at) * 15.0))
    return (noise * env * 0.42).astype(np.float64), peak_at


def sfx_prism_whoosh(rng: np.random.Generator) -> tuple[np.ndarray, float]:
    dur = 0.34
    peak_at = 0.15
    n = int(SR * dur)
    t = np.arange(n) / SR
    sos = butter(3, [180, 4200], btype="bandpass", fs=SR, output="sos")
    noise = sosfilt(sos, rng.standard_normal(n))
    env = np.where(t < peak_at, (t / peak_at) ** 2.4, np.exp(-(t - peak_at) * 14.0))
    return (noise * env * 0.40).astype(np.float64), peak_at


def sfx_editorial_sub_snap() -> tuple[np.ndarray, float]:
    dur = 0.14
    n = int(SR * dur)
    t = np.arange(n) / SR
    freq = 125.0 * np.exp(-t * 14.0) + 46.0
    phase = 2.0 * np.pi * np.cumsum(freq) / SR
    sig = np.sin(phase) * np.exp(-t * 22.0)
    return (sig * 0.50).astype(np.float64), 0.004


def main() -> None:
    if not os.path.isfile(SRC_SONG):
        raise FileNotFoundError(f"Reference song missing at {SRC_SONG}")
    if not os.path.isfile(SOUNDCRAFT_CLI):
        raise FileNotFoundError(f"soundcraft-cli.exe missing at {SOUNDCRAFT_CLI}")

    studio_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    out_audio = os.path.join(studio_dir, "public", "assets", "audio", "optimum_vogue_22s_master.mp3")
    os.makedirs(os.path.dirname(out_audio), exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="vogue22_sc_") as tmp_dir:
        song_48k = os.path.join(tmp_dir, "fashion_orig_48k.wav")
        r1 = subprocess.run(
            [SOUNDCRAFT_CLI, "convert", SRC_SONG, song_48k, "--rate", str(SR), "--bit-depth", "16"],
            check=False,
            capture_output=True,
            text=True,
        )
        if r1.returncode != 0:
            raise RuntimeError(f"SoundCraft resample failed: {r1.stderr}")

        sr_read, raw_wav = wavfile.read(song_48k)
        if sr_read != SR:
            raise RuntimeError(f"Expected 48000 Hz, got {sr_read}")
        song = to_float_stereo(raw_wav)

        # Anchor directly on exact Bar 5 kick transient (9.1815s -> Bar 1 0.3995s, Bar 4 6.9571s),
        # then step back identically -0.228s to preserve strict 109.31 BPM downbeat spacing (<1ms error)
        mono = song.mean(axis=1)
        low_kick = sosfilt(butter(4, 150.0, btype="low", fs=SR, output="sos"), mono)

        def match_kick_peak(ref_kick_s: float, target_approx_s: float, radius_s: float = 0.09) -> float:
            pre, post = int(0.03 * SR), int(0.14 * SR)
            r0 = int(round(ref_kick_s * SR)) - pre
            ref_seg = low_kick[r0 : r0 + pre + post]
            c0 = max(pre, int(round((target_approx_s - radius_s) * SR)) - pre)
            c1 = min(len(low_kick) - pre - post - 1, int(round((target_approx_s + radius_s) * SR)) - pre)
            best_pos, best_score = c0, -1e18
            for pos in range(c0, c1, 2):
                cand = low_kick[pos : pos + pre + post]
                score = float(np.dot(ref_seg, cand))
                if score > best_score:
                    best_score = score
                    best_pos = pos
            return (best_pos + pre) / float(SR)

        kick5 = 9.1815
        kick1 = match_kick_peak(kick5, 0.3995)
        kick4 = match_kick_peak(kick5, 6.9571)
        lead_s = 0.2280

        s_end_a = int(round((kick5 - lead_s) * SR))
        s_bar1 = int(round((kick1 - lead_s) * SR))
        s_bar4 = int(round((kick4 - lead_s) * SR))

        part_a = song[0:s_end_a]
        part_b = song[s_bar1:s_end_a]
        part_c = song[s_bar4:]

        xf = int(round(0.012 * SR))
        stitched = concat_equal_power(part_a, part_b, xf)
        stitched = concat_equal_power(stitched, part_c, xf)
        print(
            f"Kick-locked splices (lead={lead_s}s): end_a={s_end_a/SR:.4f}s (k5={kick5:.4f}) | bar1={s_bar1/SR:.4f}s (k1={kick1:.4f}) | bar4={s_bar4/SR:.4f}s (k4={kick4:.4f})"
        )

        bed = np.zeros((N_SAMPLES, 2), dtype=np.float64)
        n_copy = min(len(stitched), N_SAMPLES)
        bed[:n_copy] = stitched[:n_copy]

        # Smooth cosine tail fade-out over last 0.30s so finale breathes cleanly to 0
        fo_len = int(0.30 * SR)
        fo_start = max(0, N_SAMPLES - fo_len)
        t_fo = np.linspace(0.0, np.pi * 0.5, N_SAMPLES - fo_start)[:, None]
        bed[fo_start:N_SAMPLES] *= np.cos(t_fo)

        # Normalize original full song cleanly to -1.2 dB ceiling
        pk_bed = float(np.max(np.abs(bed)))
        if pk_bed > 0:
            bed *= 0.87 / pk_bed

        # Only 4 subtle context-exact accents locked strictly to editorial visual hits
        rng = np.random.default_rng(20261125)
        s_shut, p_shut = sfx_shutter_click(rng)
        add_stereo(bed, (172 / FPS) - p_shut, s_shut, gain=0.19)

        s_page, p_page = sfx_page_flip(rng)
        add_stereo(bed, (212 / FPS) - p_page, s_page, gain=0.17)

        s_snap, p_snap = sfx_editorial_sub_snap()
        add_stereo(bed, (296 / FPS) - p_snap, s_snap, gain=0.16)

        s_whoosh, p_whoosh = sfx_prism_whoosh(rng)
        add_stereo(bed, (564 / FPS) - p_whoosh, s_whoosh, gain=0.18)

        pk = float(np.max(np.abs(bed)))
        if pk > 0.90:
            bed *= 0.90 / pk

        pre_wav = os.path.join(tmp_dir, "vogue22_pre.wav")
        sc_wav = os.path.join(tmp_dir, "vogue22_sc_24b.wav")
        wavfile.write(pre_wav, SR, np.clip(bed * 32767.0, -32768, 32767).astype(np.int16))

        r2 = subprocess.run(
            [SOUNDCRAFT_CLI, "convert", pre_wav, sc_wav, "--rate", str(SR), "--bit-depth", "24", "--normalize"],
            check=False,
            capture_output=True,
            text=True,
        )
        if r2.returncode != 0:
            raise RuntimeError(f"SoundCraft normalize failed: {r2.stderr}")

        r3 = subprocess.run(
            [
                "ffmpeg", "-y", "-threads", "4",
                "-i", sc_wav,
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=disabled:attack=2:release=40",
                "-c:a", "libmp3lame", "-b:a", "192k", "-ar", str(SR),
                out_audio,
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        if r3.returncode != 0:
            raise RuntimeError(f"FFmpeg master failed: {r3.stderr}")

    print(f"Mastered 22.00s Optimum Vogue full-song audio -> {out_audio}")


if __name__ == "__main__":
    main()
