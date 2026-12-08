#!/usr/bin/env python3
"""Score, MIDI writer and audio renderer for 'Billion-Dollar Demo' (TSK-RB1R2Q5S).

One shared score -> song.mid (4 tracks) + demo.wav (synthesized band + lead melody).
No external sample libraries, no paid APIs.
"""
import math, os, struct
import numpy as np
from scipy.io import wavfile
from scipy.signal import lfilter

SR = 44100
BPM = 128.0
BEAT = 60.0 / BPM          # 0.46875 s
BAR = 4 * BEAT             # 1.875 s
TPQ = 480                  # ticks per quarter note

CHORDS = {
    "Em": dict(root=40, iv=[0, 7, 12], bass=28),
    "C":  dict(root=48, iv=[0, 7, 12], bass=36),
    "D":  dict(root=50, iv=[0, 7, 12], bass=38),
    "Bm": dict(root=47, iv=[0, 7, 12], bass=35),
    "Am": dict(root=45, iv=[0, 7, 12], bass=33),
    "G":  dict(root=43, iv=[0, 7, 12], bass=31),
    "B7": dict(root=47, iv=[0, 7, 10], bass=35),
}

SECTIONS = [
    dict(name="Intro",        start=0,   bars=4,   chords=["Em", "C", "D", "Bm"], kind="intro"),
    dict(name="Verse 1",      start=4,   bars=16,  chords=["Em", "Am", "C", "B7"], kind="verse"),
    dict(name="Pre-Chorus",   start=20,  bars=8,   chords=["C", "D", "Bm", "Em"], kind="pre"),
    dict(name="Chorus",       start=28,  bars=16,  chords=["C", "G", "D", "Em"], kind="chorus"),
    dict(name="Verse 2",      start=44,  bars=16,  chords=["Em", "Am", "C", "B7"], kind="verse"),
    dict(name="Pre-Chorus 2", start=60,  bars=4,   chords=["C", "D", "Bm", "Em"], kind="pre"),
    dict(name="Chorus 2",     start=64,  bars=16,  chords=["C", "G", "D", "Em"], kind="chorus"),
    dict(name="Bridge",       start=80,  bars=8,   chords=["Am", "Am", "C", "D", "Am", "Am", "C", "B7"], kind="bridge"),
    dict(name="Chorus 3",     start=88,  bars=16,  chords=["C", "G", "D", "Em"], kind="chorus"),
    dict(name="Outro",        start=104, bars=8,   chords=["Em", "C", "G", "D", "Em", "C", "Em", "Em"], kind="outro"),
]
TOTAL_BARS = SECTIONS[-1]["start"] + SECTIONS[-1]["bars"]   # 112

# ---------- melody ----------
# rhythm templates: durations (in beats) per bar
R_VERSE = [0.5, 0.5, 1.0, 2.0]
R_CHORUS = [1.0, 0.5, 0.5, 2.0]
R_PRE = [1.0, 1.0, 1.0, 1.0]

VERSE_PHRASES = [
    [59, 59, 62, 64,  62, 59, 57, 59],
    [57, 59, 62, 64,  62, 64, 66, 64],
    [64, 64, 67, 66,  64, 62, 59, 62],
    [59, 62, 64, 62,  57, 55, 57, 59],
]
VERSE_PHRASE_2_END = [59, 62, 64, 67,  66, 64, 62, 59]
CHORUS_PHRASE = [67, 67, 69, 67,  64, 62, 64, 62,  62, 64, 67, 69,  67, 64, 62, 64]
PRE_PHRASE = [64, 64, 67, 64,  66, 66, 69, 69,  66, 64, 62, 62,  59, 62, 64, 64]
BRIDGE = [
    (0, 2, 69), (1, 2, 67), (2, 2, 64), (3, 2, 62),
    (4, 2, 67), (5, 2, 69), (6, 2, 66), (7, 2, 69),
    (8, 1, 69), (9, 0.5, 69), (9.5, 0.5, 71), (10, 2, 72), (12, 1, 71),
    (13, 0.5, 69), (13.5, 0.5, 67), (14, 1, 67), (15, 1, 69),
    (16, 1, 72), (17, 1, 74), (18, 2, 71),
    (20, 1, 71), (21, 1, 69), (22, 2, 66),
]
OUTRO = [(0, 2, 59), (2, 2, 64), (4, 2, 67), (6, 2, 64), (8, 2, 62), (10, 2, 59),
         (16, 2, 64), (18, 2, 67), (20, 4, 64)]

