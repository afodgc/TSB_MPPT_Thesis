# -*- coding: utf-8 -*-
"""20-minute MSc defense deck for the TSB fast-response MPPT charger."""

from pptx import Presentation
from pptx.util import Inches, Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from lxml import etree
import os

# --- palette ---
NAVY = RGBColor(0x0B, 0x2A, 0x4A)
NAVY_DEEP = RGBColor(0x07, 0x1C, 0x33)
CYAN = RGBColor(0x0B, 0x7E, 0xB5)
TEAL = RGBColor(0x0E, 0x7C, 0x66)
AMBER = RGBColor(0xC4, 0x7D, 0x12)
INK = RGBColor(0x1A, 0x28, 0x36)
MUTED = RGBColor(0x5C, 0x6B, 0x7A)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
OFF = RGBColor(0xF4, 0xF7, 0xFB)
CARD = RGBColor(0xFF, 0xFF, 0xFF)
LINE = RGBColor(0xD5, 0xE0, 0xEA)
GREEN = RGBColor(0x1B, 0x7A, 0x4A)
GREEN_BG = RGBColor(0xE7, 0xF5, 0xEE)
AMBER_BG = RGBColor(0xFB, 0xF3, 0xE4)
CYAN_BG = RGBColor(0xE6, 0xF3, 0xFA)
RED_SOFT = RGBColor(0x8C, 0x3A, 0x3A)

W = 13.333
H = 7.5
ML = 0.48
CONTENT_W = W - 2 * ML

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
prs.core_properties.title = "Fast response MPPT charger for the Técnico Solar Boat"
prs.core_properties.author = "Afonso Daniel Guerreiro Coelho"
prs.core_properties.subject = "MSc thesis defense, Electrical and Computer Engineering, IST, November 2026"
prs.core_properties.category = "Thesis defense"
BLANK = prs.slide_layouts[6]


def rgb_hex(c):
    return f"{c[0]:02X}{c[1]:02X}{c[2]:02X}"


def set_run(run, size, bold, color, italic=False, font="Calibri"):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    run.font.name = font
    rPr = run._r.get_or_add_rPr()
    for tag in ("latin", "ea", "cs"):
        el = rPr.find(qn(f"a:{tag}"))
        if el is None:
            el = etree.SubElement(rPr, qn(f"a:{tag}"))
        el.set("typeface", font)


def _anchor(tf, anchor):
    tf.word_wrap = True
    tf.auto_size = None
    bodyPr = tf._txBody.bodyPr
    bodyPr.set("anchor", {"top": "t", "middle": "ctr", "bottom": "b"}[anchor])


def add_shape(slide, kind, l, t, w, h, fill, line=None, line_w_pt=1.0):
    sh = slide.shapes.add_shape(kind, Inches(l), Inches(t), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(line_w_pt)
    # no shadow
    spPr = sh._element.spPr
    effect = spPr.find(qn("a:effectLst"))
    if effect is not None:
        spPr.remove(effect)
    return sh


def rect(slide, l, t, w, h, fill, line=None, line_w_pt=1.0):
    return add_shape(slide, MSO_SHAPE.RECTANGLE, l, t, w, h, fill, line, line_w_pt)


def rrect(slide, l, t, w, h, fill, line=None, line_w_pt=1.0):
    sh = add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, l, t, w, h, fill, line, line_w_pt)
    try:
        sh.adjustments[0] = 0.08
    except Exception:
        pass
    return sh


def textbox(slide, l, t, w, h, lines, anchor="top"):
    """lines: str or (text, size, bold, color) or list of those runs.
    Optional 5th element is space_after in pt. A dict may set align/before/italic.
    """
    box = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = box.text_frame
    tf.margin_left = Emu(0)
    tf.margin_right = Emu(0)
    tf.margin_top = Emu(0)
    tf.margin_bottom = Emu(0)
    _anchor(tf, anchor)
    if isinstance(lines, str):
        lines = [(lines, 16, False, INK)]
    for i, item in enumerate(lines):
        align = "left"
        before = 0
        after = 2
        italic = False
        if isinstance(item, dict):
            runs = item["runs"]
            align = item.get("align", "left")
            before = item.get("before", 0)
            after = item.get("after", 2)
            italic = item.get("italic", False)
        elif isinstance(item, list):
            runs = item
        else:
            runs = [item]
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}[align]
        p.space_before = Pt(before)
        p.space_after = Pt(after)
        p.clear()
        for run_spec in runs:
            if isinstance(run_spec, str):
                run_spec = (run_spec, 16, False, INK)
            txt, size, bold, color = run_spec[:4]
            it = run_spec[4] if len(run_spec) > 4 and isinstance(run_spec[4], bool) else italic
            if len(run_spec) == 5 and not isinstance(run_spec[4], bool):
                after = run_spec[4]
                p.space_after = Pt(after)
            run = p.add_run()
            run.text = txt
            set_run(run, size, bold, color, italic=it)
    return box


def notes(slide, script):
    ns = slide.notes_slide
    tf = ns.notes_text_frame
    tf.text = script.strip()
    for p in tf.paragraphs:
        for r in p.runs:
            r.font.size = Pt(14)
            r.font.name = "Calibri"


def bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def footer(slide, n, total, dark=False):
    col = RGBColor(0x9B, 0xB0, 0xC4) if dark else MUTED
    line_col = RGBColor(0x1E, 0x45, 0x6E) if dark else LINE
    rect(slide, ML, 7.08, CONTENT_W, 0.01, line_col)
    textbox(
        slide, ML, 7.14, 8.2, 0.28,
        [("Afonso Coelho  ·  MSc Electrical and Computer Engineering  ·  IST", 11, False, col)],
        anchor="middle",
    )
    textbox(
        slide, W - ML - 1.6, 7.14, 1.6, 0.28,
        [(f"{n}  /  {total}", 11, False, col)],
        anchor="middle",
    )
    # right-align the page number by rewriting alignment
    # (textbox helper defaults left; fix the paragraph)
    shape = slide.shapes[-1]
    shape.text_frame.paragraphs[0].alignment = PP_ALIGN.RIGHT


def kicker_title(slide, kicker, title):
    textbox(slide, ML, 0.16, CONTENT_W, 0.28, [(kicker.upper(), 12, True, CYAN)])
    textbox(slide, ML, 0.40, CONTENT_W, 0.52, [(title, 28, True, NAVY)])
    rect(slide, ML, 1.02, 1.15, 0.045, CYAN)


def new(dark=False):
    s = prs.slides.add_slide(BLANK)
    bg(s, NAVY_DEEP if dark else OFF)
    return s


TOTAL = 19


# =============================================================================
# 1 Title
# =============================================================================
s = new(dark=True)
rect(s, 0, 0, 0.18, H, CYAN)
rect(s, 0, 6.85, W, 0.65, NAVY)
textbox(s, 0.7, 0.85, 11.5, 0.32, [("INSTITUTO SUPERIOR TÉCNICO", 14, True, CYAN)])
textbox(s, 0.7, 1.35, 11.8, 1.7, [
    ("Fast response MPPT charger", 40, True, WHITE, 0),
    ("for the Técnico Solar Boat", 40, True, WHITE, 6),
])
rect(s, 0.7, 3.25, 2.1, 0.045, CYAN)
textbox(s, 0.7, 3.5, 11, 0.4, [("Afonso Daniel Guerreiro Coelho", 22, False, WHITE)])
textbox(s, 0.7, 4.05, 11, 1.15, [
    ("MSc in Electrical and Computer Engineering", 16, False, RGBColor(0xC5, 0xD4, 0xE2), 4),
    ("Supervisors: Pedro Rafael Bonifacio Vitor and Gonçalo Nuno Gomes Tavares", 16, False, RGBColor(0xC5, 0xD4, 0xE2), 4),
    ("November 2026", 16, False, RGBColor(0xC5, 0xD4, 0xE2), 0),
])
textbox(s, 0.7, 6.98, 10, 0.32, [("Thesis defense  ·  about 20 minutes", 13, False, RGBColor(0x9B, 0xB0, 0xC4))])

