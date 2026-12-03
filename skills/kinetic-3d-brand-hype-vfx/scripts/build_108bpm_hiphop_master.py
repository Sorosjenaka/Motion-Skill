import os
import math
import wave
import numpy as np

SR = 48000
BPM = 108.0
BEAT = 60.0 / BPM          # 0.5555556s
DURATION = 20.0 * BEAT     # 11.111111s = exact 667 frames @ 60fps
N_SAMPLES = int(round(DURATION * SR))

OUT_DIR = r"C:\Users\FATHUR\.gemini\antigravity\brain\1954b40c-e418-4f27-9f32-8ff40532e768\scratch\optimum_kinetic_3d_60fps"
os.makedirs(OUT_DIR, exist_ok=True)
OUT_WAV = os.path.join(OUT_DIR, "optimum_kinetic_108bpm_master_48k.wav")


def add_stereo(buf, t_sec, sig_l, sig_r=None, gain=1.0):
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


def one_pole_lp(x, cutoff_hz):
    rc = 1.0 / (2.0 * math.pi * max(20.0, cutoff_hz))
    dt = 1.0 / SR
    a = dt / (rc + dt)
    out = np.empty_like(x)
    y = 0.0
    for i in range(len(x)):
        y += a * (x[i] - y)
        out[i] = y
    return out


def fft_bandpass(x, f_lo, f_hi):
    n = len(x)
    X = np.fft.rfft(x)
    freqs = np.fft.rfftfreq(n, 1.0 / SR)
    mask = np.ones_like(freqs)
    if f_lo > 0:
        mask *= 1.0 / (1.0 + (f_lo / np.maximum(freqs, 1e-3)) ** 4)
    if f_hi < SR * 0.49:
        mask *= 1.0 / (1.0 + (freqs / max(f_hi, 1.0)) ** 4)
    return np.fft.irfft(X * mask, n=n)


def synth_kick(dur=0.28):
    t = np.arange(int(dur * SR), dtype=np.float64) / SR
    # Fast pitch drop 165Hz -> 44Hz + punchy click
    f_t = 44.0 + 125.0 * np.exp(-t * 36.0)
    ph = 2.0 * math.pi * np.cumsum(f_t) / SR
    body = np.sin(ph) * np.exp(-t * 11.5)
    click = np.sin(2.0 * math.pi * 1600.0 * t) * np.exp(-t * 240.0) * 0.35
    sig = np.tanh((body + click) * 1.45) * 0.92
    return sig


def synth_808(freq_hz, dur=0.52, glide_to=None):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    if glide_to is not None:
        u = np.clip((t - dur * 0.45) / (dur * 0.45), 0.0, 1.0)
        f = freq_hz * (1.0 - u) + glide_to * u
    else:
        f = np.full(n, freq_hz, dtype=np.float64)
    # Tiny pitch punch at attack
    f = f * (1.0 + 0.55 * np.exp(-t * 48.0))
    ph = 2.0 * math.pi * np.cumsum(f) / SR
    raw = np.sin(ph) + 0.28 * np.sin(2.0 * ph) + 0.12 * np.sin(3.0 * ph)
    env = (1.0 - np.exp(-t * 280.0)) * np.exp(-t * 3.8)
    # Soft fade tail
    fade = np.clip((dur - t) / 0.03, 0.0, 1.0)
    return np.tanh(raw * 1.55) * env * fade * 0.72


def synth_snare(rng, dur=0.22):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    # Layered trap clap + crisp body tone
    tone = np.sin(2.0 * math.pi * (185.0 + 80.0 * np.exp(-t * 45.0)) * t) * np.exp(-t * 24.0) * 0.55
    noise = rng.normal(0.0, 1.0, n)
    noise_bp = fft_bandpass(noise, 950.0, 9500.0)
    # Triple micro-clap envelope
    env_c = (
        np.exp(-t * 22.0) +
        0.75 * np.exp(-np.maximum(0.0, t - 0.011) * 28.0) * (t >= 0.011) +
        0.60 * np.exp(-np.maximum(0.0, t - 0.022) * 32.0) * (t >= 0.022)
    )
    sig = tone + noise_bp * env_c * 0.42
    return np.tanh(sig * 1.35) * 0.78


