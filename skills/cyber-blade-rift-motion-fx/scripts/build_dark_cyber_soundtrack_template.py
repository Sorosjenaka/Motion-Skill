import os, math, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, filtfilt, lfilter

# ==============================================================================
# OPTIMUM DARK CYBER-BLADE — PRO 48kHz STEREO 129.2 BPM BEAT & 14-LAYER SFX MASTER
# 100% Frame-Locked to 60.0 fps / 880 frames (14.667s)
# Hard-hitting Dark Cyber-Trap / Phonk Beat + FM Steel Sword SFX + Tactile Sheath Click + Logo Boom
# ==============================================================================

SR = 48000
DUR = 14.667
N = int(round(DUR * SR))
OUT_DIR = r'C:\Users\FATHUR\Downloads\Video Experiment\Assets\Optimum_Dark_60fps'
os.makedirs(OUT_DIR, exist_ok=True)
OUT_WAV = os.path.join(OUT_DIR, 'optimum_dark_pro_master_48k.wav')
REF_WAV = r'C:\Users\FATHUR\Downloads\Video Experiment\Assets\Optimum_Blade\optimum_blade_audio_1460.wav'

rng = np.random.default_rng(20261119)

def bp_filter(sig, lo, hi, order=3):
    nyq = SR * 0.5
    b, a = butter(order, [max(10.0, lo)/nyq, min(nyq - 100.0, hi)/nyq], btype='band')
    return filtfilt(b, a, sig)

def lp_filter(sig, cut, order=3):
    nyq = SR * 0.5
    b, a = butter(order, min(nyq - 100.0, max(20.0, cut))/nyq, btype='low')
    return filtfilt(b, a, sig)

def hp_filter(sig, cut, order=3):
    nyq = SR * 0.5
    b, a = butter(order, max(15.0, min(nyq - 100.0, cut))/nyq, btype='high')
    return filtfilt(b, a, sig)

def add_stereo(buf, t_sec, L, R=None, gain=1.0):
    if R is None:
        R = L
    i0 = int(round(t_sec * SR))
    if i0 >= N:
        return
    i1 = min(N, i0 + len(L))
    if i0 < 0:
        sl = slice(-i0, i1 - i0)
        i0 = 0
    else:
        sl = slice(0, i1 - i0)
    if i1 > i0:
        buf[i0:i1, 0] += L[sl] * gain
        buf[i0:i1, 1] += R[sl] * gain

# --- DRUM & BASS SYNTHESIS PRIMITIVES ---
def synth_kick(dur=0.42, f_start=155.0, f_end=36.0, drive=2.6):
    t = np.arange(int(dur * SR)) / SR
    # Exponential pitch drop + punchy click transient
    freq = f_end + (f_start - f_end) * np.exp(-t * 36.0)
    phase = 2.0 * np.pi * np.cumsum(freq) / SR
    body = np.sin(phase) * np.exp(-t * 8.5)
    # Crisp transient beater click
    click = bp_filter(rng.normal(0, 1, len(t)), 1400, 5200) * np.exp(-t * 140.0) * 0.55
    sig = np.tanh((body * 1.4 + click) * drive) / np.tanh(drive)
    env = np.minimum(1.0, t / 0.002) * np.exp(-t * 4.5)
    return sig * env

def synth_sub_drop(dur=1.45, f0=115.0, f1=29.0, drive=2.2):
    t = np.arange(int(dur * SR)) / SR
    freq = f1 + (f0 - f1) * np.exp(-t * 5.8)
    phase = 2.0 * np.pi * np.cumsum(freq) / SR
    body = np.sin(phase) + 0.28 * np.sin(2.0 * phase)
    impact = lp_filter(rng.normal(0, 1, len(t)), 900) * np.exp(-t * 28.0) * 0.85
    sig = np.tanh((body + impact) * drive) / np.tanh(drive)
    env = np.minimum(1.0, t / 0.004) * np.exp(-t * 2.2)
    return sig * env

