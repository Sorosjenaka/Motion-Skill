import os
import sys
import json
import math
import asyncio
import subprocess
import wave
import numpy as np
from scipy.signal import butter, filtfilt, fftconvolve

SR = 48000
DUR = 41.320
N = int(round(DUR * SR))
BPM = 126.0
BEAT = 60.0 / BPM

SCRATCH = r'C:\Users\FATHUR\.gemini\antigravity\brain\7667d393-052e-4077-b876-19772f6b417f\scratch\optimum_hyperframes_duo'
VO_DIR = os.path.join(SCRATCH, 'vo')
OUT_WAV = os.path.join(SCRATCH, 'optimum_hyperframes_duo_48k.wav')
OUT_JSON = os.path.join(SCRATCH, 'vo_timestamps.json')
os.makedirs(VO_DIR, exist_ok=True)

VOICE = 'en-US-AndrewNeural'

# Exact 21-shot aligned narration script (calm, relatable tech-creator pacing matching TOqpg1bV7vhpExhx.mp4!)
VO_LINES = [
    ("vo_01",  0.15,  3.10, "+8%",  "I have thousands of validator alerts on Ethereum telling me to catch up,"),
    ("vo_02",  3.20,  4.56, "+8%",  "and most of them will never land first."),
    ("vo_03",  4.68,  6.28, "+6%",  "Not because the code is bad,"),
    ("vo_04",  6.38,  7.96, "+8%",  "but because gossip never moves fast enough."),
    ("vo_05",  8.12, 11.42, "+6%",  "And I know exactly where those milliseconds went. It's here, waiting on hops."),
    ("vo_06", 11.58, 13.38, "+6%",  "Chasing blocks, and missing slots."),
    ("vo_07", 13.54, 16.10, "+6%",  "By the time my node wakes up, that block is already gone."),
    ("vo_08", 16.26, 18.74, "+5%",  "And the slot for that proposal was missed yesterday."),
    ("vo_09", 18.92, 21.02, "+5%",  "Somewhere in there, I stopped being a builder,"),
    ("vo_10", 21.16, 22.86, "+5%",  "and I just let latency consume me."),
    ("vo_11", 23.02, 24.66, "+6%",  "So I threw my old node away."),
    ("vo_12", 24.84, 29.18, "+8%",  "And that's where Optimum mump2p came in. Plug in once, and let MIT coding accelerate your mesh."),
    ("vo_13", 29.36, 32.68, "+5%",  "It encodes shards, accelerates blocks, scales Ethereum."),
    ("vo_14", 32.88, 36.38, "+5%",  "Turns out Ethereum never had a speed problem. It just didn't have Optimum."),
    ("vo_15", 36.68, 40.95, "+3%",  "Now it's live across Mainnet. Visit getoptimum dot X-Y-Z to accelerate."),
]