notes(s, """
[0:00–0:30]

Good morning. My name is Afonso Coelho, and this thesis is a fast-response MPPT charger for Técnico Solar Boat.

I will use about twenty minutes. The thread is simple: the boat needs a charger that follows the maximum power point while the vessel moves, that talks to the rest of the electrical system, and that the team can actually build and configure. I designed that charger, built three versions of the board, and tested it in the laboratory, on shore, and on the water.

I will start from the boat, then the design choices, then the measurements.
""")

# =============================================================================
# 2 Roadmap
# =============================================================================
s = new()
kicker_title(s, "Roadmap", "Four parts, twenty minutes")
footer(s, 2, TOTAL)

parts = [
    ("01", "Context", "4 min", "Why the boat needs its own charger, and what “fast” means at sea."),
    ("02", "Design", "6 min", "Perturb and observe, a synchronous boost, and the firmware around it."),
    ("03", "Evidence", "7 min", "Noise, efficiency, tracking, and charging from the bench to the water."),
    ("04", "Close", "2 min", "What was met, what is still open, and where the board goes next."),
]
for i, (num, title, mins, body) in enumerate(parts):
    x = ML + i * (CONTENT_W / 4 + 0.0)
    # equal cards with gaps
gap = 0.16
cw = (CONTENT_W - 3 * gap) / 4
for i, (num, title, mins, body) in enumerate(parts):
    x = ML + i * (cw + gap)
    rrect(s, x, 1.45, cw, 4.85, WHITE, LINE, 1.0)
    rect(s, x, 1.45, cw, 0.08, CYAN)
    textbox(s, x + 0.18, 1.7, cw - 0.36, 0.4, [(num, 20, True, CYAN)])
    textbox(s, x + 0.18, 2.2, cw - 0.36, 0.7, [(title, 22, True, NAVY)])
    textbox(s, x + 0.18, 3.0, cw - 0.36, 0.4, [(mins, 14, True, TEAL)])
    textbox(s, x + 0.18, 3.55, cw - 0.36, 2.2, [(body, 14, False, INK)])

notes(s, """
[0:30–1:10]

This is the map, so you know where we are.

First, the context: São Gabriel 01, the low-voltage battery, and why the tracker has to settle in under a second. That is about four minutes.

Then the design: why perturb and observe, why a synchronous boost, and how the microcontroller, the sensors, and the state machine fit together. About six minutes.

Then the evidence. This is the longest part. I will show the noise problem and the fix, the efficiency and the temperature, the tracking time, and the three charging tests. About seven minutes.

I close with the scorecard and what is still open. Please hold questions until the end; I have left a little time there.
""")

# =============================================================================
# 3 Motivation
# =============================================================================
s = new()
kicker_title(s, "Context", "Why the team builds this charger itself")
footer(s, 3, TOTAL)

cards = [
    (CYAN, "The boat", "São Gabriel 01 uses hydrogen, still to be fitted, for a 130 kW motor. Solar power feeds the low-voltage auxiliaries: dashboard, telemetry, flight control, throttle. Those loads are taken as about 1 kW."),
    (TEAL, "The gap", "A 2020 in-house MPPT worked on the bench and was never put on a boat. Parts kept failing, and the firmware cannot be configured. The charger now on the boat is a Genasun unit at about 240 €, with no CAN and a fixed battery voltage."),
    (AMBER, "The requirement", "Another solar team lost its MPPTs in competition. For Técnico Solar Boat the first requirement is a charger that survives, reports what it is doing, and can be retuned when the panel string or the battery changes."),
]
gap = 0.18
cw = (CONTENT_W - 2 * gap) / 3
for i, (accent, title, body) in enumerate(cards):
    x = ML + i * (cw + gap)
    rrect(s, x, 1.4, cw, 4.35, WHITE, LINE, 1)
    rect(s, x, 1.4, 0.08, 4.35, accent)
    textbox(s, x + 0.28, 1.6, cw - 0.46, 0.5, [(title, 20, True, NAVY)])
    textbox(s, x + 0.28, 2.25, cw - 0.46, 3.2, [(body, 15, False, INK)])

textbox(s, ML, 5.95, CONTENT_W, 0.9, [
    ("In 2023/24, solar energy cut São Rafael 03 consumption from 1.5 kW to about 300 W. On São Gabriel 01 the motor is far larger, so solar energy is the supply that keeps the auxiliaries alive.", 14, False, MUTED),
])

notes(s, """
[1:10–2:40]

Técnico Solar Boat designs and races solar boats. São Gabriel 01 is the latest boat. The propulsion path is a high-voltage system, 300 to 600 volts, with a 130 kilowatt motor, intended to run on hydrogen. That hydrogen system is not installed yet. What is installed, and what has to stay on, is the low-voltage system, 30 to 50 volts. It feeds the dashboard, the telemetry, the flight control and the throttle. If the throttle dies, the boat does not move under electrical power. I take the auxiliary load as about one kilowatt. That number moves with the driving mode, and it is the figure used for the autonomy estimate.

The team already tried to build an MPPT in 2020. It worked, and it never went on a boat, because components kept burning. The firmware is also outdated and cannot be reconfigured. The charger in use today is a commercial Genasun, about 240 euros. It is fast and efficient, and it has no communication and a fixed output voltage.

There is a second reason this thesis exists. Another student team, Sunflare, burned every MPPT during a competition. So the point of an in-house design is not only efficiency. It is a charger the team understands, can configure, and can trust, with CAN data the rest of the boat can use.
""")

# =============================================================================
# 4 Targets
# =============================================================================
s = new()
kicker_title(s, "Context", "What the charger had to do")
footer(s, 4, TOTAL)

targets = [
    ("150 W", "Continuous power"),
    ("> 90%", "Efficiency"),
    ("< 0.5 s", "Typical tracking"),
    ("< 1 s", "Worst-case tracking"),
    ("> 95%", "Tracking accuracy"),
    ("< 240 €", "Built cost"),
]
gap = 0.14
cw = (CONTENT_W - 2 * gap) / 3
ch = 1.55
for i, (num, label) in enumerate(targets):
    r, c = divmod(i, 3)
    x = ML + c * (cw + gap)
    y = 1.35 + r * (ch + gap)
    rrect(s, x, y, cw, ch, WHITE, LINE, 1)
    textbox(s, x + 0.22, y + 0.22, cw - 0.4, 0.7, [(num, 28, True, NAVY)])
    textbox(s, x + 0.22, y + 0.95, cw - 0.4, 0.4, [(label, 14, False, MUTED)])

textbox(s, ML, 4.75, CONTENT_W, 2.0, [
    ("Also required", 14, True, NAVY, 4),
    ("Battery 30–50.4 V, nominal 43.2 V. Panel string of 20 to 40 cells, input about 12 to 29 V and up to 6.4 A. Output ripple 0.1 V, input ripple 0.5 V.", 15, False, INK, 4),
    ("CAN telemetry of panel and charger, and a computer application to change limits, MPPT parameters and the charge profile.", 15, False, INK, 0),
])

