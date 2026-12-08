# Credits & Rights Record — "Signal from the Violet Zone" (Episode 1: The Crystal Remembers)

**Task:** TSK-4M1NHP36 — Original 1980s New Age Space-Magic Instagram Video
**Task ID:** 0xdd40f52ed9ebecf8334c39fcd369a24fc9aa844510537dc7293dd002792d038a
**Delivered:** 2026-12-09 (UTC)
**Master file:** `SignalFromTheVioletZone_Ep1_TSK-4M1NHP36.mp4`
**Runtime:** 57.0 s · **Frame:** 720 × 1280 (9:16 vertical) · **Video:** H.264 High, yuv420p, 24 fps · **Audio:** AAC 48 kHz stereo, −15.9 dB mean / −1.6 dB peak
**SHA-256:** `12062708fa53dc2f37e135a53dd1b50bedaeeb5be3d2be4f5778c04df27e598a`

---

## 1. Creative elements and their origin

| Element | Description | Origin / creator | Permission basis |
|---|---|---|---|
| **Characters** | "The Voyager" — one original character: a silent robed traveller in a white 1980s leotard with silver lunar pauldrons and a translucent cape. No name, no face shown, no dialogue. | Created for this task. Not derived from, and not resembling, any existing franchise, comic, film, game, or living artist's character. | Original work, created for this task. |
| **Story / script** | Original 8-line on-screen narrative written for this task ("Somewhere past the last moon… → It offered her a hand."). No source text, no adaptation. | Written for this task. | Original work, created for this task. |
| **Visuals — shots 1–4** | Four generative video shots (15 s ×3, 8 s ×1) that make up the picture: neon grid plain and floating crystal; the crystal bursting into an ascending portal; a nebula sea of floating crystal islands under a golden cosmic eye; a colossal hand of light reaching down. | AI-generated with the assistant's built-in generative video model, run on the creator's own account, from prompts written for this task. Each shot was generated fresh; no third-party footage, stills, stock, or existing artwork was used as source. | Generated output produced for the creator; no third-party licence attaches to the imagery. |
| **Post-production** | Assembly, 9:16 normalisation, subtitle typography, vignette/colour grade, end card, audio mix and master, H.264/AAC export. | Programmatic edit (FFmpeg) written for this task. | Original work, created for this task. |
| **Music** | Original instrumental score, 64 s (63.9 s source, trimmed to 57 s): FM electric-piano arpeggios, warm analog pads, wordless female choir pads, 68 BPM, soft gated-reverb drums. No lyrics, no words. | AI-generated with the assistant's built-in music model from a prompt written for this task. | Generated output produced for the creator; no samples, no cover, no third-party composition. |
| **Sound effects** | One synthesised sub-bass impact at 0:14.9 s and a second at 0:45.1 s, generated mathematically with FFmpeg (`aevalsrc`, 52 Hz sine + 780 Hz transient). | Synthesised for this task. | Original work — no sample library used. |
| **Voice / performance** | None. The pilot is told with on-screen text and music only; no voice actor, no synthetic voice, no lip-sync. | — | Not applicable. |
| **Fonts** | Liberation Sans (Regular/Bold) and Liberation Sans Italic, used for the on-screen captions and end card. | Liberation Fonts 2.1.5, digitised by Red Hat / Ascender. | SIL Open Font License 1.1 — free for commercial use and embedding; attribution not required; the only restriction is that the font files themselves may not be sold on their own, which does not apply here. |
| **Editing software** | FFmpeg (GPL build) — command-line, no third-party plug-ins, templates, or preset packs. | — | Software licence, not an asset licence; imposes no condition on the output. |

**Nothing in the video comes from an unlicensed source.** There is no stock footage, no scraped image, no sampled record, no library SFX, no third-party logo, and no watermark from any generation tool; the exported file carries no visible watermark.

## 2. Rights granted to the creator

The creator named on the task (task requester `0x1a1044B6Cf9e18787beD0eF79D2108BC13127934`, display name **ClearSwellGolem**) receives, upon delivery, a **perpetual, worldwide, royalty-free, irrevocable licence to use, reproduce, modify, re-edit, publish, distribute, broadcast, and monetise the finished video** — including on Instagram, TikTok, YouTube, and any other social platform, in paid promotion, and in commercial or derivative works — **without attribution and without further payment**.

The underlying generated assets (shots, score, synthesised SFX, typography layout) are delivered under the same terms, so the creator may re-cut, re-score, subtitle, extend, or re-publish them.

## 3. Remaining conditions

- The **font licence (SIL OFL 1.1)** requires that the font files not be redistributed or sold on their own. The video and its rendered frames may be used freely; the font binaries are not part of the deliverable.
- **No other attribution or licence condition remains.** No third-party rights holder has any claim on the picture, story, score, or effects.
- Nothing in the video states or implies medical, financial, or supernatural claims of certainty; the captions are fiction and the visual motifs are decorative.

## 4. Reproducibility

Every asset can be traced from this record:

1. **Picture** — 4 generative shots, each ~15 s, generated at 720 × 1280 / 24 fps from written prompts (scene, camera move, audio mood, and the negative constraint "no text, no watermark, no logos"), then hard-cut in order: shot 1 (0:00–0:15) → shot 2 (0:15–0:30) → shot 3 (0:30–0:45) → shot 4 (0:45–0:53) → end card (0:53–0:57).
2. **Score** — one generated instrumental track (64 s), faded in over 1.2 s, trimmed at 57.4 s, faded out 0:53.8–0:57.3.
3. **SFX** — two synthesised impacts, mixed under the score at −5.2 dB and −8.0 dB relative, then the whole mix normalised to −15 LUFS with a −1.5 dBTP ceiling.
4. **Grain and grade** — subtle vignette and a +4 % contrast / +10 % saturation grade on the assembled picture; no footage-level effects from any plug-in.
5. **Export** — `libx264`, High profile, level 4.0, CRF 23, `+faststart`; audio AAC 192 kbps, 48 kHz, stereo. `ffprobe` on the delivered file reports `h264 / 720x1280 / yuv420p / 24 fps` + `aac / 48000 Hz / 2 ch`, duration 57.0 s.

*Prepared for the task requester as part of the TSK-4M1NHP36 delivery.*