async def synth_vo_clips():
    import edge_tts
    for cid, t0, t1, rate, text in VO_LINES:
        mp3_p = os.path.join(VO_DIR, f'{cid}.mp3')
        wav_p = os.path.join(VO_DIR, f'{cid}.wav')
        if (not os.path.exists(mp3_p)) or os.path.getsize(mp3_p) < 1000:
            ok = False
            for attempt in range(6):
                try:
                    await asyncio.sleep(1.2 + attempt * 1.0)
                    comm = edge_tts.Communicate(text, VOICE, rate=rate)
                    await comm.save(mp3_p)
                    if os.path.exists(mp3_p) and os.path.getsize(mp3_p) >= 1000:
                        ok = True
                        break
                except Exception as exc:
                    print(f"  Retry {cid} ({attempt+1}/6): {exc}", flush=True)
            if not ok:
                raise RuntimeError(f"Failed to synthesize {cid} after 6 attempts")
        subprocess.run([
            'ffmpeg', '-y', '-threads', '4', '-i', mp3_p,
            '-ar', str(SR), '-ac', '1', '-c:a', 'pcm_s16le', wav_p
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)


def lp(x, fc, order=3):
    b, a = butter(order, min(0.98, fc / (SR * 0.5)), btype='low')
    return filtfilt(b, a, x, axis=0)


def hp(x, fc, order=2):
    b, a = butter(order, max(0.001, fc / (SR * 0.5)), btype='high')
    return filtfilt(b, a, x, axis=0)


def bp(x, f0, f1, order=2):
    b, a = butter(order, [max(0.001, f0 / (SR * 0.5)), min(0.98, f1 / (SR * 0.5))], btype='band')
    return filtfilt(b, a, x, axis=0)


def load_wav_mono(path):
    with wave.open(path, 'rb') as wf:
        raw = wf.readframes(wf.getnframes())
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    # Trim leading/trailing near-silence
    nz = np.where(np.abs(x) > 0.006)[0]
    if len(nz) > 200:
        i0 = max(0, nz[0] - int(0.015 * SR))
        i1 = min(len(x), nz[-1] + int(0.035 * SR))
        x = x[i0:i1]
    return x


def time_stretch_ffmpeg(wav_in, wav_out, tempo):
    tempo = max(0.85, min(1.32, float(tempo)))
    subprocess.run([
        'ffmpeg', '-y', '-threads', '4', '-i', wav_in,
        '-filter:a', f'atempo={tempo:.4f}',
        '-ar', str(SR), '-ac', '1', '-c:a', 'pcm_s16le', wav_out
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)


def process_voice_studio(x):
    """Warm podcast studio polish: 85Hz HPF, warm 190Hz body, crisp 3.4kHz presence, soft 3:1 compression."""
    x = hp(x, 85.0, order=2)
    body = bp(x, 140.0, 280.0, order=2) * 0.16
    pres = bp(x, 2600.0, 5200.0, order=2) * 0.22
    x = x + body + pres
    # Smooth RMS compressor
    env = np.sqrt(np.maximum(1e-8, lp(x * x, 14.0, order=2)))
    thr = 0.14
    gain = np.where(env > thr, (thr / env) ** 0.62, 1.0)
    x = x * gain
    pk = np.max(np.abs(x)) + 1e-9
    return x * (0.78 / pk)


def add_at(buf, t_sec, sig, gain=1.0, pan=0.0):
    i0 = int(round(t_sec * SR))
    if i0 >= len(buf):
        return
    if sig.ndim == 1:
        l_g = math.cos((pan + 1.0) * math.pi * 0.25) * gain
        r_g = math.sin((pan + 1.0) * math.pi * 0.25) * gain
        st = np.stack([sig * l_g, sig * r_g], axis=1)
    else:
        st = sig * gain
    if i0 < 0:
        st = st[-i0:]
        i0 = 0
    i1 = min(len(buf), i0 + len(st))
    if i1 > i0:
        buf[i0:i1] += st[:i1 - i0]


# === FUNKY 126 BPM F-MAJOR NU-DISCO / INDIE-POP SYNTH INSTRUMENTS ===

def synth_pop_kick():
    n = int(SR * 0.26)
    t = np.arange(n, dtype=np.float64) / SR
    f = 48.0 + 115.0 * np.exp(-t / 0.024)
    ph = 2.0 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t / 0.075)
    click = np.sin(2.0 * np.pi * 2400.0 * t) * np.exp(-t / 0.004) * 0.24
    return np.tanh((body + click) * 1.45) * 0.85


def synth_finger_snap(rng):
    n = int(SR * 0.14)
    t = np.arange(n, dtype=np.float64) / SR
    noise = bp(rng.standard_normal(n), 1500.0, 4800.0, order=2)
    env = np.exp(-t / 0.018) * (1.0 - np.exp(-t / 0.0012))
    # Subtle double-snap micro-flam for organic human feel!
    n2 = np.roll(noise * env, int(0.012 * SR)) * 0.55
    body = np.sin(2.0 * np.pi * 1950.0 * t) * np.exp(-t / 0.010) * 0.35
    return (noise * env * 0.85 + n2 + body) * 0.72


def synth_crisp_snare(rng):
    n = int(SR * 0.16)
    t = np.arange(n, dtype=np.float64) / SR
    tone = np.sin(2.0 * np.pi * 195.0 * t) * np.exp(-t / 0.032) * 0.52
    wire = bp(rng.standard_normal(n), 1800.0, 9500.0, order=2) * np.exp(-t / 0.048) * 0.65
    return np.tanh((tone + wire) * 1.25) * 0.72


def synth_shaker_hat(rng, open_hh=False):
    dur = 0.18 if open_hh else 0.055
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float64) / SR
    nz = hp(rng.standard_normal(n), 6800.0, order=2)
    env = np.exp(-t / (0.068 if open_hh else 0.014)) * (1.0 - np.exp(-t / 0.002))
    return nz * env * 0.48


