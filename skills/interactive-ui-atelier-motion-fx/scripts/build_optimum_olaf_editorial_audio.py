import os
import math
import wave
import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
DUR = 19.000
N = int(round(SR * DUR))
BPM = 114.8
BEAT = 60.0 / BPM

OUT_DIR = r'C:\Users\FATHUR\.gemini\antigravity\brain\7667d393-052e-4077-b876-19772f6b417f\scratch\optimum_olaf_editorial'
os.makedirs(OUT_DIR, exist_ok=True)
OUT_WAV = os.path.join(OUT_DIR, 'optimum_olaf_editorial_audio_48k.wav')


def add_at(buf, t_sec, sig, gain=1.0, pan=0.0):
    i0 = int(round(t_sec * SR))
    if i0 >= N:
        return
    if sig.ndim == 1:
        ang = (pan + 1.0) * math.pi * 0.25
        gl, gr = math.cos(ang) * gain, math.sin(ang) * gain
        s2 = np.stack([sig * gl, sig * gr], axis=1)
    else:
        s2 = sig * gain
    i1 = min(N, i0 + len(s2))
    if i1 <= i0 or i0 < 0:
        if i0 < 0:
            skip = -i0
            if skip >= len(s2):
                return
            i1 = min(N, len(s2) - skip)
            buf[0:i1] += s2[skip:skip + i1]
        return
    buf[i0:i1] += s2[:i1 - i0]


def lp_filter(x, cutoff, order=3):
    sos = butter(order, min(cutoff / (SR * 0.5), 0.96), btype='low', output='sos')
    return sosfilt(sos, x, axis=0)


def bp_filter(x, f1, f2, order=2):
    sos = butter(order, [max(f1 / (SR * 0.5), 0.002), min(f2 / (SR * 0.5), 0.96)], btype='band', output='sos')
    return sosfilt(sos, x, axis=0)


def hp_filter(x, cutoff, order=2):
    sos = butter(order, max(cutoff / (SR * 0.5), 0.002), btype='high', output='sos')
    return sosfilt(sos, x, axis=0)


def synth_rhodes_note(freq, dur, vel=1.0):
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float64) / SR
    # Warm electric piano tine + fundamental + soft tremolo
    env = (1.0 - np.exp(-t / 0.007)) * np.exp(-t / max(0.35, dur * 0.55))
    tine_env = np.exp(-t / 0.045)
    sig = (
        0.72 * np.sin(2 * np.pi * freq * t)
        + 0.18 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t / 0.28)
        + 0.09 * np.sin(2 * np.pi * freq * 3.0 * t) * tine_env
        + 0.05 * np.sin(2 * np.pi * freq * 7.0 * t) * np.exp(-t / 0.018)
    )
    trem = 1.0 + 0.07 * np.sin(2 * np.pi * 4.8 * t)
    return (sig * env * trem * vel).astype(np.float64)


def synth_kick(dur=0.22):
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float64) / SR
    f = 48.0 + 96.0 * np.exp(-t / 0.022)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t / 0.085) * (1.0 - np.exp(-t / 0.002))
    click = np.sin(2 * np.pi * 1650.0 * t) * np.exp(-t / 0.004) * 0.25
    return np.tanh((body + click) * 1.25) * 0.88


def synth_snare_rim(rng, dur=0.14):
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float64) / SR
    tone = np.sin(2 * np.pi * 390.0 * t) * np.exp(-t / 0.018) * 0.45
    tone2 = np.sin(2 * np.pi * 820.0 * t) * np.exp(-t / 0.009) * 0.30
    noise = bp_filter(rng.standard_normal(n), 1400.0, 6800.0) * np.exp(-t / 0.042) * 0.55
    return (tone + tone2 + noise) * 0.72


def synth_hihat(rng, dur=0.055, open_hh=False):
    n = int(SR * (0.14 if open_hh else dur))
    t = np.arange(n, dtype=np.float64) / SR
    decay = 0.055 if open_hh else 0.015
    noise = hp_filter(rng.standard_normal(n), 6800.0) * np.exp(-t / decay)
    return noise * (0.28 if open_hh else 0.20)


def synth_warm_bass(freq, dur):
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float64) / SR
    env = (1.0 - np.exp(-t / 0.008)) * np.exp(-t / max(0.28, dur * 0.75))
    # Smooth analog Moog-ish sub + soft 2nd harmonic
    sig = 0.78 * np.sin(2 * np.pi * freq * t) + 0.28 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t / 0.16)
    sig = lp_filter(np.tanh(sig * 1.35), 420.0)
    return sig * env


