import os
import math
import wave
import numpy as np

SR = 48000
BPM = 108.0
BEAT = 60.0 / BPM           # 0.555556s
DURATION = 20.0 * BEAT      # 11.111111s = exact 667 frames @ 60fps
N_SAMPLES = int(round(DURATION * SR))

OUT_DIR = r"C:\Users\FATHUR\.gemini\antigravity\brain\1954b40c-e418-4f27-9f32-8ff40532e768\scratch\optimum_kinetic_3d_60fps"
os.makedirs(OUT_DIR, exist_ok=True)
OUT_WAV = os.path.join(OUT_DIR, "optimum_v3_cinematic_bass_48k.wav")


def add_st(buf, t_sec, sig_l, sig_r=None, gain=1.0):
    if sig_r is None:
        sig_r = sig_l
    i0 = int(round(t_sec * SR))
    if i0 >= N_SAMPLES:
        return
    i1 = min(N_SAMPLES, i0 + len(sig_l))
    s0 = max(0, -i0)
    d0 = max(0, i0)
    n = i1 - d0
    if n <= 0:
        return
    buf[d0:d0+n, 0] += sig_l[s0:s0+n] * gain
    buf[d0:d0+n, 1] += sig_r[s0:s0+n] * gain


def fft_filter(x, f_lo=0.0, f_hi=22000.0, order=4):
    n = len(x)
    X = np.fft.rfft(x)
    freqs = np.fft.rfftfreq(n, 1.0 / SR)
    mask = np.ones_like(freqs)
    if f_lo > 0.0:
        mask *= 1.0 / (1.0 + (f_lo / np.maximum(freqs, 1e-3)) ** order)
    if f_hi < SR * 0.49:
        mask *= 1.0 / (1.0 + (freqs / max(f_hi, 1.0)) ** order)
    return np.fft.irfft(X * mask, n=n)


def add_stereo_reverb(sig_l, sig_r, wet=0.28, rt60=1.2):
    """Clean lush concert-hall stereo feedback-delay reverb (warm, silky, zero metallic ring!)."""
    n = len(sig_l)
    out_l = sig_l.copy()
    out_r = sig_r.copy()
    # Early + diffuse prime-millisecond reflections
    taps_l = [(0.023, 0.34), (0.041, 0.28), (0.067, 0.22), (0.103, 0.18), (0.149, 0.14), (0.211, 0.10), (0.293, 0.07)]
    taps_r = [(0.029, 0.34), (0.047, 0.28), (0.073, 0.22), (0.109, 0.18), (0.157, 0.14), (0.223, 0.10), (0.307, 0.07)]
    rev_l = np.zeros(n, dtype=np.float64)
    rev_r = np.zeros(n, dtype=np.float64)
    for d_s, g in taps_l:
        sh = int(d_s * SR)
        if sh < n:
            rev_l[sh:] += sig_l[:-sh] * g + sig_r[:-sh] * (g * 0.35)
    for d_s, g in taps_r:
        sh = int(d_s * SR)
        if sh < n:
            rev_r[sh:] += sig_r[:-sh] * g + sig_l[:-sh] * (g * 0.35)
    # Warm high-damping filter on reverb tail (real dark studio space!)
    rev_l = fft_filter(rev_l, 140.0, 4200.0, order=2)
    rev_r = fft_filter(rev_r, 140.0, 4200.0, order=2)
    return out_l + rev_l * wet, out_r + rev_r * wet


def saw_wave(phase):
    return 2.0 * ((phase / (2.0 * math.pi)) % 1.0) - 1.0