def synth_funk_bass(freq, dur, slap=False):
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float64) / SR
    # Warm electric bass fundamental + pluck 2nd/3rd harmonics
    s = (
        0.72 * np.sin(2 * np.pi * freq * t)
        + 0.32 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t / 0.14)
        + (0.24 if slap else 0.10) * np.sin(2 * np.pi * freq * 3.0 * t) * np.exp(-t / 0.055)
        + (0.14 if slap else 0.04) * np.sin(2 * np.pi * freq * 5.0 * t) * np.exp(-t / 0.025)
    )
    env = (1.0 - np.exp(-t / 0.004)) * np.exp(-t / max(0.08, dur * 0.72))
    fade = np.ones(n)
    fn = min(n, int(0.015 * SR))
    fade[-fn:] = np.linspace(1.0, 0.0, fn)
    return lp(np.tanh(s * 1.35) * env * fade, 1400.0 if slap else 780.0, order=2) * 0.78


def synth_rhodes_chord(freqs, dur):
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float64) / SR
    l = np.zeros(n, dtype=np.float64)
    r = np.zeros(n, dtype=np.float64)
    trem_l = 0.88 + 0.12 * np.sin(2 * np.pi * 4.2 * t)
    trem_r = 0.88 + 0.12 * np.cos(2 * np.pi * 4.2 * t)
    for idx, f in enumerate(freqs):
        tine = (
            0.68 * np.sin(2 * np.pi * f * t)
            + 0.22 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t / 0.24)
            + 0.12 * np.sin(2 * np.pi * f * 3.0 * t) * np.exp(-t / 0.09)
        )
        pan = -0.35 + 0.70 * (idx / max(1, len(freqs) - 1))
        l += tine * math.cos((pan + 1.0) * math.pi * 0.25)
        r += tine * math.sin((pan + 1.0) * math.pi * 0.25)
    env = (1.0 - np.exp(-t / 0.008)) * np.exp(-t / max(0.25, dur * 0.85))
    fn = min(n, int(0.03 * SR))
    env[-fn:] *= np.linspace(1.0, 0.0, fn)
    out = np.stack([l * trem_l * env, r * trem_r * env], axis=1) / max(1.0, len(freqs) * 0.58)
    return lp(out, 4200.0, order=2) * 0.44


def synth_muted_guitar_chop(freqs, rng):
    n = int(SR * 0.11)
    t = np.arange(n, dtype=np.float64) / SR
    s = np.zeros(n, dtype=np.float64)
    for i, f in enumerate(freqs):
        dly = int(i * 0.004 * SR)
        tt = np.maximum(0.0, t - dly / SR)
        note = (np.sin(2 * np.pi * f * tt) + 0.55 * np.sin(2 * np.pi * f * 2 * tt) + 0.35 * np.sin(2 * np.pi * f * 3 * tt))
        s += note * np.exp(-tt / 0.026) * (t >= dly / SR)
    pick = bp(rng.standard_normal(n), 2200.0, 6200.0, order=2) * np.exp(-t / 0.009) * 0.25
    return bp(s * 0.32 + pick, 700.0, 4800.0, order=2) * 0.50


def synth_sparkle_bell(freq, dur=0.45):
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float64) / SR
    s = (0.65 * np.sin(2 * np.pi * freq * t)
         + 0.25 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t / 0.14)
         + 0.14 * np.sin(2 * np.pi * freq * 3.005 * t) * np.exp(-t / 0.07))
    env = (1.0 - np.exp(-t / 0.003)) * np.exp(-t / (dur * 0.38))
    return s * env * 0.42


# === TACTILE EDITORIAL SFX ===

def sfx_ui_ding(freq=1318.5, dur=0.22):
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float64) / SR
    s = 0.70 * np.sin(2 * np.pi * freq * t) + 0.32 * np.sin(2 * np.pi * freq * 1.5 * t) * np.exp(-t / 0.05)
    return s * (1.0 - np.exp(-t / 0.0015)) * np.exp(-t / 0.055) * 0.45