def synth_snare(dur=0.34, metallic=True):
    t = np.arange(int(dur * SR)) / SR
    # Body thump + bright snap noise + metallic industrial ring
    f_b = 145.0 + 140.0 * np.exp(-t * 45.0)
    body = np.sin(2.0 * np.pi * np.cumsum(f_b) / SR) * np.exp(-t * 22.0) * 0.85
    noise = bp_filter(rng.normal(0, 1, len(t)), 900, 9500) * np.exp(-t * 13.5) * 0.95
    ring = 0.0
    if metallic:
        ring = (np.sin(2*np.pi*612*t) + 0.7*np.sin(2*np.pi*1180*t)) * np.exp(-t * 26.0) * 0.25
    sig = np.tanh((body + noise + ring) * 1.8)
    L = sig
    R = np.roll(sig, 14) * 0.92 + body * 0.08
    return L, R

def synth_hihat(dur=0.085, open_hat=False):
    t = np.arange(int(dur * SR)) / SR
    decay = 16.0 if open_hat else 68.0
    nz = hp_filter(rng.normal(0, 1, len(t)), 6800)
    # Metallic FM shimmer
    fm = np.sin(2*np.pi*7400*t + 1.8*np.sin(2*np.pi*3120*t)) * 0.22
    sig = (nz + fm) * np.exp(-t * decay) * np.minimum(1.0, t / 0.001)
    return sig

def synth_reese_bass(dur, f_hz):
    t = np.arange(int(dur * SR)) / SR
    # Detuned stereo saw-like dark cyber Reese bass
    def saw(f):
        ph = (f * t) % 1.0
        return 2.0 * ph - 1.0
    s1 = saw(f_hz * 0.994) + 0.65 * saw(f_hz * 2.003)
    s2 = saw(f_hz * 1.006) + 0.65 * saw(f_hz * 1.997)
    sub = np.sin(2.0 * np.pi * f_hz * t) * 1.25
    L = lp_filter(s1 * 0.55 + sub, 380.0 + 180.0 * np.sin(2*np.pi*1.5*t).mean())
    R = lp_filter(s2 * 0.55 + sub, 380.0)
    L = np.tanh(L * 1.6)
    R = np.tanh(R * 1.6)
    env = np.minimum(1.0, t / 0.015) * np.minimum(1.0, (dur - t) / 0.025)
    return L * env, R * env

def synth_cyber_pluck(dur, f_hz):
    t = np.arange(int(dur * SR)) / SR
    mod = np.sin(2.0 * np.pi * (f_hz * 2.0) * t) * np.exp(-t * 14.0) * 2.2
    car = np.sin(2.0 * np.pi * f_hz * t + mod) + 0.35 * np.sin(2.0 * np.pi * (f_hz * 3.0) * t) * np.exp(-t * 20.0)
    env = np.minimum(1.0, t / 0.004) * np.exp(-t * 6.5)
    return car * env

# --- CINEMATIC SWORD & CYBER SFX PRIMITIVES ---
def synth_sword_shing(dur=0.85, pitch_mult=1.0):
    """Razor-sharp anime cyber-katana metallic unsheathe SHIIIING!"""
    t = np.arange(int(dur * SR)) / SR
    # Inharmonic metallic blade resonances sweeping slightly upward on draw
    sweep = 1.0 + 0.12 * np.exp(-t * 18.0)
    partials = [(2480, 1.0, 5.2), (3890, 0.85, 6.4), (5620, 0.72, 7.8), (7940, 0.55, 9.5), (10850, 0.38, 12.0)]
    L = np.zeros_like(t)
    R = np.zeros_like(t)
    for idx, (f0, amp, dec) in enumerate(partials):
        ff = f0 * pitch_mult * sweep
        phL = 2.0 * np.pi * np.cumsum(ff * (1.0 + 0.002 * (idx % 2))) / SR
        phR = 2.0 * np.pi * np.cumsum(ff * (1.0 - 0.002 * (idx % 2))) / SR
        L += np.sin(phL) * amp * np.exp(-t * dec)
        R += np.sin(phR) * amp * np.exp(-t * dec)
    # Sharp steel friction scrape transient
    scrape = bp_filter(rng.normal(0, 1, len(t)), 2200, 11000) * np.exp(-t * 22.0) * 0.75
    env = np.minimum(1.0, t / 0.003)
    return (L + scrape) * env * 0.45, (R + np.roll(scrape, 22)) * env * 0.45

