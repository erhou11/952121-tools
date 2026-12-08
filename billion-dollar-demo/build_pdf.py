#!/usr/bin/env python3
"""Typeset the lyric sheet and chord chart as PDFs (reportlab, built-in fonts only)."""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                PageBreak, KeepTogether)
from reportlab.lib.enums import TA_CENTER

HERE = os.path.dirname(os.path.abspath(__file__))
styles = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=26,
                    leading=30, spaceAfter=6, textColor=colors.HexColor("#111111"))
SUB = ParagraphStyle("SUB", parent=styles["Normal"], fontName="Helvetica", fontSize=10.5,
                     leading=15, alignment=TA_CENTER, textColor=colors.HexColor("#444444"))
SEC = ParagraphStyle("SEC", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=11.5,
                     leading=15, spaceBefore=10, spaceAfter=3, textColor=colors.HexColor("#7a1f1f"))
BODY = ParagraphStyle("BODY", parent=styles["Normal"], fontName="Helvetica", fontSize=10.8,
                      leading=15.5)
SMALL = ParagraphStyle("SMALL", parent=styles["Normal"], fontName="Helvetica", fontSize=9,
                       leading=12.5, textColor=colors.HexColor("#555555"))

LYRICS = [
    ("INTRO", "4 bars · instrumental", ["(feedback swell, then the main riff — no vocals)"]),
    ("VERSE 1", "16 bars", [
        "Saw the keynote — forty slides of glow,",
        "A robot waved and the stock began to grow.",
        "\u201cTen-X the output, half the headcount by spring,\u201d",
        "The boardroom clapped like angels learned to sing.",
        "They say the moat\u2019s the model, the model\u2019s the moat.",
        "Nobody asks what the invoice wrote.",
        "Sneakers and hoodies and a seed-round dream —",
        "Nine months later, still \u201ccoming to a team.\u201d"]),
    ("PRE-CHORUS", "8 bars", [
        "And the demos always work when the room is dark,",
        "Cherry-picked the happy path and left the rest to the sharks.",
        "Every benchmark\u2019s green when you picked the test —",
        "We\u2019re one more press release from being the best."]),
    ("CHORUS", "16 bars · words repeat twice", [
        "Billion-dollar demo, and the demo is fine —",
        "A puppet in the spotlight drawing straight-looking lines.",
        "Valuation\u2019s a feeling, and the feeling is high:",
        "Sell the revolution, invoice the sky."]),
    ("VERSE 2", "16 bars", [
        "Pivot to the model, wrap it in a chat,",
        "A logo and a landing page — and that\u2019s the whole app.",
        "They swear the agents are coming for the desks and the keys,",
        "While the meter keeps spinning and the GPU\u2019s on its knees.",
        "Rent the warehouse of silicon, drink the river dry,",
        "Burn the grid for a paragraph nobody will buy.",
        "\u201cJust one more round and we\u2019ll reach the general thing\u201d —",
        "The roadmap\u2019s a horizon that keeps on vanishing."]),
    ("PRE-CHORUS 2", "4 bars", ["(same words as Pre-Chorus — half-length to push into Chorus 2)"]),
    ("CHORUS 2", "16 bars · words repeat twice", ["(same words as Chorus)"]),
    ("BRIDGE", "8 bars · half-time, quiet, then build", [
        "Maybe it\u2019s a mirror, maybe it\u2019s a maze —",
        "Everybody\u2019s certain in a hundred different ways.",
        "Count the empty chairs, count the chips in the hall,",
        "Nothing left to show but the slides and the sprawl.",
        "(build — full band)",
        "So turn it up, turn it up, let the cooling fans scream:",
        "We\u2019re not selling software — we\u2019re selling the dream!"]),
    ("CHORUS 3", "16 bars · words repeat twice, full energy", ["(same words as Chorus)"]),
    ("OUTRO", "8 bars · complete ending", [
        "Billion-dollar demo…",
        "(band drops out — one guitar rings)",
        "Pull the plug — the demo\u2019s fine.",
        "Lights down on the showroom…",
        "(final full-band hit on Em, let it ring out)",
        "…yeah, the demo was fine."]),
]

FORM = [
    ["#", "Section", "Bars", "Time", "Harmony (one chord per bar)"],
    ["1", "Intro", "4", "0:00–0:07", "Em5 | C5 | D5 | Bm5"],
    ["2", "Verse 1", "16", "0:07–0:37", "Em5 | Am5 | C5 | B7  (\u00d74)"],
    ["3", "Pre-Chorus", "8", "0:37–0:52", "C5 | D5 | Bm5 | Em5  (\u00d72)"],
    ["4", "Chorus", "16", "0:52–1:22", "C5 | G5 | D5 | Em5  (\u00d74)"],
    ["5", "Verse 2", "16", "1:22–1:52", "Em5 | Am5 | C5 | B7  (\u00d74)"],
    ["6", "Pre-Chorus 2", "4", "1:52–2:00", "C5 | D5 | Bm5 | Em5"],
    ["7", "Chorus 2", "16", "2:00–2:30", "C5 | G5 | D5 | Em5  (\u00d74)"],
    ["8", "Bridge", "8", "2:30–2:45", "Am | Am | C | D | Am | Am | C | B7"],
    ["9", "Chorus 3", "16", "2:45–3:15", "C5 | G5 | D5 | Em5  (\u00d74)"],
    ["10", "Outro", "8", "3:15–3:30", "Em5 | C5 | G5 | D5 | Em5 | C5 | Em5 | Em5"],
]

def footer(canv, doc):
    canv.setFont("Helvetica", 8)
    canv.setFillColor(colors.HexColor("#888888"))
    canv.drawString(20 * mm, 12 * mm, "Billion-Dollar Demo — original satirical song about the AI bubble")
    canv.drawRightString(A4[0] - 20 * mm, 12 * mm, "page %d" % doc.page)

