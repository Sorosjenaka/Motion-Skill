#!/usr/bin/env python3
"""Master a continuous unlooped 48 kHz soundtrack using SoundCraft CLI + FFmpeg loudnorm."""

import argparse
import os
import subprocess
import tempfile

import numpy as np
from scipy.io import wavfile

DEFAULT_SOUNDCRAFT_CLI = (
    r"C:\Users\FATHUR\.storytold\bin\soundcraft\soundcraft-0.20.1-windows-x64-portable\soundcraft-cli.exe"
)
SR = 48000


def main() -> int:
    """Resample source audio to 48 kHz, trim/pad cleanly to target duration with cosine tail fade, and master."""
    parser = argparse.ArgumentParser(
        description="Build a continuous unlooped 48 kHz mastered MP3 via soundcraft-cli.exe + FFmpeg loudnorm."
    )
    parser.add_argument("--input", required=True, help="Input source WAV/MP3 audio path.")
    parser.add_argument("--output", required=True, help="Output mastered MP3 path.")
    parser.add_argument("--duration", type=float, default=17.0, help="Exact target duration in seconds (default: 17.0).")
    parser.add_argument("--fade-out", type=float, default=0.18, help="Smooth cosine tail fade duration in seconds (default: 0.18).")
    parser.add_argument("--soundcraft-cli", default=DEFAULT_SOUNDCRAFT_CLI, help="Path to soundcraft-cli.exe.")
    args = parser.parse_args()

    src_song = os.path.abspath(args.input)
    out_mp3 = os.path.abspath(args.output)
    sc_cli = os.path.abspath(args.soundcraft_cli)
    for req in (src_song, sc_cli):
        if not os.path.isfile(req):
            raise FileNotFoundError(req)

    n_samples = max(1, int(round(SR * args.duration)))
    os.makedirs(os.path.dirname(out_mp3), exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="vinyl_sc_") as tmp_dir:
        song_48k = os.path.join(tmp_dir, "orig_48k.wav")
        r1 = subprocess.run(
            [sc_cli, "convert", src_song, song_48k, "--rate", str(SR), "--bit-depth", "16"],
            check=False,
            capture_output=True,
            text=True,
        )
        if r1.returncode != 0:
            raise RuntimeError(f"SoundCraft resample failed: {r1.stderr}")

        sr_r, raw = wavfile.read(song_48k)
        if sr_r != SR:
            raise RuntimeError(f"Unexpected sample rate from SoundCraft: {sr_r}")
        arr = raw.astype(np.float64) / 32768.0
        if arr.ndim == 1:
            arr = np.column_stack([arr, arr])
        elif arr.shape[1] > 2:
            arr = arr[:, :2]

        bed = np.zeros((n_samples, 2), dtype=np.float64)
        n_copy = min(len(arr), n_samples)
        bed[:n_copy] = arr[:n_copy]

        fo = max(0, int(round(args.fade_out * SR)))
        fo_end = min(n_copy, n_samples)
        fo_start = max(0, fo_end - fo)
        if fo_end > fo_start:
            t_fo = np.linspace(0.0, np.pi * 0.5, fo_end - fo_start)[:, None]
            bed[fo_start:fo_end] *= np.cos(t_fo)

        pre_wav = os.path.join(tmp_dir, "vinyl_pre.wav")
        sc_wav = os.path.join(tmp_dir, "vinyl_sc_24b.wav")
        wavfile.write(pre_wav, SR, np.clip(bed * 32767.0, -32768, 32767).astype(np.int16))

        r2 = subprocess.run(
            [sc_cli, "convert", pre_wav, sc_wav, "--rate", str(SR), "--bit-depth", "24", "--normalize"],
            check=False,
            capture_output=True,
            text=True,
        )
        if r2.returncode != 0:
            raise RuntimeError(f"SoundCraft normalize failed: {r2.stderr}")

        r3 = subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-threads",
                "4",
                "-i",
                sc_wav,
                "-af",
                "loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=disabled:attack=2:release=40",
                "-c:a",
                "libmp3lame",
                "-b:a",
                "192k",
                "-ar",
                str(SR),
                out_mp3,
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        if r3.returncode != 0:
            raise RuntimeError(f"FFmpeg master failed: {r3.stderr}")

    print(f"Mastered unlooped {args.duration:.2f}s 48kHz audio -> {out_mp3}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
