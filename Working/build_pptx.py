#!/usr/bin/env python3
"""Complete the Udacity executive template (datalakeexecutivepresentation-starter-1.pptx)."""
import copy, os, sys
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script_data import SLIDES

ROOT = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(ROOT, "source_templates", "datalakeexecutivepresentation-starter-1.pptx")
DIAGRAM = os.path.join(ROOT, "diagram", "DataLakeSolutionArchitectureDiagram.png")
OUT = os.path.join(ROOT, "..", "Deliverables", "DataLakeExecutivePresentation.pptx")

CYAN = RGBColor(0x02, 0xB3, 0xE4); DARK = RGBColor(0x1F, 0x2D, 0x3D); GREY = RGBColor(0x5B, 0x67, 0x70)
WHITE = RGBColor(255, 255, 255); SOFT = RGBColor(0xF2, 0xF7, 0xFA)
C_ING = RGBColor(0x1D, 0x4E, 0xD8); C_STO = RGBColor(0x0F, 0x76, 0x6E); C_PRO = RGBColor(0xC2, 0x41, 0x0C); C_SRV = RGBColor(0x6D, 0x28, 0xD9)
FONT = "Arial"

prs = Presentation(TEMPLATE)
slides = list(prs.slides)


def shp(slide, name_part):
    for s in slide.shapes:
        if name_part in s.name:
            return s
    raise KeyError(name_part)


def drop(shape):
    shape._element.getparent().remove(shape._element)


def set_text(shape, text, size=None, bold=None, color=None):
    tf = shape.text_frame
    p0 = tf.paragraphs[0]
    r0 = p0.runs[0] if p0.runs else p0.add_run()
    r0.text = text
    for r in p0.runs[1:]:
        r._r.getparent().remove(r._r)
    for p in tf.paragraphs[1:]:
        p._p.getparent().remove(p._p)
    if size: r0.font.size = Pt(size)
    if bold is not None: r0.font.bold = bold
    if color is not None: r0.font.color.rgb = color
    r0.font.name = FONT


def add_runs(p, text, size, color, bold=False):
    """'**bold** normal' markup."""
    for i, seg in enumerate(text.split("**")):
        if not seg:
            continue
        r = p.add_run(); r.text = seg
        r.font.size = Pt(size); r.font.name = FONT; r.font.color.rgb = color
        r.font.bold = bold or (i % 2 == 1)


def textbox(slide, x, y, w, h, text, size=14, color=DARK, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, italic=False):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.05); tf.margin_top = tf.margin_bottom = Inches(0.03)
    tf.vertical_anchor = anchor
    lines = text if isinstance(text, list) else [text]
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        add_runs(p, ln, size, color, bold)
        if italic:
            for r in p.runs: r.font.italic = True
    return tb


def card(slide, x, y, w, h, fill=SOFT, line=None, radius=0.08):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.adjustments[0] = radius
    s.fill.solid(); s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line; s.line.width = Pt(1.25)
    s.shadow.inherit = False
    return s


def arrow(slide, x, y, w, h, color=CYAN):
    a = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    a.fill.solid(); a.fill.fore_color.rgb = color; a.line.fill.background(); a.shadow.inherit = False
    return a


def notes(slide, n):
    s = SLIDES[n - 1]
    txt = f"[Target time {s['target']}]  {s['cue']}\n\n{s['text']}"
    if s["transition"]:
        txt += f"\n\nTransition: {s['transition']}"
    slide.notes_slide.notes_text_frame.text = txt


# ---------------------------------------------------------------- slide 1 (title)
s1 = slides[0]
set_text([x for x in s1.shapes if x.has_text_frame and x.text_frame.text.strip() == "Data Lake Value Proposition"][0], "Data Lake Value Proposition")
set_text([x for x in s1.shapes if x.has_text_frame and x.text_frame.text.strip() == "STUDENT NAME"][0], "Suleiman Ojo, Data Architect")
for x in s1.shapes:
    if x.has_text_frame and x.text_frame.text.strip() == "Medical Data Processing Company":
        x.top = x.top + Inches(0.07)

# ---------------------------------------------------------------- build order: new slides use ONE_COLUMN_TEXT layout
layout = slides[2].slide_layout


def new_slide(title, subtitle):
    s = prs.slides.add_slide(layout)
    for ph in list(s.placeholders):
        t = ph.placeholder_format.idx
        if t == 0:
            ph.text_frame.text = title
        elif t == 2:
            ph.text_frame.text = subtitle
        elif t == 1:
            drop(ph)
    # mimic template title formatting by copying from template slide 3 shapes
    src = slides[2]
    for ph in s.placeholders:
        idx = ph.placeholder_format.idx
        ref = {0: "p14", 2: "p14"}  # positions come from layout; sizes below
    return s