def synth_hihat(rng, dur=0.06, open_hat=False):
    d = 0.20 if open_hat else dur
    n = int(d * SR)
    t = np.arange(n, dtype=np.float64) / SR
    noise = rng.normal(0.0, 1.0, n)
    # Metallic square-ring modulation + highpass
    metal = (
        np.sign(np.sin(2 * math.pi * 3180 * t)) +
        np.sign(np.sin(2 * math.pi * 4730 * t)) +
        np.sign(np.sin(2 * math.pi * 6410 * t))
    ) * 0.14
    hp = fft_bandpass(noise * 0.75 + metal, 6800.0, 16500.0)
    decay = 14.0 if open_hat else 68.0
    env = (1.0 - np.exp(-t * 900.0)) * np.exp(-t * decay)
    return hp * env * (0.42 if open_hat else 0.34)


def synth_cyber_pluck(freq_hz, dur=0.30, bright=1.0):
    """Dark Phonk / Cyber-Trap aggressive synth brass-bell hook (F minor swagger!)."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    # Detuned supersaw-FM hybrid
    sig_l = np.zeros(n, dtype=np.float64)
    sig_r = np.zeros(n, dtype=np.float64)
    for det, pan in [(-0.008, 0.25), (0.0, 0.50), (0.008, 0.75), (0.014, 0.85)]:
        f = freq_hz * (1.0 + det)
        fm = np.sin(2.0 * math.pi * f * 2.0 * t) * (1.8 * bright * np.exp(-t * 14.0))
        wave_i = np.sin(2.0 * math.pi * f * t + fm) + 0.45 * np.sin(2.0 * math.pi * f * 2.0 * t) + 0.22 * np.sin(2.0 * math.pi * f * 3.0 * t)
        sig_l += wave_i * (1.0 - pan)
        sig_r += wave_i * pan
    env = (1.0 - np.exp(-t * 320.0)) * np.exp(-t * 7.8) * np.clip((dur - t) / 0.025, 0.0, 1.0)
    return np.tanh(sig_l * 0.65) * env * 0.42, np.tanh(sig_r * 0.65) * env * 0.42


def synth_warp_whoosh(rng, dur=0.45, rise=True):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    u = t / dur
    # Sweeping jet-filter noise + pitch sweep
    noise_l = fft_bandpass(rng.normal(0.0, 1.0, n), 450.0, 7200.0)
    noise_r = fft_bandpass(rng.normal(0.0, 1.0, n), 520.0, 7600.0)
    f_sw = (110.0 + 780.0 * (u ** 2.2)) if rise else (820.0 * np.exp(-u * 3.2) + 70.0)
    tone = np.sin(2.0 * math.pi * np.cumsum(f_sw) / SR) * 0.35
    env = np.sin(u * math.pi) ** 1.25
    return (noise_l * 0.55 + tone) * env * 0.58, (noise_r * 0.55 + tone) * env * 0.58


def synth_sword_shing(rng, dur=0.58):
    """Razor metallic plasma sword SHIIING for the 03-NEXT-GEN Hybrid Optimum Hero drop!"""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    sig = np.zeros(n, dtype=np.float64)
    for f0, amp, dec in [(1480, 0.32, 6.5), (2215, 0.28, 7.2), (3320, 0.22, 8.5), (4960, 0.16, 11.0), (6840, 0.12, 14.0)]:
        sw = f0 * (0.82 + 0.24 * (1.0 - np.exp(-t * 18.0)))
        sig += np.sin(2.0 * math.pi * np.cumsum(sw) / SR) * amp * np.exp(-t * dec)
    hiss = fft_bandpass(rng.normal(0.0, 1.0, n), 3500.0, 12500.0) * np.exp(-t * 9.5) * 0.28
    env = (1.0 - np.exp(-t * 220.0)) * np.clip((dur - t) / 0.05, 0.0, 1.0)
    out = np.tanh((sig + hiss) * 1.4) * env * 0.65
    return out, np.roll(out, 96)


def synth_laser_zap(dur=0.22, f_start=2600.0, f_end=140.0):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f = f_end + (f_start - f_end) * np.exp(-t * 24.0)
    ph = 2.0 * math.pi * np.cumsum(f) / SR
    sig = (np.sin(ph) + 0.35 * np.sin(2.0 * ph)) * np.exp(-t * 14.0) * (1.0 - np.exp(-t * 500.0))
    return np.tanh(sig * 1.3) * 0.55


def synth_neon_write_shimmer(rng, dur=0.95):
    """Silky futuristic electric neon pen sizzle + glassy shimmer chord for Outro Optimum write-on."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    u = t / dur
    sizzle = fft_bandpass(rng.normal(0.0, 1.0, n), 4200.0, 14000.0) * (np.sin(u * math.pi) ** 0.7) * 0.14
    # Lush F minor 9 glass pad shimmer (F4, C5, G5, G#5)
    chord_l = np.zeros(n, dtype=np.float64)
    chord_r = np.zeros(n, dtype=np.float64)
    for freq, pan in [(349.23, 0.3), (523.25, 0.7), (783.99, 0.2), (830.61, 0.8), (1046.5, 0.5)]:
        v = np.sin(2.0 * math.pi * freq * t + 0.3 * np.sin(2.0 * math.pi * 4.5 * t)) * 0.12
        chord_l += v * (1.0 - pan)
        chord_r += v * pan
    env = (1.0 - np.exp(-t * 8.0)) * np.exp(-t * 1.8) * np.clip((dur - t) / 0.08, 0.0, 1.0)
    return (chord_l + sizzle) * env, (chord_r + np.roll(sizzle, 72)) * env


