import argparse
import os
import subprocess
import tempfile
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 48000
DEFAULT_SOUNDCRAFT_CLI = (
    r"C:\Users\FATHUR\.storytold\bin\soundcraft\soundcraft-0.20.1-windows-x64-portable\soundcraft-cli.exe"
)


def to_float_stereo(raw: np.ndarray) -> np.ndarray:
    """Convert PCM WAV array into float64 stereo normalized to [-1.0, 1.0]."""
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


def add_stereo(buf: np.ndarray, start_sec: float, sig: np.ndarray, gain: float = 1.0) -> None:
    """Add mono SFX array into stereo buffer at exact start timestamp."""
    n_total = buf.shape[0]
    idx0 = int(round(start_sec * SR))
    if idx0 >= n_total:
        return
    if idx0 < 0:
        sig = sig[-idx0:]
        idx0 = 0
    end = min(n_total, idx0 + len(sig))
    length = end - idx0
    if length <= 0:
        return
    buf[idx0:end, 0] += sig[:length] * gain
    buf[idx0:end, 1] += sig[:length] * gain


def sfx_single_click(pitch: float = 1680.0) -> tuple[np.ndarray, float]:
    """Crisp UI pill click (peak at 1ms)."""
    dur = 0.04
    t = np.arange(int(SR * dur)) / SR
    sig = (
        np.sin(2.0 * np.pi * pitch * t) * np.exp(-t * 240.0) * 0.65
        + np.sin(2.0 * np.pi * 480.0 * t) * np.exp(-t * 170.0) * 0.45
    )
    return sig.astype(np.float64), 0.001


def sfx_ios_chime() -> tuple[np.ndarray, float]:
    """Soft two-note Apple-style arrival chime (peak at 5ms)."""
    dur = 0.45
    t = np.arange(int(SR * dur)) / SR
    n1 = np.sin(2.0 * np.pi * 1046.50 * t) * np.exp(-t * 8.5)
    n2 = np.where(
        t >= 0.09,
        np.sin(2.0 * np.pi * 1318.51 * np.maximum(0.0, t - 0.09))
        * np.exp(-np.maximum(0.0, t - 0.09) * 7.5),
        0.0,
    )
    return ((n1 + n2) * 0.28).astype(np.float64), 0.005


def sfx_shutter_click(rng: np.random.Generator) -> tuple[np.ndarray, float]:
    """Two-blade camera HUD shutter snap (peak at 2ms)."""
    n = int(SR * 0.085)
    t = np.arange(n) / SR
    sos = butter(3, [1200, 6800], btype="bandpass", fs=SR, output="sos")
    burst = sosfilt(sos, rng.standard_normal(n))
    env = np.exp(-t * 170.0) + 0.72 * np.where(
        t >= 0.028, np.exp(-(t - 0.028) * 175.0), 0.0
    )
    return (burst * env * 0.55).astype(np.float64), 0.002


def sfx_caution_slam(rng: np.random.Generator) -> tuple[np.ndarray, float]:
    """Weighted warning sign slam (peak at 6ms)."""
    dur = 0.60
    n = int(SR * dur)
    t = np.arange(n) / SR
    sub = np.sin(2.0 * np.pi * (46.0 + 95.0 * np.exp(-t * 28.0)) * t) * np.exp(-t * 6.5)
    metal = (
        np.sin(2.0 * np.pi * 295.0 * t) * 0.35 + np.sin(2.0 * np.pi * 442.0 * t) * 0.25
    ) * np.exp(-t * 15.0)
    sos = butter(3, [480, 4200], btype="bandpass", fs=SR, output="sos")
    crunch = sosfilt(sos, rng.standard_normal(n)) * np.exp(-t * 26.0) * 0.42
    sig = np.tanh((sub * 0.9 + metal + crunch) * 1.25) * 0.72
    return sig.astype(np.float64), 0.006