def synth_whoosh(dur=0.45, f_lo=260.0, f_hi=3400.0, pan=0.0):
    t = np.arange(int(dur * SR)) / SR
    u = t / dur
    env = (np.sin(u * np.pi) ** 1.6)
    nz = rng.normal(0, 1, len(t))
    # Dual-band swept whoosh (low air + crisp plasma whistle)
    low_air = bp_filter(nz, f_lo, f_lo * 2.8) * env
    hi_air  = bp_filter(nz, f_hi * 0.45, f_hi) * (env ** 1.8) * 0.7
    tone = np.sin(2.0 * np.pi * np.cumsum(f_lo + (f_hi * 0.35) * (u ** 1.4)) / SR) * env * 0.18
    sig = (low_air + hi_air + tone) * 0.9
    gL = math.cos((pan + 1.0) * math.pi * 0.25)
    gR = math.sin((pan + 1.0) * math.pi * 0.25)
    return sig * gL, np.roll(sig, 18) * gR

def synth_plasma_riser(dur=1.60, f0=180.0, f1=1650.0):
    t = np.arange(int(dur * SR)) / SR
    u = t / dur
    freq = f0 * ((f1 / f0) ** (u ** 1.65))
    ph = 2.0 * np.pi * np.cumsum(freq) / SR
    fm = np.sin(ph + 1.6 * np.sin(ph * 1.503)) * 0.45
    nz = bp_filter(rng.normal(0, 1, len(t)), 800, 6500) * (u ** 2.0) * 0.55
    # Electric crackle pulses
    crackle = (rng.uniform(0, 1, len(t)) > 0.996).astype(np.float64) * rng.normal(0, 2.5, len(t))
    crackle = hp_filter(crackle, 2400) * (u ** 1.2)
    env = (u ** 1.35) * np.minimum(1.0, (dur - t) / 0.02)
    L = (fm + nz + crackle) * env
    R = (np.sin(ph * 1.003 + 1.5 * np.sin(ph * 1.497)) * 0.45 + np.roll(nz, 35) + np.roll(crackle, 47)) * env
    return L, R

def synth_sheath_click_ping(dur=1.10):
    """Ultra-tactile mechanical cyber scabbard CLACK + crystalline metallic PING!"""
    t = np.arange(int(dur * SR)) / SR
    # 1. Razor-crisp 4ms mechanical latch CLACK
    clack = bp_filter(rng.normal(0, 1, len(t)), 1500, 7500) * np.exp(-t * 165.0) * 1.6
    # 2. Tight mechanical thump
    thump = np.sin(2.0 * np.pi * np.cumsum(140.0 * np.exp(-t * 30.0) + 52.0) / SR) * np.exp(-t * 28.0) * 0.85
    # 3. Crystalline high titanium locking bell PING (harmonic shimmer!)
    pingL = (np.sin(2*np.pi*3520*t)*0.7 + np.sin(2*np.pi*5280*t)*0.45 + np.sin(2*np.pi*7040*t)*0.3) * np.exp(-t * 4.8)
    pingR = (np.sin(2*np.pi*3526*t)*0.7 + np.sin(2*np.pi*5274*t)*0.45 + np.sin(2*np.pi*7048*t)*0.3) * np.exp(-t * 4.8)
    env = np.minimum(1.0, t / 0.001)
    return (clack + thump + pingL * 0.55) * env, (np.roll(clack, 6) + thump + pingR * 0.55) * env

def synth_glass_shatter(dur=0.95):
    t = np.arange(int(dur * SR)) / SR
    L = np.zeros_like(t)
    R = np.zeros_like(t)
    # 28 crisp stereo crystalline shards bursting outward
    for _ in range(28):
        dt = rng.uniform(0.0, 0.22)
        f = rng.uniform(2200, 11500)
        pan = rng.uniform(-0.9, 0.9)
        tt = np.maximum(0.0, t - dt)
        mask = (t >= dt).astype(np.float64)
        shard = (np.sin(2*np.pi*f*tt) + 0.5*np.sin(2*np.pi*f*1.414*tt)) * np.exp(-tt * rng.uniform(14, 34)) * mask
        L += shard * math.cos((pan + 1)*math.pi*0.25) * 0.14
        R += shard * math.sin((pan + 1)*math.pi*0.25) * 0.14
    burst = hp_filter(rng.normal(0, 1, len(t)), 2500) * np.exp(-t * 16.0) * 0.65
    return L + burst, R + np.roll(burst, 19)

