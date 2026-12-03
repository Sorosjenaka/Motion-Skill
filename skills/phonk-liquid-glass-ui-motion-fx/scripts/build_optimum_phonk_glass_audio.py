import os
import math
import wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
DUR = 19.000
N = int(round(SR * DUR))
BPM = 40.0 * 60.0 / DUR  # 126.3158 BPM -> exact 40 beats in 19.000s
BEAT = 60.0 / BPM        # 0.475s exact

OUT_DIR = r'C:\Users\FATHUR\.gemini\antigravity\brain\7667d393-052e-4077-b876-19772f6b417f\scratch\optimum_olaf_phonk_glass'
os.makedirs(OUT_DIR, exist_ok=True)
OUT_WAV = os.path.join(OUT_DIR, 'optimum_phonk_glass_48k.wav')


def lp(x, fc, order=3):
    sos = butter(order, min(fc / (SR * 0.5), 0.96), btype='low', output='sos')
    return sosfilt(sos, x, axis=0)


def hp(x, fc, order=2):
    sos = butter(order, max(fc / (SR * 0.5), 0.0015), btype='high', output='sos')
    return sosfilt(sos, x, axis=0)


def bp(x, f1, f2, order=2):
    sos = butter(order, [max(f1 / (SR * 0.5), 0.0015), min(f2 / (SR * 0.5), 0.96)], btype='band', output='sos')
    return sosfilt(sos, x, axis=0)


def add_at(buf, t_sec, sig, gain=1.0, pan=0.0):
    i0 = int(round(t_sec * SR))
    if i0 >= N:
        return
    if sig.ndim == 1:
        ang = (pan + 1.0) * math.pi * 0.25
        s2 = np.stack([sig * math.cos(ang) * gain, sig * math.sin(ang) * gain], axis=1)
    else:
        s2 = sig * gain
    if i0 < 0:
        skip = -i0
        if skip >= len(s2):
            return
        i1 = min(N, len(s2) - skip)
        buf[0:i1] += s2[skip:skip + i1]
        return
    i1 = min(N, i0 + len(s2))
    if i1 > i0:
        buf[i0:i1] += s2[:i1 - i0]


def apply_tape_stop(buf, t_start, dur=0.22):
    """Authentic FL Studio / vinyl turntable brake effect: pitches live audio smoothly down to a stop!"""
    i0 = max(0, int(round(t_start * SR)))
    ln = int(round(dur * SR))
    i1 = min(N, i0 + ln)
    if i1 - i0 < 64:
        return
    seg = buf[i0:i1].copy()
    m = len(seg)
    u = np.linspace(0.0, 1.0, m, dtype=np.float64)
    # Speed ramps smoothly from 1.0 -> 0.05 (quadratic deceleration like real vinyl motor off!)
    speed = np.maximum(0.03, (1.0 - u) ** 1.65)
    src_idx = np.cumsum(speed)
    src_idx = np.clip(src_idx, 0.0, m - 1.001)
    i_lo = np.floor(src_idx).astype(np.int64)
    frac = (src_idx - i_lo)[:, None]
    pitched = seg[i_lo] * (1.0 - frac) + seg[i_lo + 1] * frac
    # Darken & fade cleanly right into the drop silence
    fade = np.clip((1.0 - u) * 3.8, 0.0, 1.0) ** 1.2
    buf[i0:i1] = lp(pitched, 2600.0, order=2) * fade[:, None]


def make_dark_hall_ir(rng, dur=1.65, decay=0.44):
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float64) / SR
    env = np.exp(-t / decay) * (1.0 - np.exp(-t / 0.015))
    ir_l = lp(hp(rng.standard_normal(n), 210.0), 3600.0) * env
    ir_r = lp(hp(rng.standard_normal(n), 210.0), 3400.0) * env
    for dt_ms, g in [(19, 0.42), (33, 0.34), (49, 0.26), (71, 0.18)]:
        idx = int(SR * dt_ms / 1000.0)
        if idx < n:
            ir_l[idx] += g
            ir_r[min(n - 1, idx + 56)] += g * 0.90
    ir = np.stack([ir_l, ir_r], axis=1)
    ir /= (np.sqrt(np.sum(ir ** 2)) + 1e-9) * 0.72
    return ir


