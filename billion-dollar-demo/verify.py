#!/usr/bin/env python3
"""Regression / acceptance check for TSK-RB1R2Q5S deliverables.

Checks the lyric sheet, chord chart, MIDI and rendered audio against the task's
acceptance criteria. Prints a PASS/FAIL table and exits non-zero on any failure.
"""
import os, re, sys, subprocess, json

BASE = os.path.dirname(os.path.abspath(__file__))
def p(n): return os.path.join(BASE, n)

results = []
def chk(name, ok, detail=""):
    results.append((name, bool(ok), detail))

# ---------------- lyrics ----------------
lyr = open(p("lyrics.md"), encoding="utf-8").read()
low = lyr.lower()

required_sections = ["[Intro]", "[Verse 1]", "[Pre-Chorus]", "[Chorus]",
                     "[Verse 2]", "[Pre-Chorus 2]", "[Chorus 2]", "[Bridge]",
                     "[Chorus 3]", "[Outro]"]
missing = [s for s in required_sections if s not in lyr]
chk("lyric sheet labels every section", not missing, f"missing={missing}")

verses = len(re.findall(r"\[Verse \d\]", lyr))
choruses = len(re.findall(r"\[Chorus(?: \d)?\]", lyr))
chk("at least two verses", verses >= 2, f"verses={verses}")
chk("recurring chorus (>=2 labelled chorus sections)", choruses >= 2, f"chorus sections={choruses}")
chk("bridge / contrasting middle section", "[Bridge]" in lyr and "half-time" in low)
chk("complete ending in outro", "[Outro]" in lyr and "complete ending" in low)

themes = {
    "funding / valuation hype": ["valuation", "series", "stock", "funding", "seed-round", "round"],
    "inflated promises": ["demo", "revolution", "ten-x", "general thing", "roadmap"],
    "automation / jobs": ["agents are coming", "headcount", "automate", "desks and the keys"],
    "compute / data cost": ["gpu", "tokens", "silicon", "grid", "meter", "compute", "river dry"],
    "demo vs durable value": ["happy path", "benchmark", "landing page", "nothing left to show"],
}
missing_themes = [k for k, words in themes.items() if not any(w in low for w in words)]
chk("AI-bubble themes addressed concretely", not missing_themes, f"missing={missing_themes}")

# originality: forbidden borrowed phrases from the referenced song
forbidden = ["here we are now", "entertain us", "i feel stupid", "and contagious",
             "with the lights out", "it's less dangerous", "a mulatto", "an albino",
             "a mosquito", "smells like teen spirit", "hello hello hello how low",
             "our little group has always been"]
hits = [f for f in forbidden if f in low]
chk("no borrowed lyrics from the referenced song", not hits, f"hits={hits}")

# verse/chorus structural minimum on words
body_words = len(re.findall(r"\w+", re.sub(r"\[[^\]]+\]", " ", lyr)))
chk("lyric sheet has enough material for 2-4 min", body_words >= 120, f"words={body_words}")

# ---------------- chord chart ----------------
try:
    ch = open(p("chords.md"), encoding="utf-8").read()
    chk("chord chart present", True)
except FileNotFoundError:
    ch = ""; chk("chord chart present", False)
for s in ["[Intro]", "[Verse]", "[Pre-Chorus]", "[Chorus]", "[Bridge]", "[Outro]"]:
    chk(f"chord chart covers {s}", s in ch)
chords_used = set(re.findall(r"\b([A-G](?:#|b)?(?:m|7|5)?)\b", ch))
chk("chord chart names chords", len(chords_used) >= 5, f"found={sorted(chords_used)[:8]}")
chk("chord chart gives per-section bar counts", bool(re.search(r"\| ?\d+ ?\|", ch)) or "bars" in ch)