def synth_dimension_crack_tear(dur=0.95):
    """Crystalline spacetime glass fracture web (krrk-krrk-KSHAAAH!) tearing reality open!"""
    t = np.arange(int(dur * SR)) / SR
    L = np.zeros_like(t)
    R = np.zeros_like(t)
    # Rapid accelerating glass crack snaps leading into the main dimensional rip @ t=0.22s!
    crack_times = [0.00, 0.055, 0.105, 0.145, 0.180, 0.215, 0.235, 0.270, 0.320, 0.390]
    for i, ct in enumerate(crack_times):
        tt = np.maximum(0.0, t - ct)
        m = (t >= ct).astype(np.float64)
        pan = rng.uniform(-0.85, 0.85)
        f1 = rng.uniform(2800, 7200)
        f2 = f1 * rng.uniform(1.38, 1.85)
        snap = (bp_filter(rng.normal(0, 1, len(t)), 2400, 12000) * 0.9 +
                np.sin(2*np.pi*f1*tt)*0.45 + np.sin(2*np.pi*f2*tt)*0.35) * np.exp(-tt * rng.uniform(28, 65)) * m
        amp = 0.22 + 0.08 * i
        L += snap * math.cos((pan+1)*math.pi*0.25) * amp
        R += snap * math.sin((pan+1)*math.pi*0.25) * amp
    return L, R

def synth_dragon_growl(dur=1.65):
    """Deep cinematic sub-harmonic living ancient dragon throat rumble / abyssal growl!"""
    t = np.arange(int(dur * SR)) / SR
    u = t / dur
    # Menacing guttural fundamental dropping 78Hz -> 44Hz with raspy AM throat vocal folds!
    f0 = 76.0 - 30.0 * (u ** 1.3) + 4.5 * np.sin(2*np.pi*6.5*t)
    ph = 2.0 * np.pi * np.cumsum(f0) / SR
    # Saw-rich vocal cords + gritty sub-octave + breath air
    raw = (np.sin(ph) + 0.65*np.sin(2*ph) + 0.42*np.sin(3*ph) + 0.28*np.sin(4*ph) + 0.18*np.sin(5*ph))
    rasp = 0.65 + 0.35 * np.sin(2*np.pi*(24.0 + 10.0*np.sin(2*np.pi*2.2*t))*t)
    breath = bp_filter(rng.normal(0, 1, len(t)), 140, 620) * 0.45
    growl = lp_filter(np.tanh((raw * rasp + breath) * 1.9), 420.0)
    env = (np.minimum(1.0, t / 0.28) ** 1.3) * np.exp(-np.maximum(0.0, t - 0.55) * 1.95)
    L = growl * env * 0.72
    R = np.roll(growl, 38) * env * 0.72
    return L, R

def synth_logo_stinger(dur=1.40):
    """Luxury dark sci-fi brand logo boom + shimmering metallic D-minor/add9 chrome chord!"""
    t = np.arange(int(dur * SR)) / SR
    boom = synth_sub_drop(dur=dur, f0=120.0, f1=30.0, drive=2.1)
    # Shimmering chrome chord: D4(293.66), A4(440), E5(659.25), F#5(739.99), D6(1174.66)
    chL = np.zeros_like(t)
    chR = np.zeros_like(t)
    for f, amp in [(293.66, 0.26), (440.0, 0.24), (659.25, 0.20), (880.0, 0.18), (1174.66, 0.14), (1760.0, 0.08)]:
        chL += np.sin(2*np.pi*(f*0.998)*t) * amp
        chR += np.sin(2*np.pi*(f*1.002)*t) * amp
    ch_env = np.minimum(1.0, t / 0.012) * np.exp(-t * 2.1)
    shingL, shingR = synth_sword_shing(dur=0.65, pitch_mult=1.25)
    L = boom * 0.95 + chL * ch_env * 0.65
    R = boom * 0.95 + chR * ch_env * 0.65
    L[:len(shingL)] += shingL * 0.35
    R[:len(shingR)] += shingR * 0.35
    return L, R

def synth_dark_pad(dur, notes=(73.42, 110.0, 174.61, 220.0)):
    t = np.arange(int(dur * SR)) / SR
    L = np.zeros_like(t)
    R = np.zeros_like(t)
    for f in notes:
        L += np.sin(2*np.pi*(f*0.997)*t) * 0.25 + 0.12*np.sin(2*np.pi*(f*2.002)*t)
        R += np.sin(2*np.pi*(f*1.003)*t) * 0.25 + 0.12*np.sin(2*np.pi*(f*1.998)*t)
    env = np.minimum(1.0, t / 0.25) * np.minimum(1.0, (dur - t) / 0.25)
    return lp_filter(L, 950) * env, lp_filter(R, 950) * env