def synth_analog_kick(dur=0.30):
    """Deep, tight, modern luxury club/trailer kick (warm punch, zero harsh click)."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f = 42.0 + 112.0 * np.exp(-t * 38.0)
    ph = 2.0 * math.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t * 10.5)
    punch = np.sin(2.0 * math.pi * 240.0 * t) * np.exp(-t * 85.0) * 0.32
    top = fft_filter(np.sin(2.0 * math.pi * 1250.0 * t) * np.exp(-t * 210.0), 300.0, 3200.0) * 0.18
    sig = np.tanh((body + punch + top) * 1.35) * (1.0 - np.exp(-t * 600.0))
    return sig * 0.90


def synth_cinematic_snare(rng, dur=0.28):
    """Tight layered modern dark-pop/trap snare-clap with warm room tail."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    body = np.sin(2.0 * math.pi * (175.0 + 55.0 * np.exp(-t * 50.0)) * t) * np.exp(-t * 24.0) * 0.45
    n_l = fft_filter(rng.normal(0.0, 1.0, n), 750.0, 7800.0, order=3)
    n_r = fft_filter(rng.normal(0.0, 1.0, n), 750.0, 7800.0, order=3)
    env = np.exp(-t * 18.0) + 0.55 * np.exp(-np.maximum(0.0, t - 0.012) * 24.0) * (t >= 0.012)
    l = np.tanh((body + n_l * env * 0.36) * 1.25) * 0.78
    r = np.tanh((body + n_r * env * 0.36) * 1.25) * 0.78
    return l, r


def synth_silky_hat(rng, open_hat=False):
    dur = 0.22 if open_hat else 0.055
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    noise = fft_filter(rng.normal(0.0, 1.0, n), 6500.0, 14500.0, order=4)
    env = (1.0 - np.exp(-t * 700.0)) * np.exp(-t * (13.0 if open_hat else 62.0))
    return noise * env * (0.28 if open_hat else 0.20)


def synth_reese_sub_chord(freq_bass, dur, cutoff_base=340.0, cutoff_peak=950.0):
    """Rich, warm, wide stereo analog Reese bass (Cyberpunk / Trailer / Esports luxury sound!)."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    # Clean mono sub sine foundation (rock-solid low end!)
    sub = np.sin(2.0 * math.pi * freq_bass * t) * 0.62
    # Warm stereo detuned analog saws 1 octave up
    l = np.zeros(n, dtype=np.float64)
    r = np.zeros(n, dtype=np.float64)
    for det, pan in [(-0.006, 0.20), (-0.002, 0.40), (0.002, 0.60), (0.006, 0.80)]:
        ph = 2.0 * math.pi * (freq_bass * 2.0 * (1.0 + det)) * t
        sw = saw_wave(ph)
        l += sw * (1.0 - pan)
        r += sw * pan
    # Warm analog lowpass filter -> silky dark bass growl (ZERO harsh buzz!)
    l = fft_filter(l * 0.28, 65.0, cutoff_peak, order=4)
    r = fft_filter(r * 0.28, 65.0, cutoff_peak, order=4)
    l = fft_filter(l, 50.0, cutoff_base + (cutoff_peak - cutoff_base) * 0.5, order=2)
    r = fft_filter(r, 50.0, cutoff_base + (cutoff_peak - cutoff_base) * 0.5, order=2)
    env = (1.0 - np.exp(-t * 32.0)) * np.clip((dur - t) / 0.06, 0.0, 1.0)
    return (sub + l) * env * 0.65, (sub + r) * env * 0.65


def synth_trailer_brass_stab(freqs, dur=1.25):
    """Warm cinematic low-brass / Hans-Zimmer style dark chord stab (huge cinema gravitas!)."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    l = np.zeros(n, dtype=np.float64)
    r = np.zeros(n, dtype=np.float64)
    for idx, f0 in enumerate(freqs):
        for det, pan in [(-0.0045, 0.25), (0.0, 0.50), (0.0045, 0.75)]:
            ph = 2.0 * math.pi * (f0 * (1.0 + det)) * t
            # Rich warm brass harmonics (saw + triangle blend)
            s = 0.65 * saw_wave(ph) + 0.35 * np.sin(ph)
            l += s * (1.0 - pan)
            r += s * pan
    l = fft_filter(l, 90.0, 1450.0, order=4)
    r = fft_filter(r, 90.0, 1450.0, order=4)
    env = (1.0 - np.exp(-t * 16.0)) * np.exp(-t * 1.9) * np.clip((dur - t) / 0.12, 0.0, 1.0)
    amp = 0.16 / max(1, len(freqs) * 0.45)
    return np.tanh(l * amp * 1.4) * env, np.tanh(r * amp * 1.4) * env