def sfx_click(freq=2200.0):
    n = int(SR * 0.045)
    t = np.arange(n, dtype=np.float64) / SR
    return (0.6 * np.sin(2 * np.pi * freq * t) * np.exp(-t / 0.003) + 0.4 * np.sin(2 * np.pi * 420.0 * t) * np.exp(-t / 0.005)) * 0.52


def sfx_pixel_wipe(rng):
    n = int(SR * 0.34)
    t = np.arange(n, dtype=np.float64) / SR
    s = np.zeros(n, dtype=np.float64)
    # 7 rapid crisp 8-bit micro-blips + airy sweep
    for i in range(7):
        t0 = i * 0.032
        f = 520.0 + i * 195.0
        m = (t >= t0) & (t < t0 + 0.045)
        tt = t[m] - t0
        s[m] += np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.015) * 0.26
    sw = bp(rng.standard_normal(n), 900.0, 5200.0, order=2) * np.sin(np.pi * t / 0.34) ** 1.5 * 0.30
    return (s + sw) * 0.65


def sfx_whoosh(rng, dur=0.36, pitch_up=True):
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float64) / SR
    u = t / dur
    env = (np.sin(np.pi * u) ** 1.6)
    nz = bp(rng.standard_normal(n), 320.0, 3200.0, order=2)
    f = (220.0 + 680.0 * u) if pitch_up else (760.0 - 520.0 * u)
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.16
    return (nz * 0.55 + tone) * env * 0.65


def sfx_marker_circle(rng):
    n = int(SR * 0.46)
    t = np.arange(n, dtype=np.float64) / SR
    # Authentic dry felt-tip pen friction across paper!
    fric = bp(rng.standard_normal(n), 1400.0, 4400.0, order=2)
    mod = 0.65 + 0.35 * np.sin(2 * np.pi * 6.5 * t)
    env = np.sin(np.pi * t / 0.46) ** 0.7
    return fric * mod * env * 0.48


def sfx_phone_toss(rng):
    n = int(SR * 0.55)
    t = np.arange(n, dtype=np.float64) / SR
    # Fast spin-whoosh -> crisp thud impact at 0.18s!
    wh = bp(rng.standard_normal(n), 450.0, 3800.0, order=2) * np.exp(-((t - 0.10) / 0.08) ** 2) * 0.55
    thud = np.sin(2 * np.pi * np.cumsum(145.0 * np.exp(-np.maximum(0, t - 0.18) / 0.05) + 42.0) / SR) * (t >= 0.18) * np.exp(-np.maximum(0, t - 0.18) / 0.065) * 0.75
    clack = bp(rng.standard_normal(n), 1200.0, 5600.0, order=2) * (t >= 0.18) * np.exp(-np.maximum(0, t - 0.18) / 0.025) * 0.48
    return (wh + thud + clack) * 0.78


def make_room_ir(rng, dur=0.75):
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float64) / SR
    ir = rng.standard_normal((n, 2)) * np.exp(-t[:, None] / 0.18)
    ir = lp(hp(ir, 200.0, order=2), 6200.0, order=2)
    ir[0] = 1.0
    return ir / (np.sqrt(np.sum(ir ** 2, axis=0)) + 1e-9)


def apply_reverb(sig, ir, wet=0.18):
    w0 = fftconvolve(sig[:, 0], ir[:, 0], mode='full')[:len(sig)]
    w1 = fftconvolve(sig[:, 1], ir[:, 1], mode='full')[:len(sig)]
    return sig * (1.0 - wet) + np.stack([w0, w1], axis=1) * wet