# ==============================================================================
# BUILD SEPARATE MUSIC BUS (for crisp kick sidechain!) + SFX BUS
# ==============================================================================
music = np.zeros((N, 2), dtype=np.float64)
drums = np.zeros((N, 2), dtype=np.float64)
sfx   = np.zeros((N, 2), dtype=np.float64)
sidechain = np.ones(N, dtype=np.float64)

def punch_sidechain(t_sec, depth=0.72, rel=0.14):
    i0 = int(round(t_sec * SR))
    ln = int(rel * SR)
    i1 = min(N, i0 + ln)
    if i0 < 0 or i0 >= N:
        return
    u = np.arange(i1 - i0) / float(ln)
    duck = 1.0 - depth * ((1.0 - u) ** 2.2)
    sidechain[i0:i1] = np.minimum(sidechain[i0:i1], duck)

BEAT = 60.0 / 129.2  # 0.464396s
SIXTEENTH = BEAT / 4.0

# 1. ACT 1 (0.00 - 1.12s): Dark Studio Swell + Pose Snap + Eclipse Suction
pL, pR = synth_dark_pad(1.18, (73.42, 110.0, 146.83, 220.0))
add_stereo(music, 0.0, pL, pR, gain=0.45)
wL, wR = synth_whoosh(0.32, 320, 3200, pan=-0.2)
add_stereo(sfx, 0.36, wL, wR, gain=0.65)
rL, rR = synth_plasma_riser(0.75, 140, 980)
add_stereo(sfx, 0.38, rL, rR, gain=0.58)

# 2. ACT 2 (1.12 - 3.23s): HARD DARK CYBER-TRAP BEAT + PLASMA VORTEX + UNSHEATHE SLASH DROP!
# Bassline D1 -> F1 -> G1
for (tb, db, fb) in [(1.12, 0.92, 36.71), (2.05, 0.72, 43.65), (2.78, 0.45, 36.71)]:
    bL, bR = synth_reese_bass(db, fb)
    add_stereo(music, tb, bL, bR, gain=0.72)

# Kicks (heavy cyber-trap syncopation)
for tk in [1.12, 1.468, 1.816, 2.05, 2.282, 2.514, 2.630]:
    k = synth_kick(0.36, 155, 36, 2.8)
    add_stereo(drums, tk, k, k, gain=0.88)
    punch_sidechain(tk, depth=0.72, rel=0.14)

# Industrial Snares + Fast Trap Fill into 2.78s Slash!
for ts, g in [(1.584, 0.78), (2.514, 0.80), (2.630, 0.58), (2.688, 0.65), (2.735, 0.74)]:
    sL, sR = synth_snare(0.30)
    add_stereo(drums, ts, sL, sR, gain=g)

# Crisp Stereo Trap Hi-Hats (1.12 -> 2.75s)
t_hh = 1.12
step = 0
while t_hh < 2.72:
    is_roll = (2.30 <= t_hh <= 2.72)
    hh = synth_hihat(0.065, open_hat=(step % 8 == 6))
    pan = 0.38 * math.sin(step * 1.1)
    add_stereo(drums, t_hh, hh * (1.0 - 0.3*pan), hh * (1.0 + 0.3*pan), gain=0.34 if is_roll else 0.24)
    t_hh += (SIXTEENTH * 0.5) if is_roll else SIXTEENTH
    step += 1

# Eclipse Bass Impact @ 1.12s + Plasma Riser into 2.78s!
sd0 = synth_sub_drop(0.75, 130, 34, 2.4)
add_stereo(sfx, 1.12, sd0, sd0, gain=0.85)
prL, prR = synth_plasma_riser(1.64, 175, 1850)
add_stereo(sfx, 1.14, prL, prR, gain=0.62)