def synth_glass_ambient_arp(freq_hz, dur=0.58):
    """Silky, atmospheric electric-piano / dark-glass bell pluck (clean, modern, NEVER chiptune!)."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    # Pure sine + gentle 2nd/3rd warm Rhodes harmonics with soft pitch chorus
    s_l = (
        np.sin(2.0 * math.pi * freq_hz * t) * 0.65 +
        np.sin(2.0 * math.pi * freq_hz * 2.0 * t) * 0.22 * np.exp(-t * 7.5) +
        np.sin(2.0 * math.pi * freq_hz * 3.0 * t) * 0.08 * np.exp(-t * 14.0)
    )
    s_r = (
        np.sin(2.0 * math.pi * (freq_hz * 1.0025) * t + 0.4) * 0.65 +
        np.sin(2.0 * math.pi * (freq_hz * 2.003) * t) * 0.22 * np.exp(-t * 7.5) +
        np.sin(2.0 * math.pi * (freq_hz * 3.004) * t) * 0.08 * np.exp(-t * 14.0)
    )
    env = (1.0 - np.exp(-t * 220.0)) * np.exp(-t * 4.2) * np.clip((dur - t) / 0.05, 0.0, 1.0)
    return s_l * env * 0.24, s_r * env * 0.24


def synth_air_whoosh(rng, dur=0.55, rise=True):
    """Silky cinematic air-sweep transition whoosh (smooth low-mid swoosh, ZERO harsh laser pew!)."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    u = t / dur
    nl = fft_filter(rng.normal(0.0, 1.0, n), 180.0, 2600.0, order=3)
    nr = fft_filter(rng.normal(0.0, 1.0, n), 200.0, 2800.0, order=3)
    env = (u ** 1.8) * (1.0 - u) ** 0.7 if rise else (1.0 - u) ** 1.9 * (1.0 - np.exp(-t * 80.0))
    env = env / max(float(np.max(env)), 1e-6)
    return nl * env * 0.42, nr * env * 0.42