def synth_ui_tick(freq=1950.0, dur=0.028):
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float64) / SR
    # Precision mechanical Braun/Leica rotary click
    sig = (
        np.sin(2 * np.pi * freq * t) * np.exp(-t / 0.0045)
        + 0.45 * np.sin(2 * np.pi * freq * 1.62 * t) * np.exp(-t / 0.0025)
    )
    return sig * (1.0 - np.exp(-t / 0.0005))


def synth_ui_pop(f0=420.0, f1=940.0, dur=0.095):
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float64) / SR
    f = f0 + (f1 - f0) * (1.0 - np.exp(-t / 0.025))
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = (1.0 - np.exp(-t / 0.003)) * np.exp(-t / 0.032)
    return np.sin(ph) * env


def synth_whoosh(rng, dur=0.45, f_start=320.0, f_end=2600.0, reverse=False):
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float64) / SR
    u = t / dur
    env = np.sin(np.pi * u) ** 1.35
    if reverse:
        env = (u ** 2.2) * np.clip((1.0 - u) * 14.0, 0.0, 1.0)
    raw = rng.standard_normal(n)
    low = bp_filter(raw, f_start, max(f_start + 350.0, f_end * 0.45))
    high = bp_filter(raw, max(600.0, f_start * 1.5), f_end)
    blend = low * (1.0 - u) + high * u
    return blend * env * 0.65


def synth_shimmer(freq=880.0, dur=0.45):
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float64) / SR
    env = (1.0 - np.exp(-t / 0.015)) * np.exp(-t / 0.16)
    sig = (
        0.55 * np.sin(2 * np.pi * freq * t)
        + 0.30 * np.sin(2 * np.pi * freq * 1.5 * t)
        + 0.18 * np.sin(2 * np.pi * freq * 2.0 * t)
    )
    return sig * env