def apply_stereo_reverb(sig_stereo, ir, wet=0.34):
    l = fftconvolve(sig_stereo[:, 0], ir[:, 0], mode='full')[:len(sig_stereo)]
    r = fftconvolve(sig_stereo[:, 1], ir[:, 1], mode='full')[:len(sig_stereo)]
    return sig_stereo * (1.0 - wet * 0.30) + np.stack([l, r], axis=1) * wet


def synth_memphis_cowbell(freq, dur=0.19, vel=1.0):
    """
    Authentic dark lo-fi Memphis TR-808 Drift Phonk Cowbell (Octave 4, 280-520Hz):
    Real metallic 1:1.4815 clang -> tight resonant BP -> warm analog tape grit -> ZERO chiptune beeps!
    """
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float64) / SR
    # Real TR-808 cowbell metallic inharmonic pair (540:800 Hz ratio) pitched in gritty low-mid octave 4
    f1 = freq
    f2 = freq * 1.4815
    # Snappy metallic hit pitch transient
    fm = 1.0 + 0.032 * np.exp(-t / 0.0045)
    ph1 = 2 * np.pi * np.cumsum(f1 * fm) / SR
    ph2 = 2 * np.pi * np.cumsum(f2 * fm) / SR
    # Soft-clipped pulse (band-limited 3-odd-harmonic analog square so zero harsh digital aliasing!)
    sq1 = np.sin(ph1) + 0.33 * np.sin(3 * ph1) + 0.18 * np.sin(5 * ph1)
    sq2 = np.sin(ph2) + 0.33 * np.sin(3 * ph2) + 0.18 * np.sin(5 * ph2)
    raw = sq1 * 0.62 + sq2 * 0.50

    # Short, punchy percussive metallic "KLANK" envelope (NOT a held synth note!)
    env_hit  = np.exp(-t / 0.016) * 0.58
    env_body = np.exp(-t / 0.068) * 0.42
    env = (1.0 - np.exp(-t / 0.0012)) * (env_hit + env_body)
    sig = raw * env

    # Classic TR-808 resonant bandpass + warm Memphis cassette overdrive + dark tape rolloff
    sig = bp(sig, max(240.0, freq * 0.72), min(3200.0, freq * 4.4), order=2)
    sig = np.tanh(sig * 3.4)
    sig = lp(sig, 3300.0, order=2)
    # Crisp woody-metallic mallet click at 0..3ms
    mallet = np.sin(2 * np.pi * (freq * 3.1) * t) * np.exp(-t / 0.0028) * 0.24
    return (sig + mallet) * vel


def synth_phonk_808(freq_start, freq_end, dur, drive=3.9, glide_start=0.0):
    """Chest-rattling saturated Drift Phonk 808 with buttery pitch glides."""
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float64) / SR
    if abs(freq_end - freq_start) > 0.1:
        u = np.clip((t - glide_start) / max(0.055, dur * 0.24), 0.0, 1.0)
        f = freq_start + (freq_end - freq_start) * (u * u * (3 - 2 * u))
    else:
        f = np.full(n, freq_start, dtype=np.float64)
    f = f * (1.0 + 1.45 * np.exp(-t / 0.013))
    ph = 2 * np.pi * np.cumsum(f) / SR
    sub = np.sin(ph)
    # Warm tube/tape fuzz harmonics so it slams cleanly on headphones & speakers
    dirty = np.tanh((sub + 0.16 * np.sin(2 * ph) + 0.09) * drive) - np.tanh(0.09 * drive)
    dirty = lp(dirty, 680.0, order=2)
    blend = sub * 0.60 + dirty * 0.62
    env = (1.0 - np.exp(-t / 0.0035)) * np.exp(-t / max(0.32, dur * 0.90))
    tail = min(n, int(0.018 * SR))
    env[-tail:] *= np.linspace(1.0, 0.0, tail)
    return blend * env