def synth_cinematic_boom(dur=1.25, f0=92.0, f1=34.0):
    """Deep luxury cinema sub-impact drop."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 8.5)
    ph = 2.0 * math.pi * np.cumsum(f) / SR
    sig = (np.sin(ph) + 0.18 * np.sin(2.0 * ph)) * (1.0 - np.exp(-t * 160.0)) * np.exp(-t * 2.8)
    fade = np.clip((dur - t) / 0.10, 0.0, 1.0)
    return np.tanh(sig * 1.45) * fade * 0.80


def build():
    rng = np.random.default_rng(3088)
    mix = np.zeros((N_SAMPLES, 2), dtype=np.float64)
    mel_l = np.zeros(N_SAMPLES, dtype=np.float64)
    mel_r = np.zeros(N_SAMPLES, dtype=np.float64)
    t_all = np.arange(N_SAMPLES, dtype=np.float64) / SR

    # 1. PROGRESSION IN D MINOR (Luxury Dark Electronic / Cinematic Bass-Trap)
    # Bar 1 (0..4 beats): Dm (D1=36.71Hz) | Bar 2 (4..8): Bb (Bb0/Bb1=58.27Hz)
    # Bar 3 (8..12): Gm (G1=49.00Hz)      | Bar 4 (12..16): A7sus/C (C2=65.41Hz -> A1=55.00Hz)
    # Bar 5 (16..20): Dm Resolve + Luxury Outro!
    chords = [
        (0.0,  4.0, 36.71, [146.83, 220.00, 261.63, 349.23]),  # Dm7
        (4.0,  4.0, 58.27, [116.54, 174.61, 220.00, 293.66]),  # Bbmaj7
        (8.0,  4.0, 49.00, [196.00, 233.08, 293.66, 349.23]),  # Gm7
        (12.0, 2.0, 65.41, [130.81, 196.00, 261.63, 329.63]),  # C
        (14.0, 2.0, 55.00, [110.00, 164.81, 220.00, 329.63]),  # Asus/A
        (16.0, 4.0, 36.71, [146.83, 220.00, 293.66, 349.23]),  # Dm9 Resolve!
    ]
    for b0, blen, fb, br_notes in chords:
        rl, rr = synth_reese_sub_chord(fb, blen * BEAT, cutoff_base=280.0, cutoff_peak=820.0)
        add_st(mix, b0 * BEAT, rl, rr, gain=0.88)
        # Warm cinematic trailer low-brass swell on each bar change!
        bl, br = synth_trailer_brass_stab(br_notes, dur=min(1.65, blen * BEAT))
        add_st(mel_l[:, None].repeat(2, axis=1) if False else mix, b0 * BEAT, bl, br, gain=0.85)

    # 2. CLEAN MODERN GLASSY AMBIENT ARPEGGIO (Moody, smooth, hypnotic — zero harsh video-game bleeps!)
    # D minor 9 tones: D4=293.66, F4=349.23, A4=440.00, C5=523.25, D5=587.33, E5=659.25, F5=698.46, G5=783.99
    arp_notes = [
        (0.0,  293.66), (0.5, 440.00), (1.0, 523.25), (1.5, 587.33),
        (2.0,  659.25), (2.5, 587.33), (3.0, 523.25), (3.5, 440.00),
        (4.0,  349.23), (4.5, 440.00), (5.0, 587.33), (5.5, 698.46),
        (6.0,  659.25), (6.5, 587.33), (7.0, 440.00), (7.5, 349.23),
        (8.0,  392.00), (8.5, 466.16), (9.0, 587.33), (9.5, 698.46),
        (10.0, 783.99), (10.5, 698.46), (11.0, 587.33), (11.5, 466.16),
        (12.0, 523.25), (12.5, 659.25), (13.0, 783.99), (13.5, 659.25),
        (14.0, 440.00), (14.5, 587.33), (15.0, 659.25), (15.5, 783.99),
        (16.0, 587.33), (16.5, 659.25), (17.0, 698.46), (17.5, 880.00),
        (18.0, 587.33), (18.75, 440.00),
    ]
    for bp, f_hz in arp_notes:
        al, ar = synth_glass_ambient_arp(f_hz, dur=0.62)
        i0 = int(round(bp * BEAT * SR))
        i1 = min(N_SAMPLES, i0 + len(al))
        n = i1 - i0
        if n > 0:
            mel_l[i0:i1] += al[:n]
            mel_r[i0:i1] += ar[:n]

    # Lush concert-hall stereo reverb on ambient melody layer!
    mel_l, mel_r = add_stereo_reverb(mel_l, mel_r, wet=0.42)

    # Smooth sidechain pumping envelope locked to kick groove!
    sc_env = np.ones(N_SAMPLES, dtype=np.float64)
    kick_beats = [0.0, 1.0, 2.0, 2.75, 3.5, 4.0, 5.0, 6.0, 6.75, 7.5, 8.0, 9.0, 10.0, 10.75, 11.5, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0]
    for kb in kick_beats:
        k0 = int(round(kb * BEAT * SR))
        dk = int(0.18 * SR)
        k1 = min(N_SAMPLES, k0 + dk)
        if k1 > k0:
            u_k = np.linspace(0.0, 1.0, k1 - k0)
            sc_env[k0:k1] = np.minimum(sc_env[k0:k1], 0.35 + 0.65 * (u_k ** 1.4))

    mix[:, 0] = mix[:, 0] * sc_env + mel_l * (0.55 + 0.45 * sc_env)
    mix[:, 1] = mix[:, 1] * sc_env + mel_r * (0.55 + 0.45 * sc_env)

    # 3. TIGHT MODERN DRUMS (Clean punchy kick + silky snare-clap + smooth 16th hi-hats, stops cleanly at Beat 17.6 for luxury outro!)
    kick_s = synth_analog_kick()
    for kb in kick_beats:
        add_st(mix, kb * BEAT, kick_s, kick_s, gain=0.92)

    for sb in [1.0, 3.0, 5.0, 7.0, 9.0, 11.0, 13.0, 15.0, 17.0]:
        sl, sr = synth_cinematic_snare(rng)
        add_st(mix, sb * BEAT, sl, sr, gain=0.80)

    for step in range(0, 70):
        t_h = step * (BEAT / 4.0)
        if t_h > 9.72:
            break
        is_open = (step % 16 == 14)
        hat = synth_silky_hat(rng, open_hat=is_open)
        vel = 0.72 if (step % 4 == 0) else (0.48 if (step % 2 == 0) else 0.30)
        pan = 0.38 + 0.24 * math.sin(step * 0.65)
        add_st(mix, t_h, hat * (1.0 - pan) * 1.35, hat * pan * 1.35, gain=vel)

    # 4. SILKY CINEMATIC AIR WHOOSHES & SUB-BOOMS (ZERO cheap pew-pew video-game laser zaps!)
    for tw, is_r, g in [(0.00, False, 0.55), (1.28, True, 0.72), (2.78, True, 0.78), (4.35, True, 0.65),
                        (5.78, True, 0.78), (7.58, True, 0.72), (8.62, True, 0.78), (9.65, True, 0.70)]:
        wl, wr = synth_air_whoosh(rng, dur=0.48, rise=is_r)
        add_st(mix, tw, wl, wr, gain=g)

    for tb, g in [(0.65, 0.62), (1.55, 0.70), (4.45, 0.68), (5.90, 0.82), (6.65, 0.72), (8.75, 0.80), (9.80, 0.94)]:
        bm = synth_cinematic_boom(dur=1.15 if tb >= 9.5 else 0.72)
        add_st(mix, tb, bm, bm, gain=g)

    # Shimmering crystalline bell chord on Outro Logo Reveal (9.82s -> 11.11s)
    for f_c, off_t in [(587.33, 0.00), (880.00, 0.08), (1046.50, 0.16), (1174.66, 0.24)]:
        cl, cr = synth_glass_ambient_arp(f_c, dur=1.25)
        cl, cr = add_stereo_reverb(cl, cr, wet=0.55)
        add_st(mix, 9.82 + off_t, cl, cr, gain=0.72)

    # 5. MASTERING (DC removal, warm analog saturation, -8.5 dBFS RMS, -1.0 dBFS True Peak brickwall)
    mix -= np.mean(mix, axis=0, keepdims=True)
    mix = np.tanh(mix * 1.15) / np.tanh(1.15)
    rms = float(np.sqrt(np.mean(mix ** 2)))
    mix *= (10.0 ** (-8.5 / 20.0)) / max(rms, 1e-6)
    lim_ceil = 0.89125
    pk = np.max(np.abs(mix), axis=1)
    if np.any(pk > lim_ceil):
        raw_g = np.minimum(1.0, lim_ceil / np.maximum(pk, 1e-6))
        # Fast smooth gain envelope
        sm_g = fft_filter(raw_g, 0.0, 45.0, order=2)
        g_fin = np.minimum(raw_g, np.clip(sm_g, 0.05, 1.0))
        mix *= g_fin[:, None]
    mix = np.clip(mix, -lim_ceil, lim_ceil)

    # Silky fade-in/out
    fi, fo = int(0.015 * SR), int(0.140 * SR)
    mix[:fi] *= np.linspace(0.0, 1.0, fi)[:, None]
    mix[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]

    rms_db = 20.0 * math.log10(max(1e-9, float(np.sqrt(np.mean(mix ** 2)))))
    pk_db = 20.0 * math.log10(max(1e-9, float(np.max(np.abs(mix)))))

    pcm = np.round(mix * 32767.0).astype(np.int16)
    with wave.open(OUT_WAV, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    print(f"DONE! V3 Cinematic Luxury Bass Master -> {OUT_WAV}")
    print(f"Duration: {DURATION:.4f}s | RMS: {rms_db:.2f} dBFS | Peak: {pk_db:.2f} dBFS")


if __name__ == "__main__":
    build()