notes(s, """
[2:40–3:50]

These are the numbers I designed against, and I will come back to every one of them with a measurement.

One hundred and fifty watts continuous. Efficiency above ninety percent. Tracking under half a second in a normal change, and under one second in the worst change. Tracking accuracy above ninety-five percent. Cost under the two hundred and forty euros of the charger the team buys today.

The electrical window is the low-voltage battery: thirty to fifty point four volts, forty-three point two nominal. The panel string is twenty to forty cells in series. That is about twelve to twenty-nine volts at the input, and a maximum current of about six point four amps. Ripple is tight on purpose: a tenth of a volt at the battery, half a volt at the panel, so the measurement and the cells stay well behaved.

Two functions sit next to the power stage. The board has to publish panel and charger data on the boat CAN bus, and there has to be an application to change current limits, voltage limits, the MPPT step and the constant-current constant-voltage setpoints without rebuilding the firmware.
""")

# =============================================================================
# 5 System
# =============================================================================
s = new()
kicker_title(s, "Context", "Where the charger sits on São Gabriel 01")
footer(s, 5, TOTAL)

left_w = 7.35
rrect(s, ML, 1.32, left_w, 5.5, WHITE, LINE, 1)
textbox(s, ML + 0.28, 1.48, left_w - 0.5, 0.4, [("Photovoltaic system", 18, True, NAVY)])
rows = [
    ("Cells", "140 Maxeon Gen 3, ten panels built in house"),
    ("Arrangement", "Four independent MPPTs, split to limit shading"),
    ("Area and power", "2.17 m², about 526 W at standard test conditions"),
    ("Headroom", "Unused deck could raise that to about 977 W"),
    ("This thesis", "One charger, sized so the same board can be repeated"),
]
y = 2.05
for k, v in rows:
    textbox(s, ML + 0.28, y, 1.7, 0.7, [(k, 13, True, CYAN)])
    textbox(s, ML + 2.05, y, left_w - 2.4, 0.7, [(v, 15, False, INK)])
    y += 0.85

rx = ML + left_w + 0.18
rw = CONTENT_W - left_w - 0.18
rrect(s, rx, 1.32, rw, 2.55, WHITE, LINE, 1)
rect(s, rx, 1.32, rw, 0.08, CYAN)
textbox(s, rx + 0.22, 1.52, rw - 0.4, 0.35, [("Low-voltage battery", 16, True, NAVY)])
textbox(s, rx + 0.22, 2.0, rw - 0.4, 1.6, [
    ("12s lithium-ion", 18, True, INK, 4),
    ("43.2 V nominal", 15, False, MUTED, 2),
    ("30 to 50.4 V", 15, False, MUTED, 2),
    ("The boat pack is oversized. The smaller SR03 pack is the realistic case.", 13, False, INK, 0),
])
rrect(s, rx, 4.05, rw, 2.77, NAVY)
textbox(s, rx + 0.22, 4.22, rw - 0.4, 0.35, [("Autonomy, SR03 pack", 14, True, RGBColor(0x8E, 0xC8, 0xE8))])
textbox(s, rx + 0.22, 4.65, rw - 0.4, 1.9, [
    ("1 h 30 min", 22, True, WHITE, 0),
    ("to discharge at 1 kW, no sun", 12, False, RGBColor(0xC5, 0xD4, 0xE2), 8),
    ("3 h 12 min", 22, True, WHITE, 0),
    ("with the present array at STC", 12, False, RGBColor(0xC5, 0xD4, 0xE2), 0),
])

notes(s, """
[3:50–5:10]

The solar installation is one hundred and forty Maxeon Gen 3 cells, in ten panels the team laminates itself. They are grouped into four MPPTs, so a shaded region does not drag the whole array off its maximum power point. The active area is about two point two square metres, and at standard test conditions that is about five hundred and twenty-six watts. There is still free deck. A first estimate says the array could grow to about nine hundred and eighty watts.

Each cell is only a few watts, so the string voltage stays below the battery. That fact decides the converter later.

The low-voltage battery is twelve cells in series: forty-three point two volts nominal, thirty to fifty point four. The pack currently on São Gabriel is a twelve-s twenty-eight-p, almost six kilowatt-hours. It was built for another boat and it is too heavy. For a realistic autonomy number I use the São Rafael 03 pack, twelve-s seven-p, about one and a half kilowatt-hours.

At one kilowatt of auxiliaries, that smaller pack lasts one hour and thirty minutes with no sun, and three hours and twelve minutes if the present array sits at full standard-test power. Sun will not do that all day. The point of the number is the size of the effect: solar energy can about double the time on the water, and a larger array changes the problem again. This thesis delivers one charger. The boat needs four, and the same design is meant to be copied.
""")

# =============================================================================
# 6 Fast
# =============================================================================
s = new()
kicker_title(s, "Context", "What “fast” means on this boat")
footer(s, 6, TOTAL)

# three metric cards
metrics = [
    ("0.87 s", "Pitch natural period", "About 1.15 Hz, from hydrostatics and an ITTC radius of gyration."),
    ("1.29 s", "Roll natural period", "About 0.78 Hz. Roll is the slower of the two modes."),
    ("0.5 Hz", "Measured at sea", "Spectrum of São Gabriel adrift also shows energy near 0.05 Hz."),
]
gap = 0.16
cw = (CONTENT_W - 2 * gap) / 3
for i, (num, title, body) in enumerate(metrics):
    x = ML + i * (cw + gap)
    rrect(s, x, 1.35, cw, 2.85, WHITE, LINE, 1)
    textbox(s, x + 0.22, 1.5, cw - 0.4, 0.65, [(num, 32, True, NAVY)])
    textbox(s, x + 0.22, 2.2, cw - 0.4, 0.4, [(title, 15, True, CYAN)])
    textbox(s, x + 0.22, 2.7, cw - 0.4, 1.25, [(body, 13, False, INK)])

rrect(s, ML, 4.4, CONTENT_W, 2.4, NAVY)
textbox(s, ML + 0.35, 4.58, CONTENT_W - 0.7, 0.35, [("Tracking target taken from that motion", 14, True, RGBColor(0x8E, 0xC8, 0xE8))])
textbox(s, ML + 0.35, 5.05, 5.6, 1.4, [
    ("Under 0.5 s", 26, True, WHITE, 0),
    ("typical irradiance or temperature step", 14, False, RGBColor(0xC5, 0xD4, 0xE2), 0),
])
textbox(s, ML + 6.4, 5.05, 5.4, 1.4, [
    ("Under 1 s", 26, True, WHITE, 0),
    ("worst case, so the tracker keeps up with motion near 1 Hz", 14, False, RGBColor(0xC5, 0xD4, 0xE2), 0),
])

notes(s, """
[5:10–6:30]

The title says fast. On a boat that word needs a clock.

Temperature of the panels moves slowly. Irradiance moves when the boat rolls and pitches and the sun angle changes. I estimated the natural periods from the hydrostatic data the team already had. Pitch comes out at about zero point eight seven seconds, roll at about one point three seconds. That is roughly one hertz and zero point eight hertz.

I also looked at ten records taken while São Gabriel was adrift. The spectrum has energy near five hundredths of a hertz, consistent with the local wave period, and near half a hertz, close to the hull. I did not try to separate those causes. Both the estimate and the measurement stay at or below about one hertz.

So the tracker should reach the maximum power point in under one second in the worst case, and in under half a second for a normal step. Those two numbers set the sample rate and the perturb-and-observe step. Temperature can move the duty cycle by more than irradiance does, but a fast irradiance change is the usual event at sea. A sudden splash of water on the panels is treated as unusual, not as the design case.
""")