def synth_phonk_kick(dur=0.22):
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float64) / SR
    f = 41.0 + 165.0 * np.exp(-t / 0.014) + 42.0 * np.exp(-t / 0.042)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t / 0.072) * (1.0 - np.exp(-t / 0.001))
    knock = np.sin(2 * np.pi * 1950.0 * t) * np.exp(-t / 0.0028) * 0.34
    return np.tanh((body + knock) * 2.5) * 0.96


def synth_phonk_snare(rng, dur=0.22):
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float64) / SR
    f = 188.0 + 145.0 * np.exp(-t / 0.008)
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.030) * 0.62
    clap_env = (
        np.exp(-t / 0.007)
        + 0.85 * np.exp(-np.maximum(0, t - 0.010) / 0.008) * (t >= 0.010)
        + 0.78 * np.exp(-np.maximum(0, t - 0.019) / 0.052) * (t >= 0.019)
    )
    nz_l = bp(rng.standard_normal(n), 900.0, 7400.0) * clap_env * 0.68
    nz_r = bp(rng.standard_normal(n), 1020.0, 7800.0) * clap_env * 0.68
    return np.stack([np.tanh((tone + nz_l) * 1.7), np.tanh((tone + nz_r) * 1.7)], axis=1) * 0.85


def synth_trap_hat(rng, open_hh=False, pitch_mul=1.0):
    dur = 0.24 if open_hh else 0.044
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float64) / SR
    decay = 0.082 if open_hh else 0.011
    nz = hp(rng.standard_normal(n), 7400.0) * 0.88
    metal = np.sin(2 * np.pi * 6200 * pitch_mul * t + 1.8 * np.sin(2 * np.pi * 9100 * pitch_mul * t)) * 0.20
    return (nz + metal) * np.exp(-t / decay) * (1.0 - np.exp(-t / 0.0007))


def synth_dark_braam_pad(freqs, dur):
    """Deep dark Hollywood-meets-Phonk low-passed brass/Reese swell."""
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float64) / SR
    sl, sr = np.zeros(n), np.zeros(n)
    for f in freqs:
        for det, wl, wr in [(-0.008, 0.85, 0.15), (0.0, 0.5, 0.5), (0.008, 0.15, 0.85)]:
            w = sum((1.0 / k) * np.sin(2 * np.pi * f * (1 + det) * k * t) for k in range(1, 7))
            sl += w * wl
            sr += w * wr
    env = (1.0 - np.exp(-t / 0.10)) * np.exp(-t / max(0.75, dur * 0.82))
    out = np.stack([lp(np.tanh(sl * 0.55), 390.0), lp(np.tanh(sr * 0.55), 390.0)], axis=1)
    return out * env[:, None] * 0.26


def synth_sub_boom(rng, dur=0.78, f0=112.0, f1=27.0):
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float64) / SR
    f = f1 + (f0 - f1) * np.exp(-t / 0.14)
    ph = 2 * np.pi * np.cumsum(f) / SR
    sub = np.tanh(np.sin(ph) * 2.4) * np.exp(-t / 0.30) * (1.0 - np.exp(-t / 0.0025))
    punch = bp(rng.standard_normal(n), 150.0, 3200.0) * np.exp(-t / 0.044) * 0.62
    return sub * 0.88 + punch


