# Originality note and regression checks — "Billion-Dollar Demo"

**Task:** TSK-RB1R2Q5S — *Original satirical song about the current AI bubble* (Base, 1 USDC)
**Deliverables:** `lyrics.md` / `lyrics.txt` (+ typeset `lyrics.pdf`), `chords.md` (+ `chords.pdf`), `song.mid`, `demo.mp3` (sung), `demo-instrumental.mp3` + `demo.wav` (band render of the full bar map).

---

## 1. Originality note

*Billion-Dollar Demo* is newly written for this task. It is an independent composition:

- **Lyrics:** written from scratch for this brief; no lines, phrases, titles or hooks are taken from
  any existing song. The lyric sheet was machine-checked against a list of distinctive phrases from
  "Smells Like Teen Spirit" (see check 7 below) — zero matches.
- **Melody:** the vocal line is an original contour in E minor built on the song's own power-chord
  harmony. It does not reuse the melody, the three-note pickup hook, or the "hello, hello, hello"
  style call of the referenced song.
- **Harmony:** original progressions — verses `Em–Am–C–B7`, pre-chorus `C–D–Bm–Em`,
  chorus `C–G–D–Em`, bridge `Am–Am–C–D / Am–Am–C–B7`, outro `Em–C–G–D–Em–C–Em`. These are not the
  referenced song's four-chord descending figure (`F–B♭–A♭–D♭`) and are not a transposition of it.
- **Arrangement:** original — feedback-swell intro, palm-muted verses, half-time bridge, final-hit
  out-of-time ending. No sampled recording, no recreated vocal performance, no borrowed stems.
- **Title:** "Billion-Dollar Demo" — unrelated to the referenced title and to any well-known song title used here.

**Deliberate high-level influences (not imitation):** 1990s loud-quiet-loud grunge/alternative rock in
general — distorted power chords, half-whispered verses into a shouted chorus, and a half-time bridge.
These are genre conventions shared by many bands; no attempt was made to reproduce the sound, timbre,
melody or arrangement of any particular recording or band.

**Facts:** the song is satire. It does not assert verified facts about specific companies or markets;
claims about valuations, costs and automation are framed as satirical characterisation.

**How the audio was made:** everything is synthesized from the score in `gen_song.py` (numpy, no
samples, no paid APIs, no external services). `demo.mp3` is a full-band sung take (2:58) generated
from the exact lyric sheet in this folder; `demo-instrumental.mp3` / `demo.wav` is the 3:30 band
render that follows the 112-bar map in `chords.md` note-for-note, with the vocal melody carried by a
lead synth line.

---

## 2. Regression check

`verify.py` encodes the task's acceptance criteria as executable checks: section labels in the lyric
sheet, two verses + recurring chorus + bridge, a complete ending, AI-bubble themes present, no borrowed
lyrics, chord chart coverage for every section, MIDI parse + tempo + per-section note coverage +
lead-melody track, PDF lyric-sheet/ chord-chart coverage, and audio duration/audibility/pulse/ending for each demo file. It exits non-zero if
any check fails.

Run: `python3 verify.py`

```
==============================================================================
TSK-RB1R2Q5S — acceptance regression check
==============================================================================
PASS  lyric sheet labels every section                                  missing=[]
PASS  at least two verses                                               verses=2
PASS  recurring chorus (>=2 labelled chorus sections)                   chorus sections=3
PASS  bridge / contrasting middle section                               
PASS  complete ending in outro                                          
PASS  AI-bubble themes addressed concretely                             missing=[]
PASS  no borrowed lyrics from the referenced song                       hits=[]
PASS  lyric sheet has enough material for 2-4 min                       words=735
PASS  chord chart present                                               
PASS  chord chart covers [Intro]                                        
PASS  chord chart covers [Verse]                                        
PASS  chord chart covers [Pre-Chorus]                                   
PASS  chord chart covers [Chorus]                                       
PASS  chord chart covers [Bridge]                                       
PASS  chord chart covers [Outro]                                        
PASS  chord chart names chords                                          found=['A', 'Am', 'B', 'B7', 'C', 'C5', 'D', 'D5']
PASS  chord chart gives per-section bar counts                          
PASS  MIDI parses                                                       
PASS  MIDI has 4+ instrument tracks                                     tracks=['Billion-Dollar Demo', 'Lead Vocal Melody', 'Distortion Guitar', 'Bass', 'Drums']
PASS  MIDI tempo = 128 BPM                                              tempo=128.00
PASS  MIDI contains note data                                           notes=10092
PASS  every labelled section is played in the MIDI (>=2 tracks)         bad=[]
PASS  MIDI covers the full 112-bar form                                 last event bar=111.9
PASS  MIDI has a lead vocal melody track                                lead notes=672
PASS  PDF lyric sheet contains every section label                      missing=[]
PASS  PDF chord chart carries the form map and chord symbols            
PASS  demo file exists (demo.mp3)                                       
PASS  demo.mp3 duration is 2-4 minutes                                  178.1s = 2:58
PASS  demo file exists (demo-instrumental.mp3)                          
PASS  demo-instrumental.mp3 duration is 2-4 minutes                     210.9s = 3:30
PASS  demo file exists (demo.wav)                                       
PASS  demo.wav duration is 2-4 minutes                                  210.9s = 3:30
PASS  instrumental demo is audible (rms > 0.02)                         rms=0.165
PASS  instrumental demo has an identifiable pulse                       1411 onsets in 211s
PASS  sung demo is audible (rms > 0.05)                                 rms=0.186
PASS  sung demo reaches a complete (quiet) ending                       last3s_rms=0.0020
PASS  lyric sheet presents every section's opening line in song order   positions=[59, 130, 177, 246, 458, 610]
------------------------------------------------------------------------------
37/37 checks passed
```

Nothing in the checklist is left failing or unexplained.

---

## 3. Notes on the two demo files

| File | Length | What it is |
|---|---|---|
| `demo.mp3` | 2:58 | Full-band sung demo — sings the submitted lyrics in order, verse → pre-chorus → chorus → verse 2 → chorus → bridge → final chorus, ends on a decaying final hit |
| `demo-instrumental.mp3` / `demo.wav` | 3:30 | Band render synthesized from `song.mid`: exact bar map from `chords.md` (112 bars, 128 BPM), distorted power-chord guitar, bass, drums and a lead melody line standing in for the vocal |

The sung demo compresses the repeated chorus passes to fit 2:58; the 3:30 instrumental follows the
bar-by-bar map in `chords.md` exactly, so either can be used to check structure.