# =============================================================================
# 7 Decisions
# =============================================================================
s = new()
kicker_title(s, "Design", "Three decisions, each with a reason")
footer(s, 7, TOTAL)

dec = [
    ("Algorithm", "Perturb and observe", "Constant voltage misses the true point. A look-up table is instant and goes stale when the string or the panel changes. Incremental conductance is the stronger tracker and harder to tune on the first firmware. Perturb and observe is the compromise: one step size, no table to maintain."),
    ("Converter", "Synchronous boost", "String voltage is always below the battery, so a buck is the wrong way. Isolation is not required on this low-voltage bus. A diode boost wastes the diode drop; the synchronous switch replaces it. Zeta would be the step-up/down choice if the string voltage later crosses the battery."),
    ("Charging", "Constant current, constant voltage", "The panel current is under half the battery charge limit, and the pack sees fewer than twenty cycles a year. The MPPT, or a current limit, runs the constant-current phase. At the voltage limit a proportional controller holds the battery and backs the panel off."),
]
gap = 0.16
cw = (CONTENT_W - 2 * gap) / 3
for i, (k, title, body) in enumerate(dec):
    x = ML + i * (cw + gap)
    rrect(s, x, 1.32, cw, 5.5, WHITE, LINE, 1)
    rect(s, x, 1.32, cw, 0.08, CYAN if i != 2 else TEAL)
    textbox(s, x + 0.2, 1.52, cw - 0.4, 0.3, [(k.upper(), 12, True, CYAN if i != 2 else TEAL)])
    textbox(s, x + 0.2, 1.9, cw - 0.4, 0.9, [(title, 20, True, NAVY)])
    textbox(s, x + 0.2, 2.95, cw - 0.4, 3.5, [(body, 13, False, INK)])

notes(s, """
[6:30–8:00]

Three choices carry the rest of the thesis.

The algorithm. I compared constant voltage, perturb and observe, incremental conductance and a look-up table. Constant voltage is simple and does not sit on the true maximum. A look-up table can jump there in one cycle, and the stored duty cycle is wrong as soon as the panel ages or the number of cells changes. Incremental conductance is the best of the four on speed and on the steady oscillation, and it is the one I would write next. The first firmware had to be tunable on the microcontroller we already use. Perturb and observe gives a single step size, no maintenance, and enough speed for the one-second target.

The converter. The panel is always below the battery, so this is a boost, not a buck. The Victron charger we looked at is a buck and wants a higher string voltage, which these small panels do not have. Galvanic isolation is not required between the deck and this battery, and a non-isolated stage is smaller and more efficient. I used a synchronous boost so the diode drop, usually the largest single loss, is replaced by the on-resistance of a transistor. If a future string can sit above or below the battery, the zeta converter is the step-up and step-down candidate, because the output is not inverted and the current ripple is low.

The charge profile is constant-current, constant-voltage. More elaborate lithium profiles save time on a fast charger. Here the sun is the limit, and the pack is cycled rarely. Complexity would buy very little.
""")

# =============================================================================
# 8 Power stage
# =============================================================================
s = new()
kicker_title(s, "Design", "Synchronous boost, 100 kHz")
footer(s, 8, TOTAL)

blocks = [
    ("Switch", "EPC23102", "eGaN half-bridge with the gate driver in the package. 5.2 mΩ, 100 V, 35 A. Dead time set to 32 ns so the two devices never conduct together."),
    ("Inductor", "68 µH", "Above the 19 µH needed for continuous conduction at a ripple factor of 0.4. Würth part, 16 A rated, 10.3 mΩ. It is also the main heat source."),
    ("Capacitors", "2×56 µF in, 5×100 µF out", "Sized for 0.5 V and 0.1 V of ripple, then raised on the output after the current-ripple check. Ceramics in parallel take the high-frequency edge."),
    ("Point", "35 cells is the design point", "The stage still has to start at 20 cells, about 12 V, and survive 40 cells, about 29 V open-circuit, into a battery up to 50.4 V."),
]
gap = 0.14
cw = (CONTENT_W - gap) / 2
ch = 2.55
for i, (k, title, body) in enumerate(blocks):
    r, c = divmod(i, 2)
    x = ML + c * (cw + gap)
    y = 1.32 + r * (ch + gap)
    rrect(s, x, y, cw, ch, WHITE, LINE, 1)
    textbox(s, x + 0.24, y + 0.18, cw - 0.45, 0.28, [(k.upper(), 12, True, CYAN)])
    textbox(s, x + 0.24, y + 0.48, cw - 0.45, 0.5, [(title, 22, True, NAVY)])
    textbox(s, x + 0.24, y + 1.15, cw - 0.45, 1.2, [(body, 14, False, INK)])

notes(s, """
[8:00–9:20]

The power stage is a synchronous boost switching at one hundred kilohertz. That frequency keeps the magnetics small without pushing the switching loss too far at one hundred and fifty watts.

The switch is an EPC23102. It is a pair of enhancement-mode GaN FETs with the driver in the same package, about five milliohms, one hundred volts, thirty-five amps. GaN is the right device class at this frequency and this power. The package also has shoot-through protection, and the firmware still inserts dead time. On the scope, a timer value of three gives thirty-two nanoseconds. In simulation, dropping that margin changes efficiency by about one hundredth of a percent, so the margin stays.

The inductor is sixty-eight microhenries. The continuous-conduction limit at a reasonable ripple factor is about nineteen microhenries. I went higher to cut ripple and noise. The part is a Würth inductor, sixteen amps rated, about ten milliohms. It will turn out to be the hottest component, which matches the loss model.

Input capacitance is two fifty-six microfarad electrolytics. Output is five one-hundred microfarad parts, because a single electrolytic could not carry the ripple current. Small ceramics sit in parallel for the fast edge. The design point is thirty-five cells, about twenty-two volts at the maximum power point. The same board has to accept twenty cells and survive forty.
""")

# =============================================================================
# 9 Firmware
# =============================================================================
s = new()
kicker_title(s, "Design", "One microcontroller runs the charger")
footer(s, 9, TOTAL)

# left column tasks
rrect(s, ML, 1.3, 6.15, 5.52, WHITE, LINE, 1)
textbox(s, ML + 0.25, 1.45, 5.7, 0.35, [("STM32L476  ·  80 MHz  ·  12-bit ADC", 16, True, NAVY)])
tasks = [
    ("1 ms", "ADC", "Voltage, current and temperature. A limit trips the state machine for 5 s."),
    ("20 ms", "MPPT", "50 Hz. Average the samples, then sweep, perturb and observe, current limit or voltage limit."),
    ("100 ms", "CAN", "Boat bus. Panel, battery and auxiliary frames. Up to eight chargers on one device ID."),
    ("1 s", "Serial", "Configuration from the computer. Stored in flash, with a magic word and range checks."),
]
y = 2.0
for period, name, body in tasks:
    textbox(s, ML + 0.25, y, 1.15, 0.85, [(period, 16, True, CYAN)])
    textbox(s, ML + 1.45, y, 4.4, 0.3, [(name, 15, True, NAVY)])
    textbox(s, ML + 1.45, y + 0.32, 4.4, 0.7, [(body, 13, False, INK)])
    y += 1.12