def build_audio(
    src_path: str,
    out_path: str,
    duration: float = 22.0,
    splice_a_end: float = 10.434,
    splice_b_start: float = 3.870,
    xfade_ms: float = 30.0,
    fps: float = 30.0,
    add_sfx: bool = True,
    soundcraft_cli: str = DEFAULT_SOUNDCRAFT_CLI,
) -> None:
    if not os.path.isfile(src_path):
        raise FileNotFoundError(f"Source song missing at {src_path}")
    if not os.path.isfile(soundcraft_cli):
        raise FileNotFoundError(f"soundcraft-cli.exe missing at {soundcraft_cli}")

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    n_samples = int(round(duration * SR))

    with tempfile.TemporaryDirectory(prefix="zresin_sc_") as tmp_dir:
        song_48k = os.path.join(tmp_dir, "src_song_48k.wav")
        # Resample to 48kHz 16-bit PCM so scipy.io.wavfile reads deterministic int16
        r1 = subprocess.run(
            [soundcraft_cli, "convert", src_path, song_48k, "--rate", str(SR), "--bit-depth", "16"],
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

        bed = np.zeros((n_samples, 2), dtype=np.float64)
        xfade_n = max(1, int(round((xfade_ms / 1000.0) * SR)))

        if song.shape[0] >= n_samples:
            bed[:] = song[:n_samples]
        else:
            # Beat-locked extension inside silent vocal pockets with equal-power crossfade
            seg_a_n = min(int(round(splice_a_end * SR)), song.shape[0])
            b_start = min(int(round(splice_b_start * SR)), max(0, song.shape[0] - xfade_n))
            xfade_n = min(xfade_n, seg_a_n, song.shape[0] - b_start)

            bed[:seg_a_n] = song[:seg_a_n]
            seg_b = song[b_start:].copy()
            t_xf = np.linspace(0.0, np.pi * 0.5, xfade_n)[:, None]
            bed[seg_a_n - xfade_n:seg_a_n] *= np.cos(t_xf)
            seg_b[:xfade_n] *= np.sin(t_xf)

            dest = seg_a_n - xfade_n
            copy_n = min(len(seg_b), n_samples - dest)
            bed[dest:dest + copy_n] += seg_b[:copy_n]

        # Gentle 0.25s cosine fade-out at end of master duration
        fo_n = min(int(round(0.25 * SR)), n_samples)
        if fo_n > 0:
            t_fo = np.linspace(0.0, np.pi * 0.5, fo_n)[:, None]
            bed[n_samples - fo_n:n_samples] *= np.cos(t_fo)

        # Preserve full punch of original song with -1.2 dB headroom before subtle SFX
        bed_peak = float(np.max(np.abs(bed)))
        if bed_peak > 0:
            bed *= 0.87 / bed_peak

        if add_sfx:
            rng = np.random.default_rng(20261124)

            def place_sfx(sig_pair: tuple[np.ndarray, float], impact_frame: int, gain: float) -> None:
                sig, peak_sec = sig_pair
                add_stereo(bed, (impact_frame / fps) - peak_sec, sig, gain=gain)

            place_sfx(sfx_single_click(1680.0), 134, 0.22)  # UI pill click
            place_sfx(sfx_ios_chime(), 324, 0.20)           # Dynamic Island chime
            place_sfx(sfx_shutter_click(rng), 426, 0.26)    # Camera HUD shutter
            place_sfx(sfx_caution_slam(rng), 564, 0.28)     # Caution triangle slam

        pk = float(np.max(np.abs(bed)))
        if pk > 0.92:
            bed *= 0.92 / pk

        pre_wav = os.path.join(tmp_dir, "pre_master.wav")
        sc_wav = os.path.join(tmp_dir, "soundcraft_24b.wav")
        pcm16 = np.clip(bed * 32767.0, -32768, 32767).astype(np.int16)
        wavfile.write(pre_wav, SR, pcm16)

        r2 = subprocess.run(
            [soundcraft_cli, "convert", pre_wav, sc_wav, "--rate", str(SR), "--bit-depth", "24", "--normalize"],
            check=False,
            capture_output=True,
            text=True,
        )
        if r2.returncode != 0:
            raise RuntimeError(f"SoundCraft finalize failed: {r2.stderr}")

        # CPU-safe FFmpeg -threads 4 EBU R128 -14 LUFS + strict non-makeup limiter (level=disabled)
        ext = os.path.splitext(out_path)[1].lower()
        codec_args = (
            ["-c:a", "pcm_s16le"]
            if ext == ".wav"
            else ["-c:a", "libmp3lame", "-b:a", "192k", "-ar", str(SR)]
        )
        r3 = subprocess.run(
            [
                "ffmpeg", "-y", "-threads", "4",
                "-i", sc_wav,
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=disabled:attack=2:release=40",
                *codec_args,
                out_path,
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        if r3.returncode != 0:
            raise RuntimeError(f"FFmpeg master failed: {r3.stderr}")

    print(f"Mastered beat-locked full-song track -> {out_path}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build beat-locked full-song audio with SoundCraft CLI and optional 4 subtle ZRESIN accent SFX."
    )
    parser.add_argument("--src", required=True, help="Source full song WAV/MP3 (with vocals + beat)")
    parser.add_argument("--out", required=True, help="Output mastered .mp3 or .wav path")
    parser.add_argument("--duration", type=float, default=22.0, help="Target duration in seconds (default: 22.0)")
    parser.add_argument("--splice-a-end", type=float, default=10.434, help="End time (s) of first segment before crossfade")
    parser.add_argument("--splice-b-start", type=float, default=3.870, help="Start time (s) of continuation segment")
    parser.add_argument("--xfade-ms", type=float, default=30.0, help="Equal-power crossfade length in ms (default: 30)")
    parser.add_argument("--fps", type=float, default=30.0, help="Timeline FPS for SFX frame alignment (default: 30)")
    parser.add_argument("--no-sfx", action="store_true", help="Disable the 4 subtle UI/impact accent SFX")
    parser.add_argument("--soundcraft-cli", default=DEFAULT_SOUNDCRAFT_CLI, help="Path to soundcraft-cli.exe")
    args = parser.parse_args()

    build_audio(
        src_path=args.src,
        out_path=args.out,
        duration=args.duration,
        splice_a_end=args.splice_a_end,
        splice_b_start=args.splice_b_start,
        xfade_ms=args.xfade_ms,
        fps=args.fps,
        add_sfx=not args.no_sfx,
        soundcraft_cli=args.soundcraft_cli,
    )


if __name__ == "__main__":
    main()