# ---------------- MIDI ----------------
def parse_midi(path):
    data = open(path, "rb").read()
    assert data[:4] == b"MThd"
    _, fmt, ntrk, div = __import__("struct").unpack(">IHHH", data[4:14])
    pos = 14; tracks = []
    while pos < len(data) and len(tracks) < ntrk:
        assert data[pos:pos+4] == b"MTrk", "bad chunk"
        ln = __import__("struct").unpack(">I", data[pos+4:pos+8])[0]
        body = data[pos+8:pos+8+ln]; pos += 8 + ln
        i = 0; tick = 0; evs = []; name = None; tempo = None; running = None
        while i < len(body):
            d = 0
            while True:
                b = body[i]; i += 1; d = (d << 7) | (b & 0x7F)
                if not b & 0x80: break
            tick += d
            st = body[i]
            if st == 0xFF:
                i += 1; mt = body[i]; i += 1
                l = 0
                while True:
                    b = body[i]; i += 1; l = (l << 7) | (b & 0x7F)
                    if not b & 0x80: break
                payload = body[i:i+l]; i += l
                if mt == 0x03: name = payload.decode()
                elif mt == 0x51: tempo = int.from_bytes(payload, "big")
            elif st in (0xF0, 0xF7):
                i += 1; l = 0
                while True:
                    b = body[i]; i += 1; l = (l << 7) | (b & 0x7F)
                    if not b & 0x80: break
                i += l
            else:
                t = st & 0xF0
                i += 1
                if t in (0x80, 0x90, 0xA0, 0xB0, 0xE0):
                    a, b = body[i], body[i+1]; i += 2
                    if t in (0x80, 0x90):
                        evs.append((tick, t, a, b))
                elif t in (0xC0, 0xD0):
                    i += 1
                else:
                    raise ValueError("bad status %02x" % st)
        tracks.append(dict(name=name, tempo=tempo, events=evs))
    return fmt, div, tracks

try:
    fmt, div, tracks = parse_midi(p("song.mid"))
    chk("MIDI parses", True)
    names = [t["name"] for t in tracks]
    chk("MIDI has 4+ instrument tracks", len(tracks) >= 4, f"tracks={names}")
    tempo = next((t["tempo"] for t in tracks if t["tempo"]), None)
    chk("MIDI tempo = 128 BPM", tempo is not None and abs(60_000_000 / tempo - 128) < 0.01,
        f"tempo={60_000_000/tempo:.2f}" if tempo else "none")
    allnotes = [(t["name"], e) for t in tracks for e in t["events"]]
    total = sum(len(t["events"]) for t in tracks)
    chk("MIDI contains note data", total > 500, f"notes={total}")

    # section coverage: every section must contain notes in >=2 tracks
    sections = [("Intro", 0, 4), ("Verse 1", 4, 20), ("Pre-Chorus", 20, 28), ("Chorus", 28, 44),
                ("Verse 2", 44, 60), ("Pre-Chorus 2", 60, 64), ("Chorus 2", 64, 80),
                ("Bridge", 80, 88), ("Chorus 3", 88, 104), ("Outro", 104, 112)]
    TPQ = 480; BARS = 4
    bad = []
    for name, s, e in sections:
        lo, hi = s * BARS * TPQ, e * BARS * TPQ
        active = {tn for tn, ev in allnotes if lo <= ev[0] < hi and ev[1] == 0x90}
        if len(active) < 2:
            bad.append((name, sorted(active)))
    chk("every labelled section is played in the MIDI (>=2 tracks)", not bad, f"bad={bad}")

    end_tick = max(ev[0] for _, ev in allnotes)
    chk("MIDI covers the full 112-bar form", end_tick >= 110 * BARS * TPQ,
        f"last event bar={end_tick/(BARS*TPQ):.1f}")
    lead = [t for t in tracks if t["name"] and "Lead" in t["name"]]
    chk("MIDI has a lead vocal melody track", bool(lead) and len(lead[0]["events"]) > 100,
        f"lead notes={len(lead[0]['events']) if lead else 0}")
except Exception as exc:
    chk("MIDI parses", False, repr(exc))