rx = ML + 6.35
rw = CONTENT_W - 6.35
rrect(s, rx, 1.3, rw, 2.55, WHITE, LINE, 1)
textbox(s, rx + 0.22, 1.45, rw - 0.4, 0.3, [("Sensing", 16, True, NAVY)])
textbox(s, rx + 0.22, 1.9, rw - 0.4, 1.7, [
    ("INA253 shunt sensors, 3.7 mA per step. Resistive dividers, about 15 mV per step before calibration.", 14, False, INK, 8),
    ("NTC on the transistor, with a hardware comparator that can shut the bridge down.", 14, False, INK, 0),
])
rrect(s, rx, 4.02, rw, 2.8, WHITE, LINE, 1)
textbox(s, rx + 0.22, 4.16, rw - 0.4, 0.3, [("Lab step, after tuning", 16, True, NAVY)])
textbox(s, rx + 0.22, 4.6, rw - 0.4, 1.9, [
    ("0.7% duty step", 20, True, NAVY, 2),
    ("700 mW power deadband", 16, False, INK, 6),
    ("The deadband was removed for the outdoor tests, because it ignored slow irradiance changes.", 13, False, MUTED, 0),
])

notes(s, """
[9:20–10:40]

The controller is an STM32L476, the Cortex-M4 the team already uses, at eighty megahertz. A faster clock or a sixteen-bit ADC would help a later algorithm. For perturb and observe this one is enough. With a one-hundred-kilohertz PWM, the duty-cycle step is an eighth of a percent.

The firmware is a flag scheduler. The ADC runs every millisecond. The MPPT task was simulated at ten milliseconds and moved to twenty, fifty hertz, so each decision averages more samples. CAN goes out every hundred milliseconds. Serial, once a second, is how the computer talks to the board. A one-second watchdog resets a stuck loop.

The charging state machine has two families of states. If there is no panel or no battery, or the charge is finished, the bridge is off or it holds the maximum battery voltage, so a later connection does not need a precharge. When both sides are present it can sweep the curve, to step over a local peak from partial shade, then perturb and observe. If the battery current hits the limit it switches to a proportional current controller. At the voltage limit it holds the battery and lets the panel voltage rise.

Current is an INA253, a shunt with PWM rejection, about three point seven milliamps per ADC step. Voltage is a divider, about fifteen millivolts per step. A thermistor on the transistor also drives a comparator, so an overtemperature cut does not depend on software.

The Qt application shows the operating point on a power-voltage curve and the charge on a constant-current constant-voltage curve, and it writes the configuration into emulated EEPROM in flash.

The laboratory tune was a zero point seven percent step and a seven-hundred-milliwatt deadband. On the real panel that deadband was too wide for slow cloud changes, and it was removed before the outdoor runs.
""")

# =============================================================================
# 10 Simulation
# =============================================================================
s = new()
kicker_title(s, "Design", "Three models, three questions")
footer(s, 10, TOTAL)

sims = [
    ("01", "LTspice", "Does the power stage meet ripple and stay in continuous conduction?", "Panel model plus the boost, swept across the charge curve. Schottky diodes added on version 1.1 change efficiency by about 0.03% and were dropped."),
    ("02", "MATLAB losses", "Which component actually dissipates the power?", "About 1.98 W at the nominal case, 98.5% before PCB parasitics. Inductor first, then auxiliaries, then the GaN devices and the capacitors."),
    ("03", "Simulink", "Which perturb-and-observe step is fast without hunting?", "A 0.5% step misses the half-second target on a large temperature step. 1% and 2% are faster and oscillate more. The hardware step, 0.7%, sits in between."),
]
for i, (num, title, question, body) in enumerate(sims):
    y = 1.28 + i * 1.85
    rrect(s, ML, y, CONTENT_W, 1.72, WHITE, LINE, 1)
    rect(s, ML, y, 0.08, 1.72, CYAN)
    textbox(s, ML + 0.28, y + 0.16, 1.0, 0.4, [(num, 18, True, CYAN)])
    textbox(s, ML + 1.2, y + 0.16, 4.2, 0.4, [(title, 18, True, NAVY)])
    textbox(s, ML + 5.3, y + 0.18, 7.2, 0.4, [(question, 14, True, TEAL)])
    textbox(s, ML + 1.2, y + 0.7, CONTENT_W - 1.55, 0.85, [(body, 14, False, INK)])

notes(s, """
[10:40–11:40]

Before the board was sent out, three models answered three different questions. I will keep this short.

LTspice has the panel and the boost, and it was used to check ripple and continuous conduction along the charge curve. The Schottky diodes I added on the second board, in parallel with the GaN devices, pick up about three hundredths of a percent in that model. The dead time is too short for them to matter. They came off the design.

A separate MATLAB loss model uses the datasheet resistances. At the nominal operating point it predicts about two watts, which is ninety-eight and a half percent, before any PCB parasitic. The inductor is the largest term, then the auxiliary electronics that power the microcontroller, then the transistors and the capacitors. That ranking is what I later looked for with the thermal camera.

Simulink tunes the tracker. Irradiance moves the best duty cycle by about three percent across the range I swept. Temperature moves it by about nine percent, so a temperature step is the slow case. A half-percent step does not make the half-second target on a jump from twenty-five to eighty-five degrees. One and two percent are quicker and ring more around the peak. The step used on the board, zero point seven percent, is the compromise those runs pointed to.
""")

# =============================================================================
# 11 Prototype
# =============================================================================
s = new()
kicker_title(s, "Design", "Three boards, hand-soldered")
footer(s, 11, TOTAL)

vers = [
    ("V1", "First article", "Connector placed from a wrong 3D model. Programming header had no 5 V. UART pins were swapped. Electrically the stage worked; the bench work was slow."),
    ("V1.1", "The measured board", "Those faults fixed. Fan connector added after the inductor ran warm. Parallel Schottky diodes fitted and then left unused. Most results in the thesis are from this board."),
    ("V1.2", "The quiet board", "Extra ceramics for the switch node. Sensor filters moved from the sensors to the microcontroller pins, where the switching noise actually arrives."),
]
gap = 0.16
cw = (CONTENT_W - 2 * gap) / 3
for i, (ver, title, body) in enumerate(vers):
    x = ML + i * (cw + gap)
    rrect(s, x, 1.32, cw, 3.7, WHITE, LINE, 1)
    textbox(s, x + 0.22, 1.48, cw - 0.4, 0.4, [(ver, 22, True, CYAN)])
    textbox(s, x + 0.22, 2.0, cw - 0.4, 0.4, [(title, 16, True, NAVY)])
    textbox(s, x + 0.22, 2.55, cw - 0.4, 2.2, [(body, 14, False, INK)])

rrect(s, ML, 5.18, CONTENT_W, 1.65, NAVY)
textbox(s, ML + 0.35, 5.35, 3.2, 1.3, [
    ("~125 €", 32, True, WHITE, 0),
    ("parts and PCB", 13, False, RGBColor(0xC5, 0xD4, 0xE2), 0),
])
textbox(s, ML + 3.8, 5.45, 8.4, 1.15, [
    ("About 90 € of components and a PCB between a few euros and 35 €, depending on the fabricator. Below the 240 € Genasun, and below the 240 € ceiling set at the start.", 15, False, WHITE),
])