def melody_events():
    ev = []  # (bar, beat, pitch, dur_beats, vel)
    def add_phrase(bar0, pills, rhythm, vel=100):
        nb = 0
        for i, p in enumerate(pills):
            b = nb % len(rhythm)
            beat = (nb // len(rhythm)) * 4.0 + sum(rhythm[:b])
            ev.append((bar0 + nb // len(rhythm), beat, p, rhythm[b], vel))
            nb += 1
    v1 = VERSE_PHRASES
    for i, ph in enumerate(v1):
        add_phrase(4 + i * 2, ph, R_VERSE, 96)
    for i, ph in enumerate(v1[:3] + [VERSE_PHRASE_2_END]):
        add_phrase(44 + i * 2, ph, R_VERSE, 100)
    for i in range(2):
        add_phrase(20 + i * 4, PRE_PHRASE, R_PRE, 104)
    add_phrase(60, PRE_PHRASE, R_PRE, 108)
    for i in range(4):
        add_phrase(28 + i * 4, CHORUS_PHRASE, R_CHORUS, 112)
        add_phrase(64 + i * 4, CHORUS_PHRASE, R_CHORUS, 112)
        add_phrase(88 + i * 4, CHORUS_PHRASE, R_CHORUS, 116)
    for beat, dur, p in BRIDGE:
        ev.append((80 + int(beat // 4), beat % 4, p, dur, 92 if beat < 8 else 110))
    for beat, dur, p in OUTRO:
        ev.append((104 + int(beat // 4), beat % 4, p, dur, 96))
    return ev

def chord_at(bar):
    for s in SECTIONS:
        if s["start"] <= bar < s["start"] + s["bars"]:
            return s["chords"][(bar - s["start"]) % len(s["chords"])], s
    raise ValueError(bar)

def section_of(bar):
    for s in SECTIONS:
        if s["start"] <= bar < s["start"] + s["bars"]:
            return s
    raise ValueError(bar)

# ---------- arrangement ----------
def guitar_events():
    """list of (bar, beat, dur, pitches(list), vel)"""
    ev = []
    for bar in range(TOTAL_BARS):
        ch, sec = chord_at(bar)
        kind = sec["kind"]
        rel = bar - sec["start"]
        c = CHORDS[ch]
        ps = [c["root"] + i for i in c["iv"]]
        if kind == "intro":
            if rel < 2:
                ev.append((bar, 0, 4, ps, 78))          # sustained feedback swell
            else:
                for k in range(8):
                    ev.append((bar, k * 0.5, 0.42, ps, 96))
        elif kind == "verse":
            for k in range(8):
                ev.append((bar, k * 0.5, 0.42, ps, 84 if k % 2 == 0 else 74))
        elif kind == "pre":
            for k in range(8):
                ev.append((bar, k * 0.5, 0.42, ps, 100 if k % 2 == 0 else 88))
        elif kind == "chorus":
            for k in range(8):
                ev.append((bar, k * 0.5, 0.42, ps, 108 if k % 2 == 0 else 96))
        elif kind == "bridge":
            if rel < 2:
                for k in range(4):
                    ev.append((bar, k, 0.9, [ps[0] + 12], 70))   # clean arpeggio-ish
            elif rel < 4:
                ev.append((bar, 0, 4, ps, 82))
            else:
                for k in range(8):
                    ev.append((bar, k * 0.5, 0.42, ps, 92 + (rel - 4) * 3))
        elif kind == "outro":
            if rel <= 5:
                for k in range(8):
                    ev.append((bar, k * 0.5, 0.42, ps, 104 if k % 2 == 0 else 92))
            elif rel == 6:
                ev.append((bar, 0, 1.6, ps, 120))
            else:
                ev.append((bar, 0, 3.6, ps, 122))           # final ring
    return ev

def bass_events():
    ev = []
    for bar in range(TOTAL_BARS):
        ch, sec = chord_at(bar)
        c = CHORDS[ch]
        kind = sec["kind"]
        rel = bar - sec["start"]
        b = c["bass"]
        if kind == "intro" and rel < 2:
            continue
        if kind == "bridge" and rel < 4:
            ev.append((bar, 0, 4, b, 80)); continue
        if kind == "outro" and rel >= 7:
            ev.append((bar, 0, 3.6, b, 118)); continue
        if kind == "outro" and rel == 6:
            ev.append((bar, 0, 1.6, b, 116)); continue
        for k in range(8):
            vel = 96 if k % 2 == 0 else 80
            if kind == "verse": vel -= 8
            ev.append((bar, k * 0.5, 0.42, b, vel))
    return ev

def drum_events():
    """(bar, beat, drum_code, vel)"""
    ev = []
    K, S, H, O, C = 36, 38, 42, 46, 49
    for bar in range(TOTAL_BARS):
        ch, sec = chord_at(bar)
        kind = sec["kind"]; rel = bar - sec["start"]
        if kind == "intro":
            if rel >= 2:
                ev += [(bar, 0, K, 100), (bar, 2, K, 90)]
                ev += [(bar, k * 0.5, H, 70) for k in range(8)]
            continue
        if kind == "verse":
            ev += [(bar, 0, K, 105), (bar, 2, K, 95), (bar, 1, S, 100), (bar, 3, S, 100)]
            ev += [(bar, k * 0.5, H, 68) for k in range(8)]
            continue
        if kind == "pre":
            ev += [(bar, 0, K, 108), (bar, 2, K, 100), (bar, 1, S, 105), (bar, 3, S, 105)]
            ev += [(bar, k * 0.5, H, 74) for k in range(8)]
            if rel == sec["bars"] - 1:
                ev += [(bar, k * 0.25, S, 60 + k * 6) for k in range(8, 16)]
            continue
        if kind == "chorus":
            if rel % 4 == 0:
                ev.append((bar, 0, C, 112))
            ev += [(bar, 0, K, 112), (bar, 1.5, K, 96), (bar, 2, K, 108)]
            ev += [(bar, 1, S, 110), (bar, 3, S, 110)]
            ev += [(bar, k * 0.5, O if k % 2 else H, 88) for k in range(8)]
            continue
        if kind == "bridge":
            if rel < 2:
                continue
            if rel < 4:
                ev.append((bar, 0, K, 88))
                ev += [(bar, k, H, 62) for k in range(4)]
                continue
            ev += [(bar, 0, K, 100), (bar, 2, K, 100)]
            ev += [(bar, k * 0.5, S, 70 + (rel - 4) * 12) for k in range(8)]
            if rel == 7:
                ev += [(bar, k * 0.25, S, 90 + k) for k in range(16)]
            continue
        if kind == "outro":
            if rel <= 5:
                ev += [(bar, 0, K, 112), (bar, 1.5, K, 96), (bar, 2, K, 108)]
                ev += [(bar, 1, S, 108), (bar, 3, S, 108)]
                ev += [(bar, k * 0.5, H if k % 2 else O, 86) for k in range(8)]
            elif rel == 6:
                ev += [(bar, 0, C, 118), (bar, 0, K, 118), (bar, 0, S, 112)]
            else:
                ev += [(bar, 0, C, 124), (bar, 0, K, 124), (bar, 0, S, 118)]
            continue
    return ev

# ---------- MIDI ----------
def vlq(n):
    out = [n & 0x7F]; n >>= 7
    while n:
        out.insert(0, (n & 0x7F) | 0x80); n >>= 7
    return bytes(out)

def track_bytes(name, events):
    """events: list of (tick, bytes)"""
    events.sort(key=lambda e: e[0])
    data = b""
    data += vlq(0) + b"\xff\x03" + vlq(len(name.encode())) + name.encode()
    prev = 0
    for tick, ev in events:
        data += vlq(tick - prev) + ev
        prev = tick
    data += vlq(0) + b"\xff\x2f\x00"
    return b"MTrk" + struct.pack(">I", len(data)) + data

def t(bar, beat):
    return int(round((bar * 4 + beat) * TPQ))

def write_midi(path):
    # track 0: tempo map
    us = int(round(60_000_000 / BPM))
    meta = [(0, b"\xff\x51\x03" + us.to_bytes(3, "big")),
            (0, b"\xff\x58\x04\x04\x02\x18\x08"),
            (0, b"\xff\x03" + vlq(len("Billion-Dollar Demo")) + b"Billion-Dollar Demo")]
    tr0 = track_bytes("Tempo Map", meta)

    # lead
    lead = [(0, bytes([0xC0, 81]))]
    for bar, beat, p, dur, vel in melody_events():
        st = t(bar, beat); en = t(bar, beat + dur) - 8
        lead.append((st, bytes([0x90, p, vel])))
        lead.append((en, bytes([0x80, p, 64])))
    tr1 = track_bytes("Lead Vocal Melody", lead)

    # guitar
    gt = [(0, bytes([0xC1, 30]))]
    for bar, beat, dur, ps, vel in guitar_events():
        st = t(bar, beat); en = max(st + 20, t(bar, beat + dur) - 6)
        for p in ps:
            gt.append((st, bytes([0x91, p, vel])))
            gt.append((en, bytes([0x81, p, 64])))
    tr2 = track_bytes("Distortion Guitar", gt)

    # bass
    bs = [(0, bytes([0xC2, 34]))]
    for bar, beat, dur, p, vel in bass_events():
        st = t(bar, beat); en = max(st + 20, t(bar, beat + dur) - 6)
        bs.append((st, bytes([0x92, p, vel])))
        bs.append((en, bytes([0x82, p, 64])))
    tr3 = track_bytes("Bass", bs)

    # drums
    dr = [(0, bytes([0xC9, 0]))]
    for bar, beat, code, vel in drum_events():
        st = t(bar, beat)
        dr.append((st, bytes([0x99, code, min(127, vel)])))
        dr.append((st + 60, bytes([0x89, code, 64])))

    tr4 = track_bytes("Drums", dr)

    hdr = b"MThd" + struct.pack(">IHHH", 6, 1, 5, TPQ)
    with open(path, "wb") as f:
        f.write(hdr + tr0 + tr1 + tr2 + tr3 + tr4)

# ---------- audio ----------
def env_ad(n, attack, decay_to, release):
    a = max(1, int(attack * SR)); r = max(1, int(release * SR))
    e = np.ones(n, dtype=np.float32)
    a = min(a, n); e[:a] = np.linspace(0, 1, a, dtype=np.float32) ** 0.6
    if a < n:
        e[a:] = decay_to + (1 - decay_to) * np.exp(-np.arange(n - a) / (0.35 * SR))
    r = min(r, n)
    e[n - r:] *= np.linspace(1, 0, r, dtype=np.float32)
    return e

def lowpass(x, cutoff, order=1):
    a = math.exp(-2 * math.pi * cutoff / SR)
    b = [1 - a]; aa = [1, -a]
    y = x
    for _ in range(order):
        y = lfilter(b, aa, y).astype(np.float32)
    return y

def saw(freq, n, phase0=0.0):
    ph = (np.arange(n, dtype=np.float32) * (freq / SR) + phase0) % 1.0
    return (2.0 * ph - 1.0).astype(np.float32)

def add(buf, start, sig, gain=1.0):
    i = int(start * SR)
    if i < 0: sig = sig[-i:]; i = 0
    j = min(len(buf), i + len(sig))
    if j <= i: return
    buf[i:j] += sig[: j - i] * gain

def synth(path):
    N = int(math.ceil(TOTAL_BARS * BAR * SR)) + SR
    gtr = np.zeros(N, dtype=np.float32)
    bas = np.zeros(N, dtype=np.float32)
    led = np.zeros(N, dtype=np.float32)
    drm = np.zeros(N, dtype=np.float32)

    # guitar
    for bar, beat, dur, ps, vel in guitar_events():
        dur_s = max(dur * BEAT, 0.12)
        n = int(dur_s * SR) + int(0.08 * SR)
        if bar >= TOTAL_BARS - 1 and dur > 3:
            n = int(dur_s * SR) + int(0.6 * SR)
        sig = np.zeros(n, dtype=np.float32)
        for idx, p in enumerate(ps):
            f = 440.0 * 2 ** ((p - 69) / 12.0)
            for det in (-0.15, 0.0, 0.15):
                sig += saw(f * 2 ** (det / 12.0), n, phase0=(idx * 0.3 + det) % 1.0) / 3.0
        sig = np.tanh(sig * 2.6)
        sig = lowpass(sig, 2300, 2)
        e = env_ad(n, 0.006, 0.55, 0.09 if dur < 2 else 0.5)
        add(gtr, (bar * 4 + beat) * BEAT, sig * e, (vel / 127.0) * 0.30)

    # bass
    for bar, beat, dur, p, vel in bass_events():
        dur_s = max(dur * BEAT, 0.12)
        n = int(dur_s * SR) + int(0.1 * SR)
        if dur > 3: n = int(dur_s * SR) + int(0.7 * SR)
        f = 440.0 * 2 ** ((p - 69) / 12.0)
        sig = np.sin(2 * np.pi * f * np.arange(n) / SR).astype(np.float32)
        sig += 0.35 * saw(f, n)
        sig = lowpass(sig, 420, 2)
        e = env_ad(n, 0.008, 0.7, 0.09 if dur < 2 else 0.6)
        add(bas, (bar * 4 + beat) * BEAT, sig * e, (vel / 127.0) * 0.55)

    # lead
    for bar, beat, p, dur, vel in melody_events():
        dur_s = max(dur * BEAT, 0.15)
        n = int(dur_s * SR) + int(0.12 * SR)
        f0 = 440.0 * 2 ** ((p - 69) / 12.0)
        tt = np.arange(n) / SR
        vib = 0.006 * np.clip((tt - 0.16) / 0.25, 0, 1) * np.sin(2 * np.pi * 5.4 * tt)
        ph = (np.cumsum(f0 * (1 + vib) / SR) % 1.0).astype(np.float32)
        sig = (2 * ph - 1).astype(np.float32)
        sig += 0.5 * np.sin(2 * np.pi * np.cumsum(f0 * (1 + vib) * 2 / SR) % (2 * np.pi)).astype(np.float32)
        sig = np.tanh(sig * 1.4)
        sig = lowpass(sig, 3200, 2)
        e = env_ad(n, 0.02, 0.72, 0.12)
        add(led, (bar * 4 + beat) * BEAT, sig * e, (vel / 127.0) * 0.34)

    # drums
    def kick(n):
        tt = np.arange(n) / SR
        f = 120 * np.exp(-tt * 28) + 46
        s = np.sin(2 * np.pi * np.cumsum(f) / SR).astype(np.float32)
        return s * np.exp(-tt * 9)

    def snare(n):
        tt = np.arange(n) / SR
        nz = np.random.default_rng(7).normal(0, 1, n).astype(np.float32)
        nz = lowpass(nz, 5200, 1) - lowpass(nz, 700, 1)
        tone = np.sin(2 * np.pi * 185 * tt).astype(np.float32)
        return (0.85 * nz * np.exp(-tt * 22) + 0.45 * tone * np.exp(-tt * 30))

    def hat(n, open_=False):
        tt = np.arange(n) / SR
        nz = np.random.default_rng(11).normal(0, 1, n).astype(np.float32)
        nz = nz - lowpass(nz, 6500, 1)
        return nz * np.exp(-tt * (14 if open_ else 45))

    def crash(n):
        tt = np.arange(n) / SR
        nz = np.random.default_rng(13).normal(0, 1, n).astype(np.float32)
        nz = nz - lowpass(nz, 4000, 1)
        return nz * np.exp(-tt * 3.2)

    for bar, beat, code, vel in drum_events():
        st = (bar * 4 + beat) * BEAT
        g = (vel / 127.0)
        if code == 36:
            add(drm, st, kick(int(0.38 * SR)), g * 0.95)
        elif code == 38:
            add(drm, st, snare(int(0.26 * SR)), g * 0.55)
        elif code == 42:
            add(drm, st, hat(int(0.09 * SR)), g * 0.20)
        elif code == 46:
            add(drm, st, hat(int(0.20 * SR), True), g * 0.20)
        elif code == 49:
            add(drm, st, crash(int(1.6 * SR)), g * 0.35)

    mix = gtr * 1.0 + bas * 1.0 + led * 1.0 + drm * 1.0
    # final trim: end at last bar
    end = int(TOTAL_BARS * BAR * SR)
    mix = mix[: end + int(0.9 * SR)]
    fade = int(0.5 * SR)
    mix[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)
    peak = float(np.max(np.abs(mix)))
    mix = np.tanh(mix / max(peak, 1e-6) * 1.3) * 0.88
    wavfile.write(path, SR, (mix * 32767).astype(np.int16))
    return len(mix) / SR

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(here, exist_ok=True)
    write_midi(os.path.join(here, "song.mid"))
    secs = synth(os.path.join(here, "demo.wav"))
    print("midi events ok; audio seconds = %.2f (%.2f min)" % (secs, secs / 60))