def main():
    print("1. Synthesizing Neural English Narration (en-US-AndrewMultilingualNeural)...")
    asyncio.run(synth_vo_clips())

    bus_vo = np.zeros((N, 2), dtype=np.float64)
    vo_meta = []
    for cid, t0, t1, rate, text in VO_LINES:
        wav_p = os.path.join(VO_DIR, f'{cid}.wav')
        x = load_wav_mono(wav_p)
        dur_raw = len(x) / SR
        avail = (t1 - t0) - 0.06
        if dur_raw > avail:
            ratio = min(1.38, dur_raw / max(0.25, avail))
            fit_p = os.path.join(VO_DIR, f'{cid}_fit.wav')
            time_stretch_ffmpeg(wav_p, fit_p, ratio)
            x = load_wav_mono(fit_p)
        x = process_voice_studio(x)
        dur_final = len(x) / SR
        if vo_meta and t0 < vo_meta[-1]["end"] + 0.04:
            raise RuntimeError(f"VO OVERLAP DETECTED: {cid} starts at {t0:.2f}s while previous ends at {vo_meta[-1]['end']:.2f}s")
        add_at(bus_vo, t0, x, gain=0.96, pan=0.0)
        vo_meta.append({"id": cid, "start": round(t0, 3), "end": round(t0 + dur_final, 3), "slot_end": t1, "text": text})
        print(f"  {cid}: {t0:5.2f}s -> {t0+dur_final:5.2f}s (slot {t1:5.2f}s) | {text}")

    with open(OUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(vo_meta, f, indent=2)

    print("2. Synthesizing 126.0 BPM F-Major Funky Nu-Disco / Indie-Pop Music Bed...")
    rng = np.random.default_rng(20261120)
    ir = make_room_ir(rng)
    bus_music = np.zeros((N, 2), dtype=np.float64)
    bus_sfx = np.zeros((N, 2), dtype=np.float64)

    kick = synth_pop_kick()
    snap = synth_finger_snap(rng)
    snare = synth_crisp_snare(rng)

    # F Major / D Minor upbeat nu-disco progression:
    # Bar 0: Fmaj9  | Bar 1: Dm9  | Bar 2: Bbmaj7 | Bar 3: C9sus4 (repeats cleanly every 4 bars = 7.619s!)
    prog_chords = [
        ([174.61, 220.00, 261.63, 329.63, 392.00],  87.31, 130.81),  # Fmaj9  (F2, C3)
        ([146.83, 220.00, 261.63, 329.63, 349.23],  73.42, 110.00),  # Dm9    (D2, A2)
        ([233.08, 293.66, 349.23, 440.00],         116.54,  87.31),  # Bbmaj7 (Bb2, F2)
        ([261.63, 293.66, 349.23, 466.16],         130.81,  98.00),  # C9sus4 (C3, G2)
    ]
    guitar_voicings = [
        [349.23, 440.00, 523.25],
        [349.23, 440.00, 659.25],
        [349.23, 466.16, 587.33],
        [349.23, 466.16, 523.25],
    ]
    # Bright joyful sparkle lead notes for Act 4-5 Optimum Rescue (24.76 - 40.5s)
    lead_notes = [
        (0, 698.46), (3, 783.99), (6, 880.00), (10, 1046.50), (14, 880.00),
    ]

    bar_len = 4.0 * BEAT
    n_bars = int(math.ceil(DUR / bar_len))

    for bi in range(n_bars):
        bt = bi * bar_len
        if bt >= 40.40:
            break
        ch, b_root, b_fifth = prog_chords[bi % 4]
        g_v = guitar_voicings[bi % 4]

        # Section energy shaping matching TOqpg1bV7vhpExhx.mp4's exact 5-act arc!
        in_phone_stop = (23.85 <= bt + 2.0 * BEAT <= 25.00)
        is_nadir = (18.80 <= bt < 24.40)        # Emotional nadir (loft silhouette + double exposure)
        is_rescue = (bt >= 24.60)               # Optimum rescue & bright finale!
        is_ending = (bt >= 38.00)

        # 1. Warm Rhodes Chords (syncopated funk stabs!)
        chord_steps = [(0, 0.95), (6, 0.65), (10, 0.72)] if not is_nadir else [(0, 1.50), (8, 1.20)]
        for st, clen in chord_steps:
            t_c = bt + st * (BEAT * 0.25)
            if t_c >= 40.20 or (23.90 <= t_c <= 24.72):
                continue
            add_at(bus_music, t_c, synth_rhodes_chord(ch, clen * BEAT), gain=(0.72 if is_rescue else 0.58))

        # 2. Funky Slap/Pluck Electric Bassline
        bass_pat = [
            (0, b_root, 0.65, False),
            (3, b_root * 2.0, 0.35, True),
            (6, b_root, 0.45, False),
            (8, b_fifth, 0.60, False),
            (11, b_fifth * 2.0, 0.32, True),
            (14, b_root * 1.122, 0.35, False),
        ] if not is_nadir else [(0, b_root, 1.6, False), (8, b_fifth, 1.4, False)]
        for st, bf, bd, sl in bass_pat:
            t_b = bt + st * (BEAT * 0.25)
            if t_b >= 40.00 or (23.90 <= t_b <= 24.72):
                continue
            add_at(bus_music, t_b, synth_funk_bass(bf, bd * BEAT, slap=sl), gain=(0.68 if is_rescue else 0.56))

        # 3. Four-on-the-Floor Nu-Disco Kick + Finger Snaps / Crisp Snare
        if not is_nadir and not is_ending:
            for st in (0, 4, 8, 12):
                tk = bt + st * (BEAT * 0.25)
                if tk >= 39.80 or (23.90 <= tk <= 24.72):
                    continue
                add_at(bus_music, tk, kick, gain=(0.62 if is_rescue else 0.50))
            for st in (4, 12):
                ts = bt + st * (BEAT * 0.25)
                if ts >= 39.80 or (23.90 <= ts <= 24.72):
                    continue
                add_at(bus_music, ts, snap, gain=0.58, pan=0.14 if st == 4 else -0.14)
                if is_rescue or bi in (2, 3, 4, 5):
                    add_at(bus_music, ts, snare, gain=0.40)

            # 4. Shimmering 16th-note Hi-Hat / Shaker Shuffle
            for st in range(16):
                th = bt + st * (BEAT * 0.25) + (0.009 if st % 2 == 1 else 0.0)
                if th >= 39.80 or (23.90 <= th <= 24.72):
                    continue
                is_op = (st == 14) and (bi % 2 == 1)
                add_at(bus_music, th, synth_shaker_hat(rng, open_hh=is_op),
                       gain=(0.24 if st % 2 == 0 else 0.12), pan=(-0.22 if st % 4 == 0 else 0.22))

            # 5. Funky Muted Guitar Chops (Act 2 & Act 4-5!)
            if bi >= 4:
                for st in (2, 6, 10, 14):
                    tg = bt + st * (BEAT * 0.25)
                    if tg >= 39.50 or (23.90 <= tg <= 24.72):
                        continue
                    add_at(bus_music, tg, synth_muted_guitar_chop(g_v, rng), gain=(0.45 if is_rescue else 0.34), pan=0.28)

        # 6. Uplifting Sparkle Bell Counter-Melody during Optimum Rescue & Sky Finale!
        if is_rescue and bt < 38.50:
            for st, lf in lead_notes:
                tl = bt + st * (BEAT * 0.25)
                if tl >= 39.60:
                    continue
                add_at(bus_music, tl, synth_sparkle_bell(lf, 0.38), gain=0.28, pan=-0.26)

    # Warm final Fmaj9 sparkling resolve chord at 39.60s
    add_at(bus_music, 39.60, synth_rhodes_chord([174.61, 220.00, 261.63, 329.63, 392.00], 1.65), gain=0.68)
    add_at(bus_music, 39.62, synth_sparkle_bell(1046.50, 1.35), gain=0.35, pan=0.20)
    add_at(bus_music, 39.82, synth_sparkle_bell(1396.91, 1.25), gain=0.30, pan=-0.20)

    bus_music = apply_reverb(bus_music, ir, wet=0.16)

    # Smooth vocal-triggered sidechain ducking so narration is 100% crystal clear!
    vo_mono = np.abs(bus_vo[:, 0])
    vo_env = lp(vo_mono, 4.5, order=2)
    vo_env = np.clip(vo_env / 0.14, 0.0, 1.0)
    duck_gain = 1.0 - 0.42 * vo_env  # -4.7 dB smooth transparent ducking during speech!
    bus_music_ducked = bus_music * duck_gain[:, None]

    # 3. Frame-Synced Crisp Editorial SFX (matching TOqpg1bV7vhpExhx.mp4's exact moments!)
    # Shot 1: diagonal alert text hook ding
    add_at(bus_sfx, 0.42, sfx_ui_ding(1174.66), gain=0.55)
    # Shot 2: phone counter rolling alert dings
    for idx, dt in enumerate([3.32, 3.60, 3.92, 4.24]):
        add_at(bus_sfx, dt, sfx_ui_ding(987.77 + idx * 110.0, 0.16), gain=0.42, pan=0.24)
    # Shot 4: Yellow -> Mint retro pixel mosaic wipe!
    add_at(bus_sfx, 6.28, sfx_pixel_wipe(rng), gain=0.68)
    # Shot 5: Rack-focus pop
    add_at(bus_sfx, 10.10, sfx_click(1900.0), gain=0.52)
    # Shot 6: Floating X alert cards pop-in
    for idx, ct in enumerate([11.65, 11.90, 12.15]):
        add_at(bus_sfx, ct, sfx_click(2100.0 + idx * 240.0), gain=0.38, pan=-0.30 + idx * 0.20)
    # Shot 8 -> 9: 180-degree gravity sky flip whoosh!
    add_at(bus_sfx, 14.52, sfx_whoosh(rng, 0.42, pitch_up=True), gain=0.68)
    # Shot 10 -> 11: Red marker drawing circle on calendar + crash-zoom punch
    add_at(bus_sfx, 16.82, sfx_marker_circle(rng), gain=0.72, pan=-0.18)
    add_at(bus_sfx, 17.54, sfx_whoosh(rng, 0.24, pitch_up=False), gain=0.58)
    # Shot 14 -> 15: THROWING OLD NODE / PHONE AWAY!
    add_at(bus_sfx, 23.86, sfx_phone_toss(rng), gain=0.86)
    # Shot 16 -> 17: Optimum Hub UI messages & Deploy button click!
    add_at(bus_sfx, 25.05, sfx_whoosh(rng, 0.34, pitch_up=True), gain=0.52)
    add_at(bus_sfx, 26.85, sfx_ui_ding(1318.51, 0.18), gain=0.48, pan=-0.15)
    add_at(bus_sfx, 27.65, sfx_ui_ding(1567.98, 0.18), gain=0.48, pan=0.15)
    add_at(bus_sfx, 28.38, sfx_click(2500.0), gain=0.68)
    add_at(bus_sfx, 28.44, sfx_ui_ding(1760.00, 0.28), gain=0.52)
    # Shot 18: Curved shoulder arc text pops
    for idx, st in enumerate([29.85, 30.85, 31.85]):
        add_at(bus_sfx, st, sfx_click(2150.0 + idx * 220.0), gain=0.44, pan=-0.28 + idx * 0.28)
    # Shot 20 -> 21: Walk-off Optimum reveal + Sky CTA chime
    add_at(bus_sfx, 34.80, sfx_whoosh(rng, 0.38, pitch_up=True), gain=0.54)
    add_at(bus_sfx, 39.25, sfx_ui_ding(1567.98, 0.35), gain=0.50)

    bus_sfx = apply_reverb(bus_sfx, ir, wet=0.14)

    # Final studio broadcast mix
    mix = bus_vo * 1.05 + bus_music_ducked * 0.62 + bus_sfx * 0.76

    # Clean smooth fade-out on final 0.50s
    fn = int(0.50 * SR)
    mix[-fn:, :] *= np.linspace(1.0, 0.0, fn)[:, None] ** 1.4

    # Warm gentle limiting + broadcast-safe -1.50 dBFS WAV ceiling (0% AAC clipping!)
    mix = np.tanh(mix * 1.18)
    pk = np.max(np.abs(mix)) + 1e-9
    target_pk = 10.0 ** (-1.5 / 20.0)
    mix = mix * (target_pk / pk)

    rms_db = 20.0 * math.log10(math.sqrt(float(np.mean(mix ** 2)) + 1e-12))
    pk_db = 20.0 * math.log10(float(np.max(np.abs(mix))))

    pcm16 = np.clip(np.round(mix * 32767.0), -32768, 32767).astype(np.int16)
    with wave.open(OUT_WAV, 'wb') as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm16.tobytes())

    print(f"DONE! Saved {OUT_WAV} | Duration: {len(pcm16)/SR:.4f}s | RMS: {rms_db:.2f} dBFS | Peak: {pk_db:.2f} dBFS")


if __name__ == '__main__':
    main()