notes(s, """
[11:40–12:30]

All three boards were drawn in Altium, made at Eurocircuits, and soldered by hand.

Version one had layout mistakes rather than a wrong power stage. The main connector sat in the wrong place because of a bad 3D model, the programming header did not bring five volts, and the UART pair was swapped. None of that stops the converter. All of it slows the lab.

Version one point one fixes those, adds a fan connector because the inductor was warm, and fits the Schottky diodes. They did not earn their cost, and the results I will show are mostly from this board.

Version one point two is the noise revision: more ceramic capacitance, and the analogue filters moved next to the ADC pins. The difference in the sensor traces is obvious. I did not have time to repeat every performance test on that last board.

The bill is about one hundred and twenty-five euros, of which about ninety is components. That is under the Genasun price and under the ceiling I set. Sponsorships would bring the number down further for the team.
""")

# =============================================================================
# 12 Noise
# =============================================================================
s = new()
kicker_title(s, "Evidence", "The first fault was switching noise")
footer(s, 12, TOTAL)

textbox(s, ML, 1.22, CONTENT_W, 0.7, [
    ("Over-current trips were false. Spikes on the input current ran from about 4 A to 12 A. Nine extra 1 µF ceramics did most of the work; six 100 nF parts are included in the final column.", 15, False, INK),
])

# mini table header + rows as cards
headers = ["", "Original", "+9 × 1 µF", "Final"]
data = [
    ("Input current", "1800 mA", "640 mA", "292 mA"),
    ("Output current", "800 mA", "300 mA", "220 mA"),
    ("Input voltage", "2.0 V", "0.35 V", "0.38 V"),
    ("Output voltage", "8.0 V", "2.3 V", "2.2 V"),
]
cols = [2.4, 2.7, 3.2, 4.0]
# wait sum should be CONTENT_W = 12.373
cols = [2.55, 3.1, 3.3, 3.42]
x0 = ML
y0 = 2.05
rh = 0.62
x = x0
for i, htxt in enumerate(headers):
    rect(s, x, y0, cols[i] - 0.06, rh, NAVY)
    textbox(s, x + 0.12, y0, cols[i] - 0.24, rh, [(htxt, 13, True, WHITE)], anchor="middle")
    x += cols[i]
for r, row in enumerate(data):
    x = x0
    y = y0 + (r + 1) * rh
    bgc = WHITE if r % 2 == 0 else RGBColor(0xEAF, 0xF3, 0xF8) if False else RGBColor(0xE8, 0xF1, 0xF8)
    for c, val in enumerate(row):
        rect(s, x, y, cols[c] - 0.06, rh - 0.04, bgc, LINE, 0.75)
        col = NAVY if c == 0 else (GREEN if c == 3 else INK)
        bold = c == 0 or c == 3
        textbox(s, x + 0.12, y, cols[c] - 0.24, rh - 0.04, [(val, 14, bold, col)], anchor="middle")
        x += cols[c]

textbox(s, ML, 5.35, CONTENT_W, 1.5, [
    ("A conducted-emissions check, following the CISPR 25 method and compared with Class 5, stayed under those limits with a 10 Ω load and with no load. This is an indicative comparison, not a formal compliance test. The Schottky diodes did not help the noise and were removed.", 14, False, MUTED),
])

notes(s, """
[12:30–13:50]

The first time the converter ran, the protection thought it was in over-current. It was not a real overload. Switching spikes on the input current were large enough to cross the threshold, and on the scope the current was jumping from about four amps to about twelve.

I compared the board with the EPC23102 evaluation board. That board has ten one-microfarad ceramics on the output. Mine had one. Adding nine of those capacitors did most of the work. Six more one-hundred-nanofarad parts took the input-current spike from about one point eight amps down to about three hundred milliamps. These amplitudes are approximate; the scope trigger was not a formal peak measurement. The ranking is clear.

The Schottky diodes did not improve the noise, and they did not improve the efficiency enough to keep. They are not in the final bill of materials.

I then did a conducted measurement set up in the spirit of CISPR 25, because the worry on the boat is CAN and VHF. Against the Class 5 limits, the strictest class in that standard, the spectrum stayed below the limit both loaded and unloaded. I want to be precise with the committee: this is an indicative comparison on our setup. It is not a certified compliance test. The average is a little higher with no load, which fits a light-load waveform with more high-frequency content.
""")

# =============================================================================
# 13 Efficiency
# =============================================================================
s = new()
kicker_title(s, "Evidence", "Efficiency and temperature")
footer(s, 13, TOTAL)

stats = [
    ("96.8%", "Peak efficiency", "Includes the microcontroller and the sensors. Every charge-curve point was above 96.6%."),
    ("97–98%", "Stage alone", "About 0.5 W is the control electronics. Removing that loss puts the boost near the loss-model result."),
    ("51.6 °C", "Hottest, 3 hours", "Inside a closed box, at the high-power charge point. Stable after about one hour. No fan."),
]
gap = 0.16
cw = (CONTENT_W - 2 * gap) / 3
for i, (num, title, body) in enumerate(stats):
    x = ML + i * (cw + gap)
    rrect(s, x, 1.32, cw, 3.15, WHITE, LINE, 1)
    textbox(s, x + 0.2, 1.48, cw - 0.4, 0.7, [(num, 32, True, NAVY)])
    textbox(s, x + 0.2, 2.25, cw - 0.4, 0.4, [(title, 15, True, CYAN)])
    textbox(s, x + 0.2, 2.75, cw - 0.4, 1.45, [(body, 13, False, INK)])

rrect(s, ML, 4.65, CONTENT_W, 2.15, WHITE, LINE, 1)
textbox(s, ML + 0.28, 4.8, CONTENT_W - 0.5, 0.35, [("Two ripple numbers, measured on the same runs", 15, True, NAVY)])
textbox(s, ML + 0.28, 5.3, 5.8, 1.2, [
    ("32 mV", 26, True, TEAL, 0),
    ("input voltage ripple   ·   limit 500 mV", 13, False, MUTED, 0),
])
textbox(s, ML + 6.4, 5.3, 5.8, 1.2, [
    ("85 mV", 26, True, TEAL, 0),
    ("output voltage ripple   ·   limit 100 mV", 13, False, MUTED, 0),
])

notes(s, """
[13:50–15:10]

Efficiency was measured with a bench supply and power resistors, at four points along the charge curve, with a precision multimeter. The peak is ninety-six point eight percent. Every point is above ninety-six point six. That number includes the microcontroller, the sensors and the gate drive. The target was ninety percent.

About half a watt is the control circuit with the bridge off. If that quiescent loss is taken out, the boost itself sits around ninety-seven to ninety-eight percent, close to the MATLAB estimate of ninety-eight and a half. The measurement is about two points below that estimate, which is what I expect once PCB resistance and real component spread are in the circuit.

Efficiency rises with input voltage, because the duty cycle falls, and it falls again at very low current, because the half-watt of electronics is then a large fraction of the throughput. That is why a longer string is the better use of this topology.

On temperature, a ten-minute run raises the inductor by about ten degrees, into the low forties. A three-hour run at the high-power point, first in open air and then inside a cardboard box of the kind the team uses, levels off after about forty to sixty minutes. The highest reading in the box is fifty-one point six degrees. Nothing on the board asks for a fan in those conditions.

The voltage ripple on those same runs is thirty-two millivolts at the input and eighty-five at the output, inside the half-volt and tenth-of-a-volt limits. Do not mix these with the spike amplitudes on the previous slide. Those were the fast edges before the extra ceramics. These are the converter ripple.
""")

# =============================================================================
# 14 Tracking
# =============================================================================
s = new()
kicker_title(s, "Evidence", "Tracking on a photovoltaic emulator")
footer(s, 14, TOTAL)