def style_title(slide, title_text, sub_text):
    for ph in slide.placeholders:
        idx = ph.placeholder_format.idx
        if idx == 0:
            set_text(ph, title_text, 20, True)
        elif idx == 2:
            set_text(ph, sub_text, 15, False, GREY)


# ---------------------------------------------------------------- slide 2 (new): why we are here
s2 = new_slide("Why we are here", "One surge, one server, hours offline")
style_title(s2, "Why we are here", "One nightly surge took our service offline for hours")
stats = [("8,000", "facilities rely on our insights every day"), ("15 million", "files arrive every day and the volume grows 15–20% a year"),
         ("1 server", "holds all customer data: a single point of failure")]
x0, wcard, gap = 0.72, 2.72, 0.2
for i, (big, small) in enumerate(stats):
    x = x0 + i * (wcard + gap)
    card(s2, x, 1.95, wcard, 1.75, SOFT)
    textbox(s2, x, 2.05, wcard, 0.75, big, 34, CYAN if i < 2 else C_PRO, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    textbox(s2, x + 0.1, 2.85, wcard - 0.2, 0.8, small, 14, DARK, False, PP_ALIGN.CENTER)
card(s2, 0.72, 3.95, 8.56, 0.95, WHITE, CYAN)
textbox(s2, 0.85, 4.0, 8.3, 0.85, ["**What failed:** the nightly processing surge crashed the only database server, and restoring it takes hours.",
                                   "More hardware is not the answer: the server is already at its maximum."], 14, DARK, False, PP_ALIGN.LEFT, MSO_ANCHOR.MIDDLE)

# ---------------------------------------------------------------- slide 3: what is a data lake (template slide 3)
s3 = slides[2]
set_text([x for x in s3.shapes if x.has_text_frame and x.text_frame.text.strip() == "What is a Data Lake"][0], "What is a Data Lake", 20, True)
sub = [x for x in s3.shapes if x.has_text_frame and x.text_frame.text.strip() == "Executive summary"][0]
set_text(sub, "One secure home for all our data, kept in its original form", 15, False, GREY)
body = [x for x in s3.shapes if x.has_text_frame and x.text_frame.text.startswith("<Provide")][0]
body.top = Inches(1.75); body.height = Inches(1.15)
tf = body.text_frame; tf.clear()
p = tf.paragraphs[0]
add_runs(p, "A data lake keeps **every kind of data** (files, messages, records) in one place, so many teams can use the same data for **different jobs** at the same time.", 16, DARK)
p2 = tf.add_paragraph(); p2.space_before = Pt(6)
from pptx.oxml.ns import qn as _qn
from lxml import etree as _et
_pPr = p2._p.get_or_add_pPr(); _pPr.set("marL", "0"); _pPr.set("indent", "0"); _pPr.insert(0, _et.SubElement(_pPr, _qn("a:buNone")))
add_runs(p2, "It complements the record systems inside our customers’ facilities; it does not replace them.", 14, GREY)
# flow: sources -> lake -> uses
y = 3.15
card(s3, 0.72, y, 2.2, 1.55, SOFT)
textbox(s3, 0.78, y + 0.1, 2.08, 1.35, ["**Facilities send**", "files, messages and records from 8,000 sites"], 13, DARK, False, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
arrow(s3, 2.97, y + 0.55, 0.45, 0.45)
card(s3, 3.47, y, 2.45, 1.55, C_STO)
textbox(s3, 3.52, y + 0.1, 2.35, 1.35, ["**The data lake**", "secure, scalable, original data kept"], 14, WHITE, False, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
arrow(s3, 5.97, y + 0.55, 0.45, 0.45)
card(s3, 6.47, y, 2.81, 1.55, SOFT)
textbox(s3, 6.52, y + 0.1, 2.71, 1.35, ["**Used for**", "live dashboards • compliance reports • analysis • machine learning"], 13, DARK, False, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)

# ---------------------------------------------------------------- slide 4: four layers (template slide 4)
s4 = slides[3]
set_text([x for x in s4.shapes if x.has_text_frame and x.text_frame.text.strip() == "Components of Data Lake"][0], "Components of a Data Lake: four layers", 20, True)
set_text([x for x in s4.shapes if x.has_text_frame and x.text_frame.text.startswith("< Think")][0], "Follow one record: a nurse marks a bed as clean", 15, False, GREY)
drop([x for x in s4.shapes if x.has_text_frame and x.text_frame.text.startswith("A\n")][0])
layers = [("1  INGESTION", "The front door", "Receives and checks every file. A surge waits in line instead of crashing us.", C_ING),
          ("2  STORAGE", "The vault", "Keeps the original and the cleaned data safe, with copies in more than one place.", C_STO),
          ("3  PROCESSING", "The kitchen", "Cleans and organizes data, instantly or on a schedule.", C_PRO),
          ("4  SERVING", "The counter", "Gives each user the right view: live bed status, reports, analysis.", C_SRV)]
cw, g = 2.0, 0.187
for i, (nm, role, desc, col) in enumerate(layers):
    x = 0.72 + i * (cw + g)
    card(s4, x, 1.85, cw, 2.55, SOFT)
    hdr = card(s4, x, 1.85, cw, 0.5, col, None, 0.2)
    textbox(s4, x, 1.87, cw, 0.46, nm, 14, WHITE, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    textbox(s4, x + 0.08, 2.45, cw - 0.16, 0.4, role, 17, col, True, PP_ALIGN.CENTER)
    textbox(s4, x + 0.1, 2.9, cw - 0.2, 1.45, desc, 13, DARK, False, PP_ALIGN.CENTER)
    if i < 3:
        arrow(s4, x + cw - 0.02, 2.0, 0.22, 0.22, GREY)
card(s4, 0.72, 4.55, 8.56, 0.5, WHITE, CYAN)
textbox(s4, 0.8, 4.57, 8.4, 0.46, "Result: the bed shows as available on the facility dashboard in about a minute (our target).", 13, DARK, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)

# ---------------------------------------------------------------- slide 5: lake vs warehouse (template slide 6; slide 5 is guidance only)
s5 = slides[5]
cols = [x for x in s5.shapes if x.has_text_frame and x.text_frame.text.startswith("A\n")]
left = [c for c in cols if c.left < Inches(3)][0]; right = [c for c in cols if c.left > Inches(3)][0]
ttl_w = [x for x in s5.shapes if x.has_text_frame and x.text_frame.text.strip() == "Data Warehouse"][0]
ttl_l = [x for x in s5.shapes if x.has_text_frame and x.text_frame.text.strip() == "Data Lake"][0]
set_text(ttl_w, "Data Warehouse", 18, True); set_text(ttl_l, "Data Lake", 18, True, C_STO)
ttl_w.top = ttl_l.top
WH = ["**Data types:** neat tables only", "**Structure:** shaped before it is stored", "**Typical work:** fixed reports and dashboards",
      "**History:** originals often discarded after loading", "**Growth:** bigger, costlier servers"]
DL = ["**Data types:** any: files, XML, text, messages", "**Structure:** stored first, shaped when needed", "**Typical work:** reports, live streams, analysis, machine learning",
      "**History:** originals kept, so data can be reprocessed", "**Growth:** add ordinary machines as needed"]
for box, items_ in ((left, WH), (right, DL)):
    box.height = Inches(2.9); box.top = Inches(1.35)
    tf = box.text_frame; tf.clear(); tf.word_wrap = True
    for i, it in enumerate(items_):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(7); p.space_before = Pt(0); p.line_spacing = 1.0
        add_runs(p, it, 14, DARK)
card(s5, 0.72, 4.35, 8.56, 0.6, WHITE, CYAN)
textbox(s5, 0.8, 4.37, 8.4, 0.56, "For us: a bigger warehouse would repeat today’s limits. The lake adds live data, full history and room to grow.", 13, DARK, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
for x in list(s5.shapes):
    if x.has_text_frame and "Udacity IPS" in x.text_frame.text:
        pass

# ---------------------------------------------------------------- slide 6: business value (template slide 7)
s6 = slides[6]
set_text([x for x in s6.shapes if x.has_text_frame and x.text_frame.text.strip() == "Business Value of Data Lake"][0], "Business Value of the Data Lake", 20, True)
set_text([x for x in s6.shapes if x.has_text_frame and x.text_frame.text.startswith("< Think")][0], "Four benefits, each tied to a problem we have today", 15, False, GREY)
for x in list(s6.shapes):
    if x.has_text_frame and x.text_frame.text.startswith("A\n"):
        drop(x)
ben = [("Fewer outages", "Surges wait in line and work is spread over many machines. No single server to crash.", C_ING),
       ("Room to grow", "From about 8 TB today, growing around 20% a year: we add capacity instead of redesigning.", C_STO),
       ("Faster answers", "Bed availability and reports refresh in seconds to minutes, not next day (targets to confirm).", C_PRO),
       ("Audit-ready compliance", "Every figure traces back to the original file. Access to patient data is controlled and logged.", C_SRV)]
bw_, bh = 4.18, 1.3
for i, (hd, tx, col) in enumerate(ben):
    x = 0.72 + (i % 2) * (bw_ + 0.2); y = 1.75 + (i // 2) * (bh + 0.15)
    card(s6, x, y, bw_, bh, SOFT)
    card(s6, x, y, 0.1, bh, col, None, 0.5)
    textbox(s6, x + 0.2, y + 0.07, bw_ - 0.3, 0.4, hd, 17, col, True)
    textbox(s6, x + 0.2, y + 0.5, bw_ - 0.3, bh - 0.55, tx, 13, DARK)
card(s6, 0.72, 4.68, 8.56, 0.42, WHITE, CYAN)
textbox(s6, 0.8, 4.68, 8.4, 0.42, "Plus: open standards (no vendor lock-in) and the same data ready for machine learning.", 13, DARK, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)

# ---------------------------------------------------------------- slide 7: architecture diagram (template slide 8)
s7 = slides[7]
for x in list(s7.shapes):
    if x.is_placeholder:
        drop(x)
from PIL import Image
im = Image.open(DIAGRAM); ar = im.width / im.height
H_IN = 5.5; W_IN = H_IN * ar
bg = s7.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
bg.fill.solid(); bg.fill.fore_color.rgb = WHITE; bg.line.fill.background(); bg.shadow.inherit = False
pic = s7.shapes.add_picture(DIAGRAM, Inches((10 - W_IN) / 2), Inches(0.06), Inches(W_IN), Inches(H_IN))
pic._element.nvPicPr.cNvPr.set("descr", "Enterprise data lake architecture diagram: sources, ingestion, storage, processing, serving, consumers, with metadata, security and operations bands")

# ---------------------------------------------------------------- slide 8 (new): trade-offs, phases, decision
s8 = new_slide("How we get there safely", "")
style_title(s8, "How we get there safely", "Honest trade-offs, four checked steps, one decision")
steps = ["**Prove it:** small pilot with a few facilities", "**Run side by side** with today’s system and compare results",
         "**Move reports and history,** then live bed views", "**Switch everyone over** and retire the nightly batch"]
textbox(s8, 0.72, 1.7, 4.3, 0.35, "Four steps, each with a checkpoint", 15, CYAN, True)
for i, st in enumerate(steps):
    y = 2.1 + i * 0.62
    c = card(s8, 0.72, y, 0.5, 0.5, CYAN, None, 0.5)
    textbox(s8, 0.72, y, 0.5, 0.5, str(i + 1), 16, WHITE, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    textbox(s8, 1.3, y, 3.7, 0.52, st, 12.5, DARK, False, PP_ALIGN.LEFT, MSO_ANCHOR.MIDDLE)
card(s8, 5.2, 1.7, 4.08, 2.85, SOFT)
textbox(s8, 5.32, 1.75, 3.9, 0.35, "Honest trade-offs", 15, C_PRO, True)
textbox(s8, 5.32, 2.15, 3.85, 2.35, ["• More moving parts than one database: we need a skilled platform team and training.", "",
                                     "• “Near real-time” means seconds to minutes, not instant.", "",
                                     "• Technology alone does not make us compliant: we still need our processes and legal review."], 12.5, DARK)
bar = card(s8, 0.72, 4.66, 8.56, 0.52, CYAN, None, 0.25)
textbox(s8, 0.8, 4.66, 8.4, 0.52, "Decision today: approve the proof of concept; name a platform lead and a security owner.", 13, WHITE, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)

# ---------------------------------------------------------------- slide 9 thank you (template slide 9)
s9 = slides[8]
ty = [x for x in s9.shapes if x.has_text_frame and x.text_frame.text.strip() == "THANK YOU"][0]
set_text(ty, "THANK YOU")
textbox(s9, 2.28, 3.0, 5.4, 0.5, "Questions and discussion", 15, GREY, False, PP_ALIGN.CENTER)

# ---------------------------------------------------------------- remove template guidance slides (agenda, lake-vs-warehouse intro), reorder
sldIdLst = prs.slides._sldIdLst
ids = list(sldIdLst)
by_slide = {id_.rId: id_ for id_ in ids}


smap = {}
for id_ in ids:
    smap[id(prs.part.related_part(id_.rId))] = id_


def sid(slide):
    return smap[id(slide.part)]


agenda, intro = slides[1], slides[4]
order = [slides[0], s2, s3, s4, s5, s6, s7, s8, s9]
els = [sid(s) for s in order]
for sl in (agenda, intro):
    el = sid(sl)
    prs.part.drop_rel(el.rId)
for el in list(sldIdLst):
    sldIdLst.remove(el)
for el in els:
    sldIdLst.append(el)

for i, s in enumerate(order, 1):
    notes(s, i)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
prs.core_properties.title = "Data Lake Value Proposition"
prs.core_properties.author = "Suleiman Ojo"
prs.save(OUT)
print("saved", OUT, len(prs.slides._sldIdLst), "slides")