# >>> 2.780s EXPLOSIVE UNSHEATHE SLASH DROP!! <<<
shL, shR = synth_sword_shing(0.95, pitch_mult=1.05)
add_stereo(sfx, 2.78, shL, shR, gain=1.05)
swL, swR = synth_whoosh(0.46, 220, 4800, pan=0.0)
add_stereo(sfx, 2.76, swL, swR, gain=0.95)
sd1 = synth_sub_drop(0.85, 165, 32, 3.0)
add_stereo(sfx, 2.78, sd1, sd1, gain=1.05)
punch_sidechain(2.78, depth=0.85, rel=0.22)

# 3. ACT 3 (3.23 - 3.85s): DRAMATIC BEAT-CUT VACUUM + RAZOR HIGH STEEL SHIMMER
t_s = np.arange(int(0.64 * SR)) / SR
shimmer = (np.sin(2*np.pi*3280*t_s)*0.35 + np.sin(2*np.pi*6560*t_s)*0.18) * np.exp(-t_s * 3.5) * np.minimum(1.0, t_s/0.02)
add_stereo(sfx, 3.23, shimmer, np.roll(shimmer, 25), gain=0.28)
# Subtle anticipation sub-thump @ 3.65s
hb = synth_kick(0.25, 80, 36, 1.8)
add_stereo(sfx, 3.65, hb, hb, gain=0.52)

# 4. ACT 4 (3.85 - 9.95s): SHATTERED DIMENSION PORTAL CRACK -> LIVING DRAGON EYE GROWL + BEAT -> VORTEX -> CLEAVE!
# 3.65s Spacetime Glass Cracking -> 3.85s Dimensional Portal Shatter Tear!
crL, crR = synth_dimension_crack_tear(0.95)
add_stereo(sfx, 3.65, crL, crR, gain=0.92)
sd2 = synth_sub_drop(1.25, 125, 30, 2.8)
add_stereo(sfx, 3.85, sd2, sd2, gain=1.02)
gsL0, gsR0 = synth_glass_shatter(0.85)
add_stereo(sfx, 3.85, gsL0, gsR0, gain=0.78)
wL4, wR4 = synth_whoosh(0.62, 180, 3200, pan=0.0)
add_stereo(sfx, 3.83, wL4, wR4, gain=0.72)
# 4.38s Living Ancient Dragon Eye Awakening Deep Throat Growl!
dgL, dgR = synth_dragon_growl(1.65)
add_stereo(sfx, 4.38, dgL, dgR, gain=0.88)

# Deep Dark Reese Bassline (4.45 -> 9.15s: D1 -> Bb0 -> C1 -> A0 -> D1!)
bass_prog = [
    (4.45, 1.15, 36.71),  # D1
    (5.60, 1.15, 58.27),  # Bb1
    (6.75, 1.05, 65.41),  # C2
    (7.80, 0.70, 55.00),  # A1
    (8.50, 0.68, 36.71),  # D1 build
]
for tb, db, fb in bass_prog:
    bL, bR = synth_reese_bass(db, fb)
    add_stereo(music, tb, bL, bR, gain=0.74)

# Dark Cyber Pad + Hypnotic Arpeggio Plucks (4.45 -> 9.15s)
pL2, pR2 = synth_dark_pad(4.75, (73.42, 110.0, 174.61, 220.0))
add_stereo(music, 4.45, pL2, pR2, gain=0.38)
arp_notes = [293.66, 349.23, 440.0, 523.25, 587.33, 440.0, 349.23, 329.63]  # D minor dark cyber arp
t_a = 4.45
ai = 0
while t_a < 9.12:
    pl = synth_cyber_pluck(0.26, arp_notes[ai % len(arp_notes)])
    pan = 0.55 * math.sin(ai * 0.9)
    add_stereo(music, t_a, pl * math.cos((pan+1)*math.pi*0.25), pl * math.sin((pan+1)*math.pi*0.25), gain=0.22)
    t_a += SIXTEENTH * 2.0
    ai += 1

# Punchy Half-Time Beat during Cyber Eye (4.45 -> 7.80s)
eye_kicks = [4.45, 4.798, 5.378, 5.60, 5.948, 6.528, 6.75, 7.098, 7.562]
for tk in eye_kicks:
    k = synth_kick(0.38, 150, 36, 2.8)
    add_stereo(drums, tk, k, k, gain=0.88)
    punch_sidechain(tk, depth=0.74, rel=0.15)
for ts in [4.914, 5.842, 6.982, 7.678]:
    sL, sR = synth_snare(0.34)
    add_stereo(drums, ts, sL, sR, gain=0.80)