def main():
    rng = np.random.default_rng(20261120)
    mix = np.zeros((N, 2), dtype=np.float64)

    # Chord progression in F Major / D Minor (Warm Rhodes Micro-House @ 114.8 BPM)
    # 4-beat bars (~2.09s per bar), ~9 bars across 19.0s
    chords = [
        # Bar 0 (0.00 - 2.09s): Fmaj9
        ([174.61, 220.00, 261.63, 329.63, 392.00], 87.31),
        # Bar 1 (2.09 - 4.18s): Dm9
        ([146.83, 220.00, 261.63, 329.63, 349.23], 73.42),
        # Bar 2 (4.18 - 6.27s): Bbmaj9
        ([116.54, 174.61, 220.00, 261.63, 293.66], 58.27),
        # Bar 3 (6.27 - 8.36s): C13sus4 -> C9
        ([130.81, 174.61, 233.08, 293.66, 329.63], 65.41),
        # Bar 4 (8.36 - 10.45s): Fmaj9 (Tile wipe energy lift!)
        ([174.61, 220.00, 261.63, 329.63, 392.00], 87.31),
        # Bar 5 (10.45 - 12.54s): Am7 -> Dm9
        ([164.81, 220.00, 261.63, 329.63, 392.00], 82.41),
        # Bar 6 (12.54 - 14.63s): Gm9 (Cursive signature velvet groove)
        ([196.00, 233.08, 293.66, 349.23, 440.00], 98.00),
        # Bar 7 (14.63 - 16.72s): C9sus4 -> C13 (Swell into CTA)
        ([130.81, 196.00, 233.08, 293.66, 349.23], 65.41),
        # Bar 8 (16.72 - 19.00s): Fmaj9 resolution!
        ([174.61, 220.00, 261.63, 329.63, 440.00], 87.31),
    ]

    kick = synth_kick()
    rim = synth_snare_rim(rng)
    hh_c = synth_hihat(rng, open_hh=False)
    hh_o = synth_hihat(rng, open_hh=True)

    # 1. Warm Rhodes Chords + Funky Syncopated Micro-House Percussion + Smooth Bass
    for bi, (notes, bass_f) in enumerate(chords):
        bar_t = bi * 4.0 * BEAT
        if bar_t >= DUR - 0.15:
            break

        # Rhodes chord hits (on beat 1 and syncopated 2.5)
        chord_hits = [(0.0, 1.85, 0.24)]
        if bi < 8:
            chord_hits.append((1.5 * BEAT, 1.15, 0.18))
            chord_hits.append((2.75 * BEAT, 0.95, 0.16))
        for off, cdur, cgain in chord_hits:
            if bar_t + off > 17.55:
                continue
            for idx, nf in enumerate(notes):
                pan = -0.35 + 0.175 * idx
                add_at(mix, bar_t + off + idx * 0.011, synth_rhodes_note(nf, cdur, vel=0.72), gain=cgain, pan=pan)

        # Warm smooth analog bass groove
        if bi < 8:
            bass_pat = [(0.0, 0.72, 1.0), (1.5 * BEAT, 0.45, 0.85), (2.0 * BEAT, 0.55, 0.92), (3.5 * BEAT, 0.38, 0.82)]
            for off, bdur, bg in bass_pat:
                if bar_t + off < 17.15:
                    f_use = bass_f * (1.5 if off > 3.0 * BEAT else 1.0)
                    add_at(mix, bar_t + off, synth_warm_bass(f_use, bdur), gain=0.40 * bg, pan=0.0)
        else:
            # Final bar velvet root hold
            add_at(mix, 17.20, synth_warm_bass(87.31, 1.55), gain=0.48, pan=0.0)

        # Crisp four-on-the-floor / syncopated groove (pauses cleanly on final resolve 17.15s+)
        for step in range(16):
            st = bar_t + step * (BEAT * 0.25)
            if st >= 17.15:
                break
            # Kick on 0, 4, 8, 12 + light ghost on 14
            if step in (0, 4, 8, 12):
                add_at(mix, st, kick, gain=0.48 if step in (0, 8) else 0.42, pan=0.0)
            elif step == 14 and bi in (1, 3, 4, 6):
                add_at(mix, st, kick, gain=0.22, pan=0.0)
            # Crisp snare/rimshot on 4 & 12
            if step in (4, 12):
                add_at(mix, st, rim, gain=0.34, pan=0.05)
            # Subtle hi-hat pulse
            if step in (2, 6, 10, 14):
                add_at(mix, st, hh_o if step == 14 else hh_c, gain=0.24, pan=0.22 if step % 4 == 2 else -0.18)
            elif step % 2 == 1:
                add_at(mix, st, hh_c, gain=0.11, pan=-0.16)

        # Subtle bell/marimba arpeggio melody sparkles (shots 3-8)
        if bi in (1, 2, 3, 5, 6, 7):
            arp_notes = [notes[2] * 2.0, notes[3] * 2.0, notes[4] * 2.0, notes[1] * 2.0]
            for ai, af in enumerate(arp_notes):
                at = bar_t + (ai * 0.75 + 0.5) * BEAT
                if at < 16.95:
                    add_at(mix, at, synth_rhodes_note(af, 0.34, vel=0.42), gain=0.16, pan=(-0.38 if ai % 2 == 0 else 0.38))

    # 2. Precision Frame-Synced Tactile Mechanical UI SFX (every single visual beat!)
    # Shot 1-2: Wordmark assembly, halftone flash & multiplayer click
    add_at(mix, 0.02, synth_whoosh(rng, 0.42, 300.0, 2200.0), gain=0.32, pan=0.0)
    add_at(mix, 0.55, synth_ui_pop(360.0, 820.0, 0.11), gain=0.34, pan=0.15)
    add_at(mix, 0.85, synth_ui_tick(2250.0, 0.032), gain=0.38, pan=0.10)
    add_at(mix, 1.96, synth_shimmer(1046.5, 0.28), gain=0.28, pan=0.0)

    # Shot 3: Orbiting bokeh Optimum cards burst -> vacuum implode into light canvas
    add_at(mix, 2.07, synth_whoosh(rng, 0.52, 400.0, 3200.0), gain=0.40, pan=0.0)
    add_at(mix, 3.05, synth_whoosh(rng, 0.38, 520.0, 3400.0, reverse=True), gain=0.44, pan=0.0)
    add_at(mix, 3.43, synth_ui_pop(520.0, 1180.0, 0.13), gain=0.36, pan=0.0)

    # Shot 4: Radial Architecture Wheel ticks (4 precise Braun rotary clicks)
    for idx, wt in enumerate([3.82, 4.24, 4.66, 5.08]):
        add_at(mix, wt, synth_ui_tick(1800.0 + idx * 140.0, 0.030), gain=0.40, pan=-0.22 + 0.15 * idx)
    # Center ring -> Frosted Pill Morph slide (5.42s)
    add_at(mix, 5.42, synth_whoosh(rng, 0.30, 500.0, 2600.0), gain=0.35, pan=0.0)
    add_at(mix, 5.62, synth_ui_pop(480.0, 960.0, 0.10), gain=0.32, pan=-0.12)

    # Shot 5: 3D Magnifying Pill Scroller metric detents
    for idx, pt in enumerate([5.90, 6.55, 7.25, 7.95]):
        add_at(mix, pt, synth_ui_tick(2150.0 + idx * 90.0, 0.025), gain=0.36, pan=0.0)
        add_at(mix, pt + 0.015, synth_ui_pop(540.0 + idx * 55.0, 880.0 + idx * 70.0, 0.07), gain=0.22, pan=0.10)

    # Shot 6: Modular Editorial Tile Wipe (8.50-9.50s)
    add_at(mix, 8.48, synth_whoosh(rng, 0.55, 240.0, 2400.0), gain=0.48, pan=-0.25)
    add_at(mix, 8.95, synth_whoosh(rng, 0.52, 320.0, 2900.0), gain=0.46, pan=0.25)

    # Shot 7: Dock Toolbar Pop + 2.5D Macro Click Zoom (9.50-12.07s)
    add_at(mix, 9.78, synth_ui_pop(400.0, 860.0, 0.11), gain=0.34, pan=0.0)
    add_at(mix, 10.65, synth_whoosh(rng, 0.45, 360.0, 1900.0), gain=0.34, pan=0.0)
    add_at(mix, 11.25, synth_ui_tick(2400.0, 0.032), gain=0.48, pan=0.0)
    add_at(mix, 11.26, synth_shimmer(1174.66, 0.35), gain=0.30, pan=0.0)

    # Shot 8: Cursive Handwriting Shimmer + Deploy Pill Organic Iris Burst (12.07-16.43s)
    add_at(mix, 12.25, synth_shimmer(698.46, 0.40), gain=0.20, pan=-0.30)
    add_at(mix, 14.90, synth_whoosh(rng, 0.48, 600.0, 3200.0), gain=0.26, pan=0.25)
    add_at(mix, 15.85, synth_whoosh(rng, 0.56, 380.0, 3400.0, reverse=True), gain=0.44, pan=0.0)
    add_at(mix, 16.38, synth_ui_pop(460.0, 1120.0, 0.14), gain=0.40, pan=0.0)

    # Shot 9: Liquid Ribbon CTA Click (16.43-17.20s)
    add_at(mix, 16.88, synth_ui_tick(2350.0, 0.030), gain=0.44, pan=0.12)

    # Shot 10: Minimal Obsidian Lockup Resolve (17.20-19.00s)
    add_at(mix, 17.20, synth_kick(0.28), gain=0.52, pan=0.0)
    add_at(mix, 17.22, synth_shimmer(698.46, 0.85), gain=0.30, pan=-0.18)
    add_at(mix, 17.85, synth_rhodes_note(880.00, 0.75, vel=0.80), gain=0.32, pan=0.25)
    add_at(mix, 18.02, synth_rhodes_note(1046.50, 0.88, vel=0.85), gain=0.34, pan=0.15)

    # Soft studio master bus: subtle stereo width + gentle warmth + clean fade-out at 18.65-19.00s
    fade_n = int(0.35 * SR)
    mix[-fade_n:, :] *= np.linspace(1.0, 0.0, fade_n)[:, None] ** 1.4

    # Soft limiter & normalize peak to -1.0 dBFS (~0.891)
    mix = np.tanh(mix * 1.12)
    peak = np.max(np.abs(mix)) + 1e-9
    target_peak = 10.0 ** (-1.0 / 20.0)
    mix = mix * (target_peak / peak)

    rms = math.sqrt(float(np.mean(mix ** 2)) + 1e-12)
    rms_db = 20.0 * math.log10(rms)
    peak_db = 20.0 * math.log10(float(np.max(np.abs(mix))))

    pcm16 = np.clip(np.round(mix * 32767.0), -32768, 32767).astype(np.int16)
    with wave.open(OUT_WAV, 'wb') as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm16.tobytes())

    print(f"Saved {OUT_WAV} | Duration: {len(pcm16)/SR:.4f}s | RMS: {rms_db:.2f} dBFS | Peak: {peak_db:.2f} dBFS")


if __name__ == '__main__':
    main()