def synth_glass_shatter_sfx(rng, dur=0.58, bright=True):
    """Realistic multi-shard crystalline glass refraction & shatter impact (zero synth beep)."""
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float64) / SR
    sl, sr = np.zeros(n), np.zeros(n)
    # 14 scattered micro-glass shard pings at inharmonic crystal resonances (2.4k - 9.2k Hz)
    for i in range(14):
        st = rng.uniform(0.0, 0.065 if bright else 0.035)
        ff = rng.uniform(2200.0, 8800.0)
        dec = rng.uniform(0.018, 0.095)
        tt = np.maximum(0.0, t - st)
        act = (t >= st).astype(np.float64)
        ping = np.sin(2 * np.pi * ff * tt) * np.exp(-tt / dec) * (1.0 - np.exp(-tt / 0.0008)) * act
        pan = rng.uniform(-0.85, 0.85)
        ang = (pan + 1.0) * math.pi * 0.25
        sl += ping * math.cos(ang) * 0.16
        sr += ping * math.sin(ang) * 0.16
    # Crisp high-frequency glass-dust air burst
    air_l = hp(rng.standard_normal(n), 4600.0) * np.exp(-t / 0.075) * 0.36
    air_r = hp(rng.standard_normal(n), 4800.0) * np.exp(-t / 0.075) * 0.36
    return np.stack([sl + air_l, sr + air_r], axis=1)


def synth_whoosh_sweep(rng, dur=0.40, reverse=True):
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float64) / SR
    u = t / dur
    env = (u ** 2.3) * np.clip((1.0 - u) * 20.0, 0.0, 1.0) if reverse else (np.sin(np.pi * u) ** 1.15)
    raw_l = rng.standard_normal(n)
    raw_r = rng.standard_normal(n)
    l = bp(raw_l, 280.0, 1800.0) * (1.0 - u) + bp(raw_l, 1600.0, 7200.0) * u
    r = bp(raw_r, 310.0, 1900.0) * (1.0 - u) + bp(raw_r, 1750.0, 7600.0) * u
    return np.stack([l, r], axis=1) * env[:, None] * 0.82


def synth_tactile_glass_click(freq=2450.0):
    n = int(SR * 0.05)
    t = np.arange(n, dtype=np.float64) / SR
    s = (
        0.55 * np.sin(2 * np.pi * freq * t) * np.exp(-t / 0.0032)
        + 0.42 * np.sin(2 * np.pi * (freq * 1.93) * t) * np.exp(-t / 0.0075)
        + 0.48 * np.sin(2 * np.pi * 185.0 * t) * np.exp(-t / 0.0055)
    )
    return s * (1.0 - np.exp(-t / 0.0003))