def build_lyrics(path):
    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=22 * mm, rightMargin=22 * mm,
                            topMargin=20 * mm, bottomMargin=20 * mm,
                            title="Billion-Dollar Demo — lyric sheet", author="erhou11")
    flow = [Paragraph("Billion-Dollar Demo", H1),
            Paragraph("an original satirical song about the current AI bubble", SUB),
            Paragraph("Key: E minor &nbsp;·&nbsp; Tempo: 128 BPM &nbsp;·&nbsp; 4/4 &nbsp;·&nbsp; "
                      "3:30 &nbsp;·&nbsp; 112 bars &nbsp;·&nbsp; grunge / alternative rock", SUB),
            Spacer(1, 8 * mm)]
    for title, meta, lines in LYRICS:
        block = [Paragraph("%s <font size=8.5 color='#777777'>%s</font>" % (title, meta), SEC)]
        for ln in lines:
            st = SMALL if ln.startswith("(") else BODY
            block.append(Paragraph(ln, st))
        flow.append(KeepTogether(block))
    flow.append(Spacer(1, 6 * mm))
    flow.append(Paragraph("Words and music written for TSK-RB1R2Q5S. Original composition — no copied lyrics, "
                          "melody or hook from the referenced song. See the originality note in the "
                          "project folder.", SMALL))
    doc.build(flow, onFirstPage=footer, onLaterPages=footer)

def build_chords(path):
    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=20 * mm, bottomMargin=20 * mm,
                            title="Billion-Dollar Demo — chord chart", author="erhou11")
    flow = [Paragraph("Billion-Dollar Demo", H1),
            Paragraph("chord chart / lead sheet", SUB),
            Paragraph("E minor &nbsp;·&nbsp; 128 BPM &nbsp;·&nbsp; 4/4 &nbsp;·&nbsp; 112 bars "
                      "&nbsp;·&nbsp; bar = 1.875 s &nbsp;·&nbsp; power chords (5) unless noted", SUB),
            Spacer(1, 6 * mm)]

    t = Table(FORM, colWidths=[10 * mm, 28 * mm, 14 * mm, 26 * mm, 90 * mm], repeatRows=1)
    t.setStyle(TableStyle([
        ("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 9),
        ("FONT", (0, 1), (-1, -1), "Helvetica", 9),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eeeeee")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#bbbbbb")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    flow += [Paragraph("Form map", SEC), t, Spacer(1, 5 * mm)]

    sections = [
        ("Intro (4 bars)", "bars 1–2 sustained Em5 feedback; bars 3–4 eighth-note riff, drums enter bar 3."),
        ("Verse (16 bars)", "Em5 | Am5 | C5 | B7, four times. Palm-muted eighths; bass roots E1 A1 C2 B1."),
        ("Pre-Chorus (8 bars)", "C5 | D5 | Bm5 | Em5, twice. Open eighths; 16th-note snare build in the last bar."),
        ("Chorus (16 bars)", "C5 | G5 | D5 | Em5, four times. Full power chords, crash on each phrase start."),
        ("Pre-Chorus 2 (4 bars)", "One pass only: C5 | D5 | Bm5 | Em5."),
        ("Bridge (8 bars)", "Am | Am | C | D | Am | Am | C | B7. Half-time: bars 1–2 clean single notes, "
                            "bars 3–4 sustained chords, bars 5–8 full-band build; B7 resolves to C."),
        ("Outro (8 bars)", "Em5 | C5 | G5 | D5 | Em5 | C5 | Em5 | Em5. Band stops on bar 7 beat 1; "
                           "bar 8 is the final Em hit — everything stops on beat 1, guitar rings out."),
    ]
    flow.append(Paragraph("Section notes", SEC))
    for name, text in sections:
        flow.append(Paragraph("<b>%s</b> — %s" % (name, text), BODY))

    flow.append(Paragraph("Vocal melody (concert pitch, B3–D5)", SEC))
    mel = [["Section", "Melodic guide (scale degrees, E minor)"],
           ["Verse", "5 5 \u266d7 8 / \u266d7 5 4 5 — narrow, repeated, spoken-feel on beat 1"],
           ["Pre-Chorus", "8 8 \u266d3 8 / \u266f6 \u266f6 9 9 / \u266f6 8 \u266d7 \u266d7 / 5 \u266d7 8 8 — climbs"],
           ["Chorus", "3 3 4 3 / 8 7 8 7 / 7 8 3 4 / 3 8 7 8 over C–G–D–Em — the hook, 4\u00d7"],
           ["Bridge", "4 3 / 8 7 quiet … then 4 4 \u266f5 5 building"],
           ["Outro", "5 8 / 3 8 / 7 5 / (rest) / 8 3 / 8 held"]]
    t2 = Table(mel, colWidths=[26 * mm, 142 * mm])
    t2.setStyle(TableStyle([
        ("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 9),
        ("FONT", (0, 1), (-1, -1), "Helvetica", 9),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eeeeee")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#bbbbbb")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    flow += [t2, Spacer(1, 5 * mm),
             Paragraph("The same map is in <b>song.mid</b> (5 tracks: tempo map, lead vocal melody, "
                       "distortion guitar, bass, drums; 128.000 BPM; 112 bars), so another musician can "
                       "reproduce the structure and harmony exactly.", SMALL)]
    doc.build(flow, onFirstPage=footer, onLaterPages=footer)

if __name__ == "__main__":
    build_lyrics(os.path.join(HERE, "lyrics.pdf"))
    build_chords(os.path.join(HERE, "chords.pdf"))
    print("wrote lyrics.pdf, chords.pdf")