# Eye Blink Swoop @ 7.15s (exact match to Act 4 eye blink!)
blL, blR = synth_whoosh(0.24, 300, 2600, pan=0.0)
add_stereo(sfx, 7.13, blL, blR, gain=0.62)

# Vortex Double-Time Buildup (7.80 -> 9.16s)
t_b = 7.80
bi = 0
while t_b < 9.14:
    k = synth_kick(0.24, 150, 42, 2.5)
    add_stereo(drums, t_b, k, k, gain=0.75 + 0.15 * ((t_b - 7.80)/1.34))
    punch_sidechain(t_b, depth=0.58, rel=0.09)
    if bi % 2 == 1 or t_b > 8.70:
        sL, sR = synth_snare(0.20)
        add_stereo(drums, t_b, sL, sR, gain=0.52 + 0.25 * ((t_b - 7.80)/1.34))
    dt_step = BEAT * 0.5 if t_b < 8.45 else (SIXTEENTH if t_b < 8.85 else SIXTEENTH * 0.5)
    t_b += dt_step
    bi += 1

# Screaming Plasma Vortex Turbine Riser (7.80 -> 9.18s)
vrL, vrR = synth_plasma_riser(1.38, 220, 2350)
add_stereo(sfx, 7.80, vrL, vrR, gain=0.76)

# Steady 16th hi-hats across Act 4 (4.45 -> 9.14s)
t_hh = 4.45
step = 0
while t_hh < 9.12:
    hh = synth_hihat(0.06, open_hat=(step % 16 == 14))
    pan = 0.42 * math.sin(step * 0.85)
    add_stereo(drums, t_hh, hh * (1.0 - 0.35*pan), hh * (1.0 + 0.35*pan), gain=0.25)
    t_hh += SIXTEENTH
    step += 1

# >>> 9.180s SECOND CLIMAX RIFT CLEAVE DETONATION!! <<<
sh2L, sh2R = synth_sword_shing(1.05, pitch_mult=0.95)
add_stereo(sfx, 9.18, sh2L, sh2R, gain=1.10)
gsL, gsR = synth_glass_shatter(0.95)
add_stereo(sfx, 9.20, gsL, gsR, gain=0.95)
sd3 = synth_sub_drop(1.10, 175, 29, 3.1)
add_stereo(sfx, 9.18, sd3, sd3, gain=1.10)
punch_sidechain(9.18, depth=0.90, rel=0.25)

# 5. ACT 5 (9.95 - 12.75s): HALFTONE SWEEP -> MID-AIR BLADE SPIN -> TACTILE SHEATH CLICK -> MACRO GLIDE!
hwL, hwR = synth_whoosh(0.45, 280, 4200, pan=-0.3)
add_stereo(sfx, 9.93, hwL, hwR, gain=0.82)

# Rapid Doppler-swept Mid-Air Blade Spin Whooshes (10.05 -> 10.95s)
for (tw, pan) in [(10.08, -0.65), (10.34, 0.65), (10.60, -0.45), (10.84, 0.35)]:
    wL, wR = synth_whoosh(0.24, 420, 3800, pan=pan)
    add_stereo(sfx, tw, wL, wR, gain=0.68)

# Metallic Coaxial Blade Sliding Into Titanium Scabbard (10.98 -> 11.58s)
t_gl = np.arange(int(0.62 * SR)) / SR
glide = bp_filter(rng.normal(0, 1, len(t_gl)), 2800, 9200) * (t_gl / 0.62) * np.exp(-np.maximum(0, t_gl - 0.55) * 40.0)
glide_tone = np.sin(2*np.pi*np.cumsum(1600 + 2200*(t_gl/0.62))/SR) * 0.22 * (t_gl / 0.62)
add_stereo(sfx, 10.97, (glide + glide_tone) * 0.55, (np.roll(glide, 14) + glide_tone) * 0.55, gain=0.75)

# >>> 11.580s ICONIC TACTILE SHEATH-LOCK CLICK-PING!! <<<
cpL, cpR = synth_sheath_click_ping(1.15)
add_stereo(sfx, 11.58, cpL, cpR, gain=1.18)

# Crisp Minimalist Pulse Beat in Act 5 Macro Glide (11.58 -> 12.75s)
for tk in [11.58, 12.044, 12.508]:
    k = synth_kick(0.32, 135, 38, 2.3)
    add_stereo(drums, tk, k, k, gain=0.72)