textbox(s, ML, 1.22, CONTENT_W, 0.7, [
    ("A SM 1500 supply in panel mode, set up as 35 cells. Irradiance and temperature commanded over the network. Load: the SR03 battery. Tracking time means within ±5% of the maximum power point.", 15, False, INK),
])

quads = [
    ("< 100 ms", "Typical", "Staircase of irradiance, 1000 down to 200 W/m², and the temperature staircase, 25 to 85 °C. The return from 200 to 1000 W/m² is still under 100 ms."),
    ("200 ms", "Worst case", "Cooling the emulated panel from 85 °C to 25 °C in one step. Still inside the 1 s limit, and inside the 0.5 s typical target as well."),
    ("~99%", "Accuracy", "Average over the runs. The point drifts more at 85 °C. The likely cause is measurement noise. I could not prove that on this setup."),
    ("50 Hz", "Update", "1 kHz sampling, 0.7% step. The sweep state, used to skip a shaded local peak, was checked on a real panel after the supply tripped it."),
]
gap = 0.14
cw = (CONTENT_W - gap) / 2
ch = 2.15
for i, (num, title, body) in enumerate(quads):
    r, c = divmod(i, 2)
    x = ML + c * (cw + gap)
    y = 2.05 + r * (ch + gap)
    rrect(s, x, y, cw, ch, WHITE, LINE, 1)
    textbox(s, x + 0.22, y + 0.15, 2.3, 0.55, [(num, 26, True, NAVY)])
    textbox(s, x + 2.5, y + 0.25, cw - 2.8, 0.4, [(title, 16, True, CYAN)])
    textbox(s, x + 0.22, y + 0.85, cw - 0.44, 1.15, [(body, 13, False, INK)])

notes(s, """
[15:10–16:20]

Tracking was measured on a photovoltaic emulator, the SM 1500, configured as a thirty-five-cell panel, with the São Rafael battery as the load. I can command irradiance and temperature over the network, so the same test can be repeated later against another algorithm. That was the point of the setup.

Two staircases. Irradiance from one thousand watts per square metre down to two hundred, in steps of two hundred, then one jump back. Temperature from twenty-five to eighty-five degrees in steps of ten, then one jump back.

The time to get within five percent of the maximum power point is under one hundred milliseconds on the normal steps, and also on the fast irradiance jump. The slowest case is the fast cool-down, eighty-five degrees back to twenty-five, at about two hundred milliseconds. Both sit inside the half-second and one-second targets. Average tracking accuracy is about ninety-nine percent. At eighty-five degrees the point wanders more. I think that is measurement noise. I cannot claim I isolated it.

The sweep mode, which walks the duty cycle to find a global peak under partial shade, misbehaved on the power supply and was checked on a real panel instead. There it does what the state machine says: voltage rises, current falls, and perturb and observe takes over at the end.
""")

# =============================================================================
# 15 Field
# =============================================================================
s = new()
kicker_title(s, "Evidence", "The same profile in three places")
footer(s, 15, TOTAL)

places = [
    ("Laboratory", "Full charge", "Emulated panel into the small NAVICTUS pack, 12s1p. Constant current while the tracker holds the maximum power point, then constant voltage as the current falls. The state machine reaches “charge finished”."),
    ("On shore", "42 cells, cloud", "Two real panels in series. The first run failed because the duty-cycle ceiling was too low for 24 cells, and the deadband ignored slow irradiance. Both were fixed. The charge follows the clouds."),
    ("On the water", "NAV-45", "Same panels on the NAVICTUS boat. The pack charges, and the tracker follows when the array is lit. Power collapses when the heading shades the cells. Roll and pitch were not synchronized well enough to quantify."),
]
gap = 0.16
cw = (CONTENT_W - 2 * gap) / 3
for i, (place, title, body) in enumerate(places):
    x = ML + i * (cw + gap)
    rrect(s, x, 1.32, cw, 4.15, WHITE, LINE, 1)
    rect(s, x, 1.32, cw, 0.08, CYAN)
    textbox(s, x + 0.2, 1.52, cw - 0.4, 0.3, [(place.upper(), 12, True, CYAN)])
    textbox(s, x + 0.2, 1.9, cw - 0.4, 0.55, [(title, 20, True, NAVY)])
    textbox(s, x + 0.2, 2.6, cw - 0.4, 2.6, [(body, 13, False, INK)])

textbox(s, ML, 5.62, CONTENT_W, 1.2, [
    ("The on-water charger was electrically isolated from the rest of NAV-45, and the test was not on São Gabriel 01. CAN traffic, conducted noise and charging on the target boat are still to be done.", 14, False, MUTED),
])

notes(s, """
[16:20–17:40]

The function that matters is charging a lithium pack on the constant-current, constant-voltage curve, while the panel is at its maximum power point. I did that in three places, all on the small NAVICTUS pack so a cycle fits in a day.

In the laboratory, with the emulator, the curve is the textbook one. Constant current, the tracker on the peak, then constant voltage with the current falling, and the state machine ends in charge finished.

On shore I used two real panels in series, forty-two cells, on a cloudy day. The first attempts failed for reasons I should own. The maximum duty cycle was too low for a shorter string, and the power deadband was large enough that slow cloud changes never moved the operating point. I raised the duty-cycle limit and removed the deadband. After that, panel current follows the clouds and the battery still walks up the charge curve.

On the water the same panels went on the deck of NAV-45. The pack charges. When the heading puts the array in the shade of the boat, power drops to nearly nothing, and it recovers when the heading comes back. The panels had no bypass diodes, so one shaded cell limits the string. Roll and pitch were logged, and they were not synchronized tightly enough with the converter log. I can see places where power seems to follow roll. I will not put a number on that.

Two limits, said plainly. The charger was isolated from the rest of that boat, and the boat was not São Gabriel 01. Telemetry on the real CAN bus, noise next to the real radios, and a charge into the boat battery are the next test, not a result I have.
""")

# =============================================================================
# 16 Scorecard
# =============================================================================
s = new()
kicker_title(s, "Close", "Targets against what was measured")
footer(s, 16, TOTAL)

rows = [
    ("Continuous power", "150 W", "No overheating at ~130 W"),
    ("Efficiency", "> 90%", "96.8% peak"),
    ("Tracking, typical", "< 0.5 s", "< 0.1 s"),
    ("Tracking, worst case", "< 1 s", "0.2 s"),
    ("Tracking accuracy", "> 95%", "about 99%"),
    ("Output / input ripple", "0.10 V / 0.50 V", "0.085 V / 0.032 V"),
    ("String and cost", "20–40 cells, < 240 €", "24–42 cells, ~125 €"),
]
colw = [4.3, 3.5, 4.57]
headers = ["", "Target", "Result"]
y = 1.28
rh = 0.62
x = ML
for i, htxt in enumerate(headers):
    rect(s, x, y, colw[i] - 0.06, 0.48, NAVY)
    textbox(s, x + 0.14, y, colw[i] - 0.28, 0.48, [(htxt, 13, True, WHITE)], anchor="middle")
    x += colw[i]
for r, row in enumerate(rows):
    x = ML
    yy = y + 0.48 + r * 0.58
    for c, val in enumerate(row):
        fill = WHITE if r % 2 == 0 else RGBColor(0xE8, 0xF1, 0xF8)
        if c == 2:
            fill = AMBER_BG if r == 0 else GREEN_BG
        rect(s, x, yy, colw[c] - 0.06, 0.54, fill, LINE, 0.6)
        color = NAVY if c == 0 else (AMBER if c == 2 and r == 0 else GREEN if c == 2 else INK)
        textbox(s, x + 0.14, yy, colw[c] - 0.28, 0.54, [(val, 14, c != 1, color)], anchor="middle")
        x += colw[c]

