# Billion-Dollar Demo

An original satirical grunge / alternative-rock song about the current AI bubble, written for
Taskmarket bounty **TSK-RB1R2Q5S** (Base, 1 USDC).

**Runtime:** 3:30 · **Key:** E minor · **Tempo:** 128 BPM · **Meter:** 4/4 · **112 bars**

## Files

| File | What it is |
|---|---|
| [`lyrics.md`](lyrics.md) | Final lyric sheet — every section labelled (Intro, Verse 1, Pre-Chorus, Chorus, Verse 2, Pre-Chorus 2, Chorus 2, Bridge, Chorus 3, Outro), complete ending |
| [`lyrics.txt`](lyrics.txt) | Plain-text version of the same lyric sheet |
| [`lyrics.pdf`](lyrics.pdf) | Typeset PDF lyric sheet |
| [`chords.md`](chords.md) | Chord chart / lead sheet — form map with bar ranges and times, chords per bar for every section, vocal melody guide, arrangement notes |
| [`chords.pdf`](chords.pdf) | Typeset PDF chord chart / form map |
| [`song.mid`](song.mid) | MIDI: 5 tracks (tempo map, Lead Vocal Melody, Distortion Guitar, Bass, Drums), 10,092 note events, 112 bars at 128 BPM |
| [`demo.mp3`](demo.mp3) | Rendered demo (MP3 192 kbps, 3:30) |
| [`demo.wav`](demo.wav) | Same demo, uncompressed WAV 44.1 kHz/16-bit |
| [`originality-and-checks.md`](originality-and-checks.md) | Originality note + the full regression-check report |
| [`gen_song.py`](gen_song.py) | The score / MIDI writer / synthesizer that produced `song.mid` and `demo.wav` |
| [`verify.py`](verify.py) | Acceptance regression check (37 checks) — rerun with `python3 verify.py` |

## Quick listen
`demo.mp3` — synthesized band (distorted power-chord guitar, bass, drums) carrying the vocal melody
line note-for-note from the first bar of the intro through the final Em ring-out. No samples, no
copyrighted material, no external APIs: everything is synthesized from the score in `gen_song.py`.

## Structure
```
Intro 4 | Verse 1 16 | Pre-Chorus 8 | Chorus 16 | Verse 2 16 | Pre-Chorus 2 4 |
Chorus 2 16 | Bridge 8 | Chorus 3 16 | Outro 8   (112 bars)
```

## Rebuild
```
python3 gen_song.py     # writes song.mid and demo.wav
python3 verify.py       # 37/37 acceptance checks
ffmpeg -i demo.wav -codec:a libmp3lame -b:a 192k demo.mp3
```

*Billion-Dollar Demo* is an independent composition: original lyrics, melody, harmony and
arrangement. Genre-level influences only — see `originality-and-checks.md`.