wLm, wRm = synth_whoosh(0.65, 200, 2200, pan=0.0)
add_stereo(sfx, 12.15, wLm, wRm, gain=0.65)

# 6. ACT 6 (12.75 - 14.667s): DARK LUXURY HERO REVEAL & OPTIMUM LOGO SLAM STINGER!
pL3, pR3 = synth_dark_pad(1.90, (73.42, 110.0, 185.0, 293.66))
add_stereo(music, 12.75, pL3, pR3, gain=0.52)
# Subtle hero pose arrival whoosh @ 12.75s
whL, whR = synth_whoosh(0.38, 220, 2600, pan=-0.25)
add_stereo(sfx, 12.75, whL, whR, gain=0.62)

# >>> 13.350s AUTHORITATIVE OPTIMUM LOGO SLAM STINGER!! <<<
stL, stR = synth_logo_stinger(1.31)
add_stereo(sfx, 13.35, stL, stR, gain=1.15)

# Subtle cleaned high-frequency air texture from original studio audio (HP > 450Hz, -11dB) for organic continuity
if os.path.exists(REF_WAV):
    rsr, rdata = wavfile.read(REF_WAV)
    rdata = rdata.astype(np.float64) / 32768.0
    if rdata.ndim == 1:
        rdata = np.column_stack([rdata, rdata])
    # Resample linearly from 44100 -> 48000
    old_idx = np.linspace(0, len(rdata) - 1, int(round(len(rdata) * (SR / float(rsr)))))
    r48 = np.column_stack([
        np.interp(old_idx, np.arange(len(rdata)), rdata[:, 0]),
        np.interp(old_idx, np.arange(len(rdata)), rdata[:, 1]),
    ])
    L_ref = hp_filter(r48[:, 0], 480.0)
    R_ref = hp_filter(r48[:, 1], 480.0)
    ln = min(N, len(L_ref))
    sfx[:ln, 0] += L_ref[:ln] * 0.26
    sfx[:ln, 1] += R_ref[:ln] * 0.26

# ==============================================================================
# PRO MASTERING CHAIN (Sidechain -> Bus Balance -> Soft Warmth -> Lookahead Limiter -1.0 dBFS)
# ==============================================================================
mix = music * sidechain[:, None] * 0.85 + drums * 0.92 + sfx * 0.98

# Clean DC offset / subsonic rumble below 24Hz
mix[:, 0] = hp_filter(mix[:, 0], 24.0, order=2)
mix[:, 1] = hp_filter(mix[:, 1], 24.0, order=2)

# Soft analog saturation for cohesive loudness
mix = np.tanh(mix * 1.18) / np.tanh(1.18)

# Lookahead brickwall limiter to exact -1.0 dBFS (0.891)
peak_env = np.max(np.abs(mix), axis=1)
# Fast attack / smooth release envelope
from scipy.ndimage import maximum_filter1d, uniform_filter1d
env_pk = uniform_filter1d(maximum_filter1d(peak_env, size=int(0.006 * SR)), size=int(0.045 * SR))
ceiling = 0.891  # -1.0 dBFS
gain_red = np.where(env_pk > ceiling, ceiling / np.maximum(env_pk, 1e-6), 1.0)
mix = np.clip(mix * gain_red[:, None], -ceiling, ceiling)

# Clean 12ms fade-in & 90ms fade-out so zero clicks/pops!
fi_n = int(0.012 * SR)
fo_n = int(0.090 * SR)
mix[:fi_n] *= np.linspace(0.0, 1.0, fi_n)[:, None]
mix[-fo_n:] *= np.linspace(1.0, 0.0, fo_n)[:, None]

pcm = np.round(mix * 32767.0).astype(np.int16)
wavfile.write(OUT_WAV, SR, pcm)

rms = float(np.sqrt(np.mean(mix ** 2)))
pk  = float(np.max(np.abs(mix)))
print(f'SAVED PRO MASTER AUDIO -> {OUT_WAV}')
print(f'Duration: {len(pcm)/SR:.3f}s @ {SR}Hz Stereo | RMS: {20*math.log10(max(rms,1e-9)):.2f} dBFS | True Peak: {20*math.log10(max(pk,1e-9)):.2f} dBFS')