notes(s, """
[17:40–18:40]

This is the slide I want the committee to keep.

Efficiency, both tracking times, accuracy, both ripples, the string length and the cost are on the right side of the target. Tracking is several times faster than the specification that came from the boat motion. The cost is about half the commercial unit the team uses, and the board can be reconfigured and it speaks CAN, which that unit does not.

The honest line is continuous power. The thermal run that supports “it does not overheat” was at about one hundred and thirty watts, the high-power point of the thirty-five-cell case, not a three-hour soak at one hundred and fifty. One hundred and fifty was the design target from the forty-cell panel. I have not demonstrated that last twenty watts as a long run.

The string was tested from twenty-four to forty-two cells, which covers the twenty-to-forty window and goes slightly past it. Battery voltage was exercised by real charges, not by a sweep of every voltage from thirty to fifty point four at full power.
""")

# =============================================================================
# 17 Conclusions
# =============================================================================
s = new()
kicker_title(s, "Close", "What this work shows")
footer(s, 17, TOTAL)

points = [
    ("1", "A boat-specific definition of fast", "Roll, pitch and a measurement at sea put the tracker on a one-second clock. The hardware settles in a fifth of that, or less."),
    ("2", "A charger the team can build", "Synchronous boost, perturb and observe, constant-current constant-voltage, CAN and a configuration tool. About 125 €, hand-assembled, three iterations."),
    ("3", "Evidence beyond the bench", "Ninety-six point eight percent, tracking near ninety-nine percent, a conducted spectrum under the strict CISPR 25 class on our setup, and a real charge on the water."),
    ("4", "A clear boundary on that evidence", "The water test was on NAV-45, isolated from the boat electrics. São Gabriel 01, the CAN bus, and a 150 W soak are the remaining proof, not claims I am making today."),
]
for i, (n, title, body) in enumerate(points):
    y = 1.28 + i * 1.38
    rrect(s, ML, y, CONTENT_W, 1.26, WHITE, LINE, 1)
    oval = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(ML + 0.18), Inches(y + 0.33), Inches(0.58), Inches(0.58))
    oval.fill.solid()
    oval.fill.fore_color.rgb = NAVY
    oval.line.fill.background()
    textbox(s, ML + 0.18, y + 0.33, 0.58, 0.58, [(n, 18, True, WHITE)], anchor="middle")
    # center the digit
    s.shapes[-1].text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    textbox(s, ML + 1.0, y + 0.12, CONTENT_W - 1.25, 0.4, [(title, 16, True, NAVY)])
    textbox(s, ML + 1.0, y + 0.55, CONTENT_W - 1.25, 0.6, [(body, 14, False, INK)])

notes(s, """
[18:40–19:30]

Four sentences, and then I will stop.

The useful definition of fast on this project comes from the boat, not from a generic MPPT paper. Motion near one hertz means the tracker should be there inside a second. The one I built is typically under a tenth of a second, and about a fifth of a second on the hardest step I measured.

The team can build it. Synchronous boost, perturb and observe, a proper lithium charge profile, CAN in the boat format, and a configuration application. Three board spins, soldered by hand, about one hundred and twenty-five euros.

The measurements that support it are the efficiency, the tracking accuracy, a conducted spectrum that sits under the strictest CISPR 25 class on our bench, and a charge that follows the right curve in the lab, on shore and on the water.

And the boundary. I have not yet run this charger on São Gabriel 01, on its CAN bus, next to its radios, into its battery. That is the integration test. It is the reason I am comfortable putting the board on the boat, and it is not a result in this thesis.
""")

# =============================================================================
# 18 Future
# =============================================================================
s = new()
kicker_title(s, "Close", "What I would do next")
footer(s, 18, TOTAL)

nexts = [
    ("On the boat", "Fit the charger on São Gabriel 01. Log CAN, repeat the conducted-noise check beside the real harness, and charge the low-voltage battery rather than an isolated test pack."),
    ("On the limits", "Higher input current, heat, humidity, and a reverse-polarity connection. The operating area is only mapped inside the tests I had time to run."),
    ("On the tracker", "Incremental conductance on the same emulator script, so the comparison is fair. A matched-cell irradiance sensor would also feed a later look-up or a loss estimate."),
    ("On the installation", "Interleave the four chargers. Output ripple then cancels, and one capacitor bank can be shared. That is the realistic way to cut cost and ripple together."),
]
gap = 0.14
cw = (CONTENT_W - gap) / 2
ch = 2.55
for i, (title, body) in enumerate(nexts):
    r, c = divmod(i, 2)
    x = ML + c * (cw + gap)
    y = 1.32 + r * (ch + 0.14)
    rrect(s, x, y, cw, ch, WHITE, LINE, 1)
    rect(s, x, y, 0.08, ch, CYAN if i % 2 == 0 else TEAL)
    textbox(s, x + 0.28, y + 0.2, cw - 0.5, 0.45, [(title, 18, True, NAVY)])
    textbox(s, x + 0.28, y + 0.8, cw - 0.5, 1.5, [(body, 14, False, INK)])

notes(s, """
[19:30–20:10]

If I continue, the order is the boat first.

Install one charger on São Gabriel, on the real CAN bus, and repeat the noise measurement with the real harness and the real radios in mind. Charge the low-voltage battery, not a pack sitting beside the hull with the rest of the electrics disconnected. Synchronize roll, pitch, panel temperature and irradiance with the converter log, so the effect of motion can actually be measured.

Then the corners I have not reached: more input current, a hot day, humidity, and someone connecting the panel backwards.

On the firmware, incremental conductance is the algorithm I already ranked first. It should be tuned with the same emulator scripts, or the comparison is not fair. A small cell of the same type, used as an irradiance sensor, would also make a later table or a loss estimate honest.

Last, the four chargers on the boat should not be four independent ripples. If they are interleaved, the output ripple cancels and the capacitor bank can be shared. That is the clean way to make the installation cheaper than four copies of this bill of materials.
""")

# =============================================================================
# 19 Questions
# =============================================================================
s = new(dark=True)
rect(s, 0, 0, 0.18, H, CYAN)
textbox(s, 0.75, 2.15, 11.5, 1.2, [("Thank you", 48, True, WHITE)])
rect(s, 0.75, 3.5, 2.1, 0.045, CYAN)
textbox(s, 0.75, 3.75, 11, 0.5, [("I will take questions.", 22, False, RGBColor(0xC5, 0xD4, 0xE2))])
textbox(s, 0.75, 5.6, 11, 1.0, [
    ("Afonso Daniel Guerreiro Coelho", 16, False, RGBColor(0xC5, 0xD4, 0xE2), 2),
    ("Fast response MPPT charger for the Técnico Solar Boat", 15, False, RGBColor(0x9B, 0xB0, 0xC4), 0),
])

notes(s, """
[20:10]

Thank you. I will take questions.

If a question goes to a figure I did not put on a slide, the ones I would open from the thesis are: the state-machine diagram, the loss breakdown at case 2, the efficiency versus irradiance for 24, 35 and 42 cells, and the on-water plot of power against heading.

Numbers worth having ready: dead time 32 ns, MPPT period 20 ms, step 0.7 percent, deadband removed outdoors, quiescent loss about 0.5 W, box temperature 51.6 °C, Genasun tracking about 15 Hz and 240 €.
""")

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "MPPT_Thesis_Defense.pptx")
prs.save(out)
print(out)
print("slides", len(prs.slides))