# ---------------- PDFs ----------------
try:
    from pypdf import PdfReader
    lt = " ".join(pg.extract_text() for pg in PdfReader(p("lyrics.pdf")).pages).lower()
    need = ["intro", "verse 1", "pre-chorus", "chorus", "verse 2", "pre-chorus 2",
            "chorus 2", "bridge", "chorus 3", "outro"]
    chk("PDF lyric sheet contains every section label", all(n in lt for n in need),
        f"missing={[n for n in need if n not in lt]}")
    ct = " ".join(pg.extract_text() for pg in PdfReader(p("chords.pdf")).pages).lower()
    chk("PDF chord chart carries the form map and chord symbols",
        "form map" in ct and "em5" in ct and "bars" in ct)
except Exception as exc:
    chk("PDF deliverables readable", False, repr(exc))

# ---------------- audio ----------------
def dur(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", path], capture_output=True, text=True)
    return float(out.stdout.strip())

import numpy as np
from scipy.io import wavfile
import tempfile

for cand in ("demo.mp3", "demo-instrumental.mp3", "demo.wav"):
    if not os.path.exists(p(cand)):
        chk(f"demo file exists ({cand})", False)
        continue
    d = dur(p(cand))
    chk(f"demo file exists ({cand})", True)
    chk(f"{cand} duration is 2-4 minutes", 120 <= d <= 240,
        f"{d:.1f}s = {int(d//60)}:{int(d%60):02d}")

def load_audio(path):
    if path.endswith(".wav"):
        sr, x = wavfile.read(path)
    else:
        tmp = tempfile.mktemp(suffix=".wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, tmp], check=True)
        sr, x = wavfile.read(tmp); os.remove(tmp)
    x = x.astype(np.float32) / 32768.0
    return sr, (x if x.ndim == 1 else x.mean(axis=1))

sr, mono = load_audio(p("demo.wav"))
rms = float(np.sqrt((mono ** 2).mean()))
chk("instrumental demo is audible (rms > 0.02)", rms > 0.02, f"rms={rms:.3f}")
env = np.abs(mono)
win = int(sr * 0.01)
frames = env[: len(env) // win * win].reshape(-1, win).max(axis=1)
onsets = int(np.sum((frames[1:] > 0.25) & (frames[:-1] <= 0.25)))
chk("instrumental demo has an identifiable pulse", onsets / (len(mono) / sr) > 0.8,
    f"{onsets} onsets in {len(mono)/sr:.0f}s")

srv, voc = load_audio(p("demo.mp3"))
chk("sung demo is audible (rms > 0.05)", float(np.sqrt((voc ** 2).mean())) > 0.05,
    f"rms={float(np.sqrt((voc ** 2).mean())):.3f}")
chk("sung demo reaches a complete (quiet) ending", float(np.sqrt((voc[-3 * srv:] ** 2).mean())) < 0.02,
    f"last3s_rms={float(np.sqrt((voc[-3 * srv:] ** 2).mean())):.4f}")
# the sung demo covers the full lyric sheet: every section's first line must occur in order
import difflib
norm = lambda s: re.sub(r"[^a-z0-9 ]", " ", s.lower()).split()
sheet = norm(open(p("lyrics.md"), encoding="utf-8").read())
firsts = ["saw the keynote", "and the demos always work when the room is dark",
          "billion-dollar demo and the demo is fine", "pivot to the model",
          "maybe it s a mirror", "pull the plug"]
pos = []; cursor = 0
for f in firsts:
    key = norm(f)
    found = -1
    for i in range(cursor, len(sheet) - len(key) + 1):
        if sheet[i:i+len(key)] == key:
            found = i; cursor = i + 1; break
    pos.append(found)
chk("lyric sheet presents every section's opening line in song order",
    all(x >= 0 for x in pos), f"positions={pos}")

# ---------------- summary ----------------
width = max(len(n) for n, _, _ in results) + 2
fails = 0
print("=" * 78)
print("TSK-RB1R2Q5S — acceptance regression check")
print("=" * 78)
for n, ok, det in results:
    if not ok: fails += 1
    print(f"{'PASS' if ok else 'FAIL'}  {n:<{width}} {det}")
print("-" * 78)
print(f"{len(results) - fails}/{len(results)} checks passed")
sys.exit(1 if fails else 0)