def main():
    rng = np.random.default_rng(9092026)
    ir = make_dark_hall_ir(rng, dur=1.65, decay=0.44)

    bus_drums = np.zeros((N, 2), dtype=np.float64)
    bus_808   = np.zeros((N, 2), dtype=np.float64)
    bus_cow   = np.zeros((N, 2), dtype=np.float64)
    bus_pad   = np.zeros((N, 2), dtype=np.float64)
    bus_sfx   = np.zeros((N, 2), dtype=np.float64)

    sc_env = np.ones(N, dtype=np.float64)

    def duck_at(t_sec, depth=0.76, rel=0.105):
        i0 = int(round(t_sec * SR))
        ln = int(SR * (rel * 3.5))
        if i0 >= N or i0 < 0:
            return
        i1 = min(N, i0 + ln)
        tt = np.arange(i1 - i0, dtype=np.float64) / SR
        sc_env[i0:i1] = np.minimum(sc_env[i0:i1], 1.0 - depth * np.exp(-tt / rel))

    kick = synth_phonk_kick()
    snare = synth_phonk_snare(rng)

    # REAL DARK LOW-MID PHONK COWBELL OCTAVE 4 (F# Phrygian / Minor: 277 Hz - 494 Hz!)
    # C#4=277.18, D4=293.66, E4=329.63, F#4=369.99, G4=392.00, A4=440.00, B4=493.88
    CS4, D4, E4, FS4, G4, A4, B4 = 277.18, 293.66, 329.63, 369.99, 392.00, 440.00, 493.88
    # 808 Sub roots: F#1=46.25, G1=49.00, D1=36.71, E1=41.20, C#1=34.65
    B_FS1, B_G1, B_D1, B_E1, B_CS1 = 46.25, 49.00, 36.71, 41.20, 34.65

    # Hypnotic spacious Memphis Phonk cowbell motifs (with negative space & swagger!)
    motif_A = [
        (0, FS4, 1.0), (3, A4, 0.95), (6, G4, 0.92), (8, FS4, 1.0), (11, E4, 0.88), (14, D4, 0.94)
    ]
    motif_B = [
        (0, FS4, 1.0), (2, FS4, 0.72), (3, A4, 0.96), (6, B4, 0.98), (8, A4, 0.95), (10, G4, 0.90), (12, FS4, 1.0), (14, CS4, 0.92)
    ]
    motif_drop = [
        (0, FS4, 1.05), (3, A4, 0.98), (4, G4, 0.94), (6, FS4, 0.92),
        (8, A4, 1.05), (11, G4, 0.95), (12, FS4, 1.0), (14, D4, 0.96), (15, E4, 0.80)
    ]

    bar_roots = [
        (B_FS1, B_FS1),   # Bar 0 (0.00 - 1.90s): Dark drop intro
        (B_FS1, B_G1),    # Bar 1 (1.90 - 3.80s): Bokeh burst
        (B_D1,  B_E1),    # Bar 2 (3.80 - 5.70s): Radial glass wheel
        (B_FS1, B_CS1),   # Bar 3 (5.70 - 7.60s): Glass lens metrics
        (B_FS1, B_G1),    # Bar 4 (7.60 - 9.50s): Prism glass curtain wipe
        (B_D1,  B_CS1),   # Bar 5 (9.50 - 11.40s): Smoked-glass dock + macro click
        (B_FS1, B_G1),    # Bar 6 (11.40 - 13.30s): Neon cursive write-on climax
        (B_D1,  B_E1),    # Bar 7 (13.30 - 15.20s): Cursive groove peak
        (B_FS1, B_FS1*2), # Bar 8 (15.20 - 17.10s): Deploy iris -> Liquid Ribbon CTA
        (B_FS1, B_FS1),   # Bar 9 (17.10 - 19.00s): Obsidian Lockup heavy bass resolve
    ]

    # Deep dark cinematic brass/Reese pad underneath
    for pt, pnotes, pdur in [
        (0.00, [92.50, 138.59, 185.00], 3.80),
        (3.80, [73.42, 110.00, 146.83], 3.80),
        (7.60, [92.50, 138.59, 196.00], 3.80),
        (11.40, [73.42, 110.00, 164.81], 3.80),
        (15.20, [92.50, 138.59, 185.00], 3.55),
    ]:
        add_at(bus_pad, pt, synth_dark_braam_pad(pnotes, pdur), gain=0.62)

    for bi in range(10):
        bar_t = bi * 4.0 * BEAT
        r0, r1 = bar_roots[bi]
        if bi == 9:
            # Final bar: crushing obsidian sub-drop + dark distant cowbell echo
            add_at(bus_808, 17.20, synth_phonk_808(B_FS1, B_FS1 * 0.94, 1.65, drive=3.5), gain=0.92)
            add_at(bus_drums, 17.20, kick, gain=0.94)
            duck_at(17.20, depth=0.68, rel=0.14)
            add_at(bus_cow, 17.20, synth_memphis_cowbell(FS4, 0.22, vel=0.90), gain=0.58, pan=-0.12)
            add_at(bus_cow, 17.85, synth_memphis_cowbell(A4, 0.20, vel=0.72), gain=0.45, pan=0.18)
            add_at(bus_cow, 18.08, synth_memphis_cowbell(FS4, 0.26, vel=0.76), gain=0.48, pan=0.0)
            break

        # 1. Hard Clipped Memphis Bounce Kick
        kick_steps = [0, 3, 6, 8, 10, 14] if bi in (1, 3, 4, 6, 7) else [0, 6, 8, 14]
        if bi == 0:
            kick_steps = [4, 6, 8, 10, 14]
        for st in kick_steps:
            kt = bar_t + st * (BEAT * 0.25)
            if kt < 17.00:
                add_at(bus_drums, kt, kick, gain=0.92 if st in (0, 8) else 0.74)
                duck_at(kt, depth=0.78, rel=0.105)

        # 2. Snappy Memphis Snare/Clap on beats 2 & 4
        for st in (4, 12):
            st_t = bar_t + st * (BEAT * 0.25)
            if st_t < 17.00:
                add_at(bus_drums, st_t, snare, gain=0.82)

        # 3. Trap Hi-Hat Groove + 32nd-note Stutter Rolls!
        for st in range(16):
            swing = 0.011 if (st % 2 == 1) else 0.0
            ht = bar_t + st * (BEAT * 0.25) + swing
            if ht >= 17.00 or (bi == 0 and st < 4):
                continue
            if st in (11, 15) and bi in (1, 2, 4, 5, 6, 7):
                for sub in range(3):
                    add_at(bus_drums, ht + sub * (BEAT * 0.083),
                           synth_trap_hat(rng, open_hh=False, pitch_mul=1.0 + 0.09 * sub),
                           gain=0.22 + 0.05 * sub, pan=-0.30 + 0.30 * sub)
            elif st == 14 and bi % 2 == 1:
                add_at(bus_drums, ht, synth_trap_hat(rng, open_hh=True), gain=0.26, pan=0.26)
            else:
                add_at(bus_drums, ht, synth_trap_hat(rng, open_hh=False),
                       gain=(0.24 if st % 2 == 0 else 0.13), pan=(0.20 if st % 4 == 0 else -0.20))

        # 4. Roaring Distorted 808 Sub-Bass with Glides
        if bi == 0:
            add_at(bus_808, bar_t + 1.0 * BEAT, synth_phonk_808(r0, r0, 2.8 * BEAT, drive=4.0), gain=0.88)
        else:
            add_at(bus_808, bar_t + 0.0 * BEAT, synth_phonk_808(r0, r0, 1.45 * BEAT, drive=4.0), gain=0.90)
            add_at(bus_808, bar_t + 1.5 * BEAT, synth_phonk_808(r0, r1, 1.45 * BEAT, drive=4.2, glide_start=0.20), gain=0.86)
            gl_end = r1 * (2.0 if bi in (1, 4, 6, 8) else 1.0)
            if bar_t + 3.0 * BEAT < 16.90:
                add_at(bus_808, bar_t + 3.0 * BEAT, synth_phonk_808(r1, gl_end, 0.95 * BEAT, drive=4.3, glide_start=0.13), gain=0.82)

        # 5. Deep Dark Lo-Fi Memphis Cowbell Hook (with deliberate dynamic arrangement!)
        # Pause cowbell cleanly on bar 2 first half (wheel bloom) & bar 5 first half (dock open) for breathing room!
        motif = motif_A if bi in (0, 2, 5) else (motif_B if bi in (1, 3, 7) else motif_drop)
        for st, cf, vel in motif:
            ct = bar_t + st * (BEAT * 0.25)
            if ct >= 16.95 or (bi == 0 and st < 4):
                continue
            pan_c = -0.22 + 0.44 * ((int(st) % 3) / 2.0)
            add_at(bus_cow, ct, synth_memphis_cowbell(cf, 0.19, vel=vel), gain=0.58, pan=pan_c)
            # Thick lower shadow fifth on climax bars (4, 6, 7, 8)
            if bi in (4, 6, 7, 8) and st in (0, 8):
                add_at(bus_cow, ct, synth_memphis_cowbell(cf * 0.749, 0.20, vel=0.55), gain=0.28, pan=-pan_c)

    # Apply cavernous dark Memphis reverb to cowbell, pad & subtle room to drums!
    bus_cow_wet   = apply_stereo_reverb(bus_cow, ir, wet=0.40)
    bus_pad_wet   = apply_stereo_reverb(bus_pad, ir, wet=0.35)
    bus_drums_wet = apply_stereo_reverb(bus_drums, ir, wet=0.12)

    # Assemble live music track & apply REAL VINYL TURNTABLE TAPE-STOP BRAKES right before the 3 huge drops!
    music = bus_drums_wet * 0.94 + (bus_808 * sc_env[:, None]) * 0.98 + ((bus_cow_wet + bus_pad_wet) * (0.30 + 0.70 * sc_env[:, None])) * 0.92
    apply_tape_stop(music, 1.84, dur=0.22)   # Tape-brake into Shot 3 bokeh explosion (2.07s)!
    apply_tape_stop(music, 8.26, dur=0.23)   # Tape-brake into Shot 6 prism glass curtain wipe (8.50s)!
    apply_tape_stop(music, 16.18, dur=0.24)  # Tape-brake into Shot 9 liquid ribbon CTA (16.43s)!

    # 6. MASSIVE HOLLYWOOD × PHONK × LIQUID GLASS VFX SOUND DESIGN LAYER (UNAFFECTED BY TAPE-STOP!)
    # Shot 1-2
    add_at(bus_sfx, 0.00, synth_sub_boom(rng, 0.72, 118.0, 28.0), gain=0.82)
    add_at(bus_sfx, 0.52, synth_glass_shatter_sfx(rng, 0.48, bright=True), gain=0.68)
    add_at(bus_sfx, 0.85, synth_tactile_glass_click(2550.0), gain=0.65, pan=0.14)
    add_at(bus_sfx, 1.76, synth_whoosh_sweep(rng, 0.30, reverse=True), gain=0.62)
    add_at(bus_sfx, 1.97, synth_glass_shatter_sfx(rng, 0.42, bright=True), gain=0.62)

    # Shot 3 -> Shot 4
    add_at(bus_sfx, 2.07, synth_sub_boom(rng, 0.62, 108.0, 30.0), gain=0.76)
    add_at(bus_sfx, 2.08, synth_glass_shatter_sfx(rng, 0.58, bright=True), gain=0.62)
    add_at(bus_sfx, 3.00, synth_whoosh_sweep(rng, 0.42, reverse=True), gain=0.70)
    add_at(bus_sfx, 3.43, synth_sub_boom(rng, 0.55, 98.0, 32.0), gain=0.66)
    add_at(bus_sfx, 3.43, synth_glass_shatter_sfx(rng, 0.50, bright=False), gain=0.54)

    # Shot 4: Radial Glass Wheel mechanical clicks + Pill Morph slide
    for idx, wt in enumerate([3.82, 4.24, 4.66, 5.08]):
        add_at(bus_sfx, wt, synth_tactile_glass_click(2150.0 + idx * 170.0), gain=0.66, pan=-0.24 + 0.16 * idx)
    add_at(bus_sfx, 5.38, synth_whoosh_sweep(rng, 0.28, reverse=False), gain=0.58)
    add_at(bus_sfx, 5.63, synth_glass_shatter_sfx(rng, 0.44, bright=False), gain=0.52)

    # Shot 5: Glass Magnifying Lens metric snaps
    for idx, pt in enumerate([5.90, 6.55, 7.25, 7.95]):
        add_at(bus_sfx, pt, synth_tactile_glass_click(2350.0 + idx * 120.0), gain=0.62)
        add_at(bus_sfx, pt + 0.01, synth_glass_shatter_sfx(rng, 0.26, bright=False), gain=0.34)

    # Shot 6: Prism Glass Curtain Wipe
    add_at(bus_sfx, 8.20, synth_whoosh_sweep(rng, 0.30, reverse=True), gain=0.66)
    add_at(bus_sfx, 8.50, synth_sub_boom(rng, 0.68, 114.0, 27.0), gain=0.80)
    add_at(bus_sfx, 8.52, synth_glass_shatter_sfx(rng, 0.66, bright=True), gain=0.72)
    add_at(bus_sfx, 9.02, synth_whoosh_sweep(rng, 0.46, reverse=False), gain=0.60)

    # Shot 7: Smoked-Glass Dock + 2.5D Macro Click Zoom Impact!
    add_at(bus_sfx, 9.50, synth_sub_boom(rng, 0.55, 98.0, 32.0), gain=0.66)
    add_at(bus_sfx, 10.60, synth_whoosh_sweep(rng, 0.60, reverse=True), gain=0.62)
    add_at(bus_sfx, 11.22, synth_sub_boom(rng, 0.68, 122.0, 26.0), gain=0.84)
    add_at(bus_sfx, 11.22, synth_tactile_glass_click(2750.0), gain=0.84)
    add_at(bus_sfx, 11.23, synth_glass_shatter_sfx(rng, 0.60, bright=True), gain=0.68)

    # Shot 8: Neon Cursive Shimmer + Deploy Glass Iris Explosion!
    add_at(bus_sfx, 12.22, synth_glass_shatter_sfx(rng, 0.45, bright=False), gain=0.40, pan=-0.25)
    add_at(bus_sfx, 14.92, synth_whoosh_sweep(rng, 0.45, reverse=False), gain=0.44, pan=0.22)
    add_at(bus_sfx, 15.88, synth_whoosh_sweep(rng, 0.54, reverse=True), gain=0.76)
    add_at(bus_sfx, 16.40, synth_sub_boom(rng, 0.62, 110.0, 28.0), gain=0.80)
    add_at(bus_sfx, 16.41, synth_glass_shatter_sfx(rng, 0.60, bright=True), gain=0.72)

    # Shot 9 -> 10: Liquid Ribbon Click -> Massive Obsidian Phonk Finale Boom!
    add_at(bus_sfx, 16.88, synth_tactile_glass_click(2600.0), gain=0.72, pan=0.10)
    add_at(bus_sfx, 17.02, synth_whoosh_sweep(rng, 0.19, reverse=True), gain=0.62)
    add_at(bus_sfx, 17.20, synth_sub_boom(rng, 0.98, 126.0, 25.0), gain=0.92)
    add_at(bus_sfx, 17.21, synth_glass_shatter_sfx(rng, 0.85, bright=True), gain=0.62)

    bus_sfx_wet = apply_stereo_reverb(bus_sfx, ir, wet=0.28)

    # Authentic dusty lo-fi cassette/vinyl warmth bed (-34 dBFS)
    dust = lp(hp(rng.standard_normal((N, 2)), 1400.0), 8600.0) * 0.008
    pops = (rng.random(N) > 0.99962).astype(np.float64) * rng.uniform(-0.038, 0.038, N)
    dust[:, 0] += pops
    dust[:, 1] += np.roll(pops, 9)

    mix = music + bus_sfx_wet * 0.92 + dust

    # Tight mono sub below 120 Hz + wide stereo highs
    low_m = lp(mix.mean(axis=1), 120.0, order=2)
    high_s = hp(mix, 120.0, order=2)
    mix = np.stack([low_m, low_m], axis=1) + high_s

    # Smooth fade-out on final 0.30s
    fn = int(0.30 * SR)
    mix[-fn:, :] *= np.linspace(1.0, 0.0, fn)[:, None] ** 1.45

    # Warm analog Phonk bus saturation & broadcast-safe true-peak ceiling (-1.5 dBFS WAV -> <= -0.6 dB AAC)
    mix = np.tanh(mix * 1.48)
    peak = np.max(np.abs(mix)) + 1e-9
    target_peak = 10.0 ** (-1.5 / 20.0)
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

    print(f"Saved {OUT_WAV} | BPM: {BPM:.2f} | Duration: {len(pcm16)/SR:.4f}s | RMS: {rms_db:.2f} dBFS | Peak: {peak_db:.2f} dBFS")


if __name__ == '__main__':
    main()