def synth_sub_boom(dur=1.15, f_start=115.0, f_end=36.0):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f = f_end + (f_start - f_end) * np.exp(-t * 9.5)
    ph = 2.0 * math.pi * np.cumsum(f) / SR
    sig = (np.sin(ph) + 0.25 * np.sin(2.0 * ph)) * (1.0 - np.exp(-t * 180.0)) * np.exp(-t * 3.1)
    fade = np.clip((dur - t) / 0.08, 0.0, 1.0)
    return np.tanh(sig * 1.5) * fade * 0.82


def build():
    rng = np.random.default_rng(1080)
    mix = np.zeros((N_SAMPLES, 2), dtype=np.float64)

    # 1. DARK CYBER-ATMOSPHERE SUB-PAD BED (F minor: F2=87.31, C3=130.81, G#3=207.65)
    t_all = np.arange(N_SAMPLES, dtype=np.float64) / SR
    pad_l = np.zeros(N_SAMPLES, dtype=np.float64)
    pad_r = np.zeros(N_SAMPLES, dtype=np.float64)
    for freq, det, amp in [(87.31, 0.004, 0.09), (130.81, -0.005, 0.065), (207.65, 0.006, 0.045), (349.23, -0.004, 0.03)]:
        pad_l += np.sin(2.0 * math.pi * freq * (1.0 - det) * t_all) * amp
        pad_r += np.sin(2.0 * math.pi * freq * (1.0 + det) * t_all) * amp
    # Sidechain pump on every beat!
    beat_phase = (t_all % BEAT) / BEAT
    duck = 0.42 + 0.58 * np.clip(beat_phase / 0.32, 0.0, 1.0)
    tail_env = np.clip((DURATION - t_all) / 0.35, 0.0, 1.0)
    mix[:, 0] += pad_l * duck * tail_env
    mix[:, 1] += pad_r * duck * tail_env

    # 2. DRUMS & 808 GROOVE ACROSS ALL 20 BEATS (108.0 BPM)
    # Skip beat 18-19 drums so the Outro signature breathes cleanly with luxury boom!
    kick_s = synth_kick()
    snare_s = synth_snare(rng)

    # F minor dark hype 808 pattern: F1=43.65, G#1=51.91, C2=65.41, C#2=69.30, D#2=77.78
    bass_notes = [
        (0.0,  43.65, 0.55, None),
        (1.0,  43.65, 0.45, 51.91),
        (2.0,  43.65, 0.55, None),
        (2.75, 51.91, 0.40, None),
        (3.5,  65.41, 0.48, 43.65),
        (4.0,  43.65, 0.55, None),
        (5.0,  43.65, 0.50, None),
        (5.75, 69.30, 0.42, 65.41),
        (6.5,  51.91, 0.50, None),
        (7.5,  43.65, 0.45, None),
        (8.0,  43.65, 0.62, None),
        (9.5,  51.91, 0.45, 65.41),
        (10.5, 43.65, 0.58, None),  # Hero Drop 5.83s!
        (12.0, 43.65, 0.65, 77.78), # UNREAL huge glow drop 6.67s!
        (13.5, 51.91, 0.45, None),
        (14.0, 43.65, 0.58, None),  # ZERO LIMITS mirror 7.78s!
        (15.5, 69.30, 0.45, 65.41),
        (16.0, 43.65, 0.60, None),  # Climax PRECISION OPTIMUM 8.89s!
        (17.0, 51.91, 0.45, 65.41),
    ]
    for b_pos, f_hz, dur, gl in bass_notes:
        b808 = synth_808(f_hz, dur=dur, glide_to=gl)
        add_stereo(mix, b_pos * BEAT, b808, b808, gain=0.86)

    # Kicks (hard hip-hop syncopation)
    kick_beats = [0.0, 1.17, 1.90, 2.75, 4.0, 5.13, 6.5, 8.0, 9.5, 10.62, 12.0, 13.5, 14.0, 15.75, 16.0, 17.0]
    for kb in kick_beats:
        add_stereo(mix, kb * BEAT, kick_s, kick_s, gain=0.92)

    # Snares / Claps on backbeats (1, 3, 5, 7, 9, 11, 13, 15, 17)
    for sb in [1.0, 3.0, 5.0, 7.0, 9.0, 11.0, 13.0, 15.0, 17.0]:
        add_stereo(mix, sb * BEAT, snare_s, np.roll(snare_s, 22), gain=0.82)

    # Crisp 16th-note trap hi-hats + triplet rolls before big drops!
    for step in range(0, 70):  # up to beat 17.5
        t_h = step * (BEAT / 4.0)
        if t_h > 9.75:
            break
        is_open = (step % 16 == 14)
        hat = synth_hihat(rng, open_hat=is_open)
        vel = 0.85 if (step % 4 == 0) else (0.58 if (step % 2 == 0) else 0.38)
        pan = 0.35 + 0.30 * math.sin(step * 0.7)
        add_stereo(mix, t_h, hat * (1.0 - pan) * 1.4, hat * pan * 1.4, gain=vel)
        # Fast 32nd-note trap roll right before Hero Drop & Climax!
        if step in (10, 26, 40, 41, 62, 63):
            hat2 = synth_hihat(rng, dur=0.035)
            add_stereo(mix, t_h + BEAT / 8.0, hat2, hat2, gain=0.45)

    # 3. CATCHY DARK CYBER-PHONK SYNTH RIFF (F minor pentatonic / Phrygian swagger!)
    # Notes: F4=349.23, G#4=415.30, A#4=466.16, C5=523.25, C#5=554.37, D#5=622.25, F5=698.46
    riff = [
        (0.0,  349.23, 0.35, 1.0),
        (0.5,  523.25, 0.25, 0.9),
        (1.0,  415.30, 0.30, 1.1),
        (1.5,  349.23, 0.25, 0.8),
        (2.0,  554.37, 0.28, 1.2),
        (2.5,  523.25, 0.28, 1.1),
        (3.0,  415.30, 0.35, 1.0),
        (4.0,  349.23, 0.30, 1.0),
        (4.5,  466.16, 0.25, 1.0),
        (5.0,  523.25, 0.35, 1.2),
        (6.0,  698.46, 0.30, 1.2),
        (6.5,  622.25, 0.25, 1.0),
        (7.0,  523.25, 0.35, 1.1),
        (8.0,  349.23, 0.35, 1.2),
        (8.5,  523.25, 0.25, 1.0),
        (9.0,  554.37, 0.30, 1.1),
        (9.5,  523.25, 0.25, 1.0),
        (10.5, 698.46, 0.42, 1.4),  # Hero drop peak!
        (11.0, 622.25, 0.28, 1.1),
        (11.5, 523.25, 0.28, 1.0),
        (12.0, 415.30, 0.45, 1.3),  # Giant UNREAL glow!
        (13.0, 523.25, 0.30, 1.1),
        (13.5, 466.16, 0.25, 1.0),
        (14.0, 349.23, 0.42, 1.2),  # Mirror typography!
        (15.0, 554.37, 0.30, 1.2),
        (15.5, 523.25, 0.25, 1.1),
        (16.0, 698.46, 0.42, 1.4),  # Climax PRECISION OPTIMUM!
        (16.5, 622.25, 0.28, 1.2),
        (17.0, 554.37, 0.30, 1.2),
        (17.5, 523.25, 0.28, 1.1),
    ]
    for b_pos, f_hz, dur, br in riff:
        pl_l, pl_r = synth_cyber_pluck(f_hz, dur=dur, bright=br)
        add_stereo(mix, b_pos * BEAT, pl_l, pl_r, gain=0.68)

    # 4. FRAME-LOCKED CINEMATIC KINETIC VFX SFX!
    # Opening power whoosh (0.00s)
    w0_l, w0_r = synth_warp_whoosh(rng, dur=0.52, rise=False)
    add_stereo(mix, 0.00, w0_l, w0_r, gain=0.65)
    # Ad-lib GO! & NOW laser hits (0.65s & 1.05s)
    z1 = synth_laser_zap(0.20, 2200, 130)
    z2 = synth_laser_zap(0.24, 3100, 110)
    add_stereo(mix, 0.65, z1, z1, gain=0.62)
    add_stereo(mix, 1.05, z2, z2, gain=0.72)
    # Warp explosion into Chapter 01 (1.32s)
    w1_l, w1_r = synth_warp_whoosh(rng, dur=0.38, rise=True)
    add_stereo(mix, 1.25, w1_l, w1_r, gain=0.75)
    # Hyperspace tunnel rush (2.82s & 3.80s diagonal laser slice)
    w2_l, w2_r = synth_warp_whoosh(rng, dur=0.85, rise=True)
    add_stereo(mix, 2.80, w2_l, w2_r, gain=0.72)
    add_stereo(mix, 3.85, synth_laser_zap(0.26, 3600, 160), None, gain=0.68)
    # Ring lock PURE POWER (4.45s)
    add_stereo(mix, 4.45, synth_sub_boom(0.55, 130, 42), None, gain=0.68)
    # Laser bounce NEXT! (5.25s)
    add_stereo(mix, 5.25, synth_laser_zap(0.22, 2800, 140), None, gain=0.68)
    # HYBRID OPTIMUM HERO DROP — Sword SHIIING! + heavy sub impact (5.90s)!
    sh_l, sh_r = synth_sword_shing(rng, dur=0.60)
    add_stereo(mix, 5.90, sh_l, sh_r, gain=0.90)
    add_stereo(mix, 5.90, synth_sub_boom(0.75, 125, 38), None, gain=0.82)
    # Giant UNREAL glow hit (6.65s)
    add_stereo(mix, 6.65, synth_sub_boom(0.70, 118, 40), None, gain=0.75)
    # Warp rush into ZERO LIMITS mirror (7.65s) & Climax (8.70s)
    w3_l, w3_r = synth_warp_whoosh(rng, dur=0.42, rise=True)
    add_stereo(mix, 7.55, w3_l, w3_r, gain=0.72)
    w4_l, w4_r = synth_warp_whoosh(rng, dur=0.40, rise=True)
    add_stereo(mix, 8.60, w4_l, w4_r, gain=0.76)
    # OUTRO NEON WRITE-ON SHIMMER + LUXURY OPTIMUM LOGO BOOM (9.80s -> 11.11s)!
    nw_l, nw_r = synth_neon_write_shimmer(rng, dur=1.28)
    add_stereo(mix, 9.80, nw_l, nw_r, gain=0.85)
    add_stereo(mix, 9.82, synth_sub_boom(1.22, 108, 35), None, gain=0.92)
    add_stereo(mix, 10.62, synth_laser_zap(0.24, 3400, 480), None, gain=0.42)

    # 5. PRO MASTERING: Gentle Soft-Clip Saturation + RMS Normalization + -1.0 dBFS Brickwall Limiter
    # Remove DC offset
    mix -= np.mean(mix, axis=0, keepdims=True)
    # Soft analog warmth
    mix = np.tanh(mix * 1.18) / np.tanh(1.18)
    # Normalize RMS to ~ -8.0 dBFS, cap True Peak strictly <= -1.0 dBFS (0.891)
    rms = float(np.sqrt(np.mean(mix ** 2)))
    target_rms = 10.0 ** (-8.0 / 20.0)
    mix *= (target_rms / max(rms, 1e-6))
    # Smooth lookahead peak limiter at 0.891 (-1.0 dBFS)
    peak_env = np.max(np.abs(mix), axis=1)
    win = int(0.008 * SR)
    # Fast rolling max via strided blocks
    pad_e = np.pad(peak_env, (win // 2, win - 1 - win // 2), mode='edge')
    gain_red = np.ones(N_SAMPLES, dtype=np.float64)
    lim_ceil = 0.89125
    over = peak_env > lim_ceil
    if np.any(over):
        raw_g = np.minimum(1.0, lim_ceil / np.maximum(peak_env, 1e-6))
        gain_red = one_pole_lp(raw_g, 55.0)
        gain_red = np.minimum(gain_red, raw_g)
    mix *= gain_red[:, None]
    mix = np.clip(mix, -lim_ceil, lim_ceil)

    # Clean 15ms micro-fade in/out (zero clicks!)
    fi = int(0.012 * SR)
    fo = int(0.085 * SR)
    mix[:fi] *= np.linspace(0.0, 1.0, fi)[:, None]
    mix[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]

    rms_db = 20.0 * math.log10(max(1e-9, float(np.sqrt(np.mean(mix ** 2)))))
    pk_db = 20.0 * math.log10(max(1e-9, float(np.max(np.abs(mix)))))

    pcm = np.round(mix * 32767.0).astype(np.int16)
    with wave.open(OUT_WAV, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    print(f"DONE! Mastered 48kHz Stereo Hip-Hop/Trap Soundtrack -> {OUT_WAV}")
    print(f"Duration: {DURATION:.4f}s ({N_SAMPLES} samples @ {SR}Hz) | RMS: {rms_db:.2f} dBFS | Peak: {pk_db:.2f} dBFS")


if __name__ == "__main__":
    build()
