#!/usr/bin/env python3
"""Single-source model for the Medical Data Lake architecture diagram.

Emits: PDF (vector, deliverable), SVG (editable in Inkscape/Figma/Illustrator),
draw.io XML (editable in diagrams.net) and a PNG render for DOCX/PPTX embedding.
Every text block is auto-wrapped and asserted to fit its box.
"""
import math, os, sys, html
from reportlab.pdfgen import canvas
from reportlab.pdfbase.pdfmetrics import stringWidth

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
W, H = 1600, 1010
F, FB = "Helvetica", "Helvetica-Bold"

# palette ---------------------------------------------------------------
C = dict(
    ing=("#1D4ED8", "#EFF6FF"), sto=("#0F766E", "#F0FDFA"), pro=("#C2410C", "#FFF7ED"),
    srv=("#6D28D9", "#F5F3FF"), neu=("#475569", "#F1F5F9"), meta=("#A16207", "#FEFCE8"),
    sec=("#BE185D", "#FDF2F8"), ops=("#4D7C0F", "#F7FEE7"), fail=("#B91C1C", "#FEF2F2"),
)
INK, SUB = "#0F172A", "#334155"
E_STREAM, E_BATCH, E_QUERY, E_CTRL, E_FAIL = "#EA580C", "#1D4ED8", "#0F766E", "#64748B", "#B91C1C"

items = []          # model objects (dicts)
errors = []


def wrap(text, font, size, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if stringWidth(t, font, size) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def tile(x, y, w, h, title, desc, key, tsize=17, dsize=15.5, fill="#FFFFFF", name=None):
    acc = C[key][0]
    inner = w - 22
    if isinstance(desc, str):
        dl = wrap(desc, F, dsize, inner)
    else:
        dl = desc
    for ln in dl:
        if stringWidth(ln, F, dsize) > inner:
            errors.append(f"line too wide in '{title}': {ln}")
    if stringWidth(title, FB, tsize) > inner:
        errors.append(f"title too wide: {title}")
    need = 9 + tsize * 1.25 + len(dl) * (dsize * 1.25) + 7
    if need > h + 0.5:
        errors.append(f"tile '{title}' needs h={need:.0f} has {h}")
    items.append(dict(t="tile", x=x, y=y, w=w, h=h, title=title, lines=dl, acc=acc,
                      fill=fill, tsize=tsize, dsize=dsize))
    return dict(x=x, y=y, w=w, h=h, r=x + w, b=y + h, cy=y + h / 2)


def box(x, y, w, h, key, sw=2.0, dash=False):
    items.append(dict(t="box", x=x, y=y, w=w, h=h, fill=C[key][1], stroke=C[key][0], sw=sw, dash=dash))


def banner(x, y, w, h, text, key, size=22):
    items.append(dict(t="banner", x=x, y=y, w=w, h=h, text=text, fill=C[key][0], size=size))


def label(x, y, text, size=15, bold=False, color=SUB, anchor="start"):
    items.append(dict(t="label", x=x, y=y, text=text, size=size, bold=bold, color=color, anchor=anchor))


def edge(pts, color, width=2.4, dash=False, end=True, start=False):
    items.append(dict(t="edge", pts=pts, color=color, w=width, dash=dash, end=end, start=start))


def badge(cx, cy, n):
    items.append(dict(t="badge", cx=cx, cy=cy, n=str(n)))


# ---------------------------------------------------------------- layout
M = 12
G = 36
cols = {}
x = M
for k, w in (("src", 175), ("ing", 240), ("sto", 320), ("pro", 245), ("srv", 235), ("con", 181)):
    cols[k] = (x, w)
    x += w + G
assert x - G + M == W, (x - G + M)
X = {k: v[0] for k, v in cols.items()}
Wd = {k: v[1] for k, v in cols.items()}

# title bar
label(M, 38, "Enterprise Data Lake for the Medical Data Processing Company", 28, True, INK)
label(W - M, 36, "Open-source reference architecture  |  batch + near-real-time  |  Kubernetes-portable", 17, False, SUB, "end")

TOP, BOT = 104, 624
spec = [("src", "SOURCES", "neu"), ("ing", "1  INGESTION", "ing"), ("sto", "2  STORAGE  (the lake)", "sto"),
        ("pro", "3  PROCESSING", "pro"), ("srv", "4  SERVING", "srv"), ("con", "CONSUMERS", "neu")]
for k, name, key in spec:
    banner(X[k], 62, Wd[k], 38, name, key)
    box(X[k], TOP, Wd[k], BOT - TOP, key)

PAD = 8
def bx(k): return X[k] + PAD
def bw(k): return Wd[k] - 2 * PAD

# ---- sources
s1 = tile(bx("src"), 112, bw("src"), 100, "File drops", "SFTP / FTP push or pull; gzip ZIPs of CSV, TXT, XML", "neu")
s2 = tile(bx("src"), 220, bw("src"), 100, "Customer APIs", ["REST / JSON;", "HL7 v2 / FHIR", "(proposed)"], "neu")
s4 = tile(bx("src"), 330, bw("src"), 100, "Legacy store", "8.4 TB SQL Server history, exported once", "neu")
s3 = tile(bx("src"), 440, bw("src"), 100, "Facility DBs", "row-level changes read as CDC", "neu")
tile(bx("src"), 544, bw("src"), 76, "Confirmed load", ["77,000 ZIPs,", "15 M files / day"], "neu")

# ---- ingestion
nifi = tile(bx("ing"), 112, bw("ing"), 190, "Apache NiFi",
            ["SFTP/FTP fetch, REST pull", "unzip, checksum, tag file", "validate format + schema",
             "back-pressure when busy", "clustered: scale out"], "ing")
kafka = tile(bx("ing"), 346, bw("ing"), 164, "Apache Kafka",
             ["3+ brokers, 3 replicas", "topics: records, cdc, dlq", "replay from any offset",
              "Kafka Connect + Debezium", "capture database changes"], "ing")
tile(bx("ing"), 522, bw("ing"), 94, "Failure isolation",
     "bad files go to quarantine; Kafka absorbs surges", "fail")

# ---- storage
sx, sw_ = bx("sto"), bw("sto")
strip = tile(sx, 112, sw_, 78, "Ceph RGW: add nodes to grow", "S3 API; hot NVMe x3, warm/cold HDD EC 4+2; DR site", "sto")
raw = tile(sx, 194, sw_, 76, "RAW zone", "original ZIP files + manifest, never modified (object lock)", "sto")
quar = tile(sx, 274, sw_, 76, "QUARANTINE zone", "invalid files + reason code; fix, then replay", "sto")
std = tile(sx, 414, sw_, 96, "STANDARDIZED zone", "Iceberg + Parquet, partitioned by day and facility; validated, deduplicated", "sto")
cur = tile(sx, 516, sw_, 96, "CURATED zone", "Iceberg + Parquet: encounters, bed status, compliance marts, research sets", "sto")

# ---- processing
px, pw = bx("pro"), bw("pro")
air = tile(px, 112, pw, 60, "Apache Airflow", "schedules and retries jobs", "pro")
spark = tile(px, 194, pw, 124, "Apache Spark",
             ["batch: backfill, reprocess", "MERGE upserts, compaction", "ML feature preparation", "scale out executors"], "pro")
flink = tile(px, 340, pw, 130, "Apache Flink",
             ["streaming, seconds latency", "dedupe, handle late data", "exactly-once checkpoints", "upserts for CDC tables"], "pro")
ge = tile(px, 482, pw, 80, "Great Expectations", "rule checks: pass or quarantine", "pro")

# ---- serving
vx, vw = bx("srv"), bw("srv")
jup = tile(vx, 112, vw, 120, "JupyterHub",
           ["notebooks for ML research", "TensorFlow, PyTorch, Spark", "de-identified data only", "reads via Trino / PyIceberg"], "srv")
pg = tile(vx, 316, vw, 118, "PostgreSQL + API",
          ["live bed and encounter", "state, 3-node HA", "seconds-fresh reads"], "srv")
sup = tile(vx, 454, vw, 76, "Apache Superset", "dashboards, reports", "srv")
tri = tile(vx, 542, vw, 78, "Trino", "interactive + ad-hoc SQL, row/column policies", "srv")
label(vx + 2, 306, "OPERATIONAL (seconds)", 15, True, E_STREAM)
label(vx + 2, 449, "ANALYTICAL PATH", 15, True, "#6D28D9")

# ---- consumers
cx_, cw = bx("con"), bw("con")
c1 = tile(cx_, 112, cw, 120, "Data scientists", "ML and research on de-identified data", "neu")
c2 = tile(cx_, 316, cw, 118, "Portal users", "live bed availability and admissions per facility", "neu")
c3 = tile(cx_, 454, cw, 76, "Executives, ops", "dashboards and reports", "neu")
c4 = tile(cx_, 542, cw, 78, "Reports and BI", "compliance reports; JDBC / ODBC tools", "neu")

# ---------------------------------------------------------------- edges
mid = lambda a, b: (a + b) / 2
# sources -> ingestion
edge([(s1["r"], 162), (nifi["x"], 162)], E_BATCH); badge(mid(s1["r"], nifi["x"]), 146, 1)
edge([(s2["r"], 270), (nifi["x"], 270)], E_BATCH)
lane = s4["r"] + G / 2
edge([(s4["r"], s4["cy"]), (lane, s4["cy"]), (lane, 290), (nifi["x"], 290)], E_BATCH, dash=True)
edge([(s3["r"], 478), (kafka["x"], 478)], E_STREAM); badge(mid(s3["r"], kafka["x"]), 462, 2)
# NiFi -> lake
edge([(nifi["r"], 232), (raw["x"], 232)], E_BATCH); badge(mid(nifi["r"], raw["x"]), 216, 3)
edge([(nifi["r"], 292), (quar["x"], 292)], E_FAIL, dash=True)
# NiFi -> Kafka
nx = nifi["x"] + nifi["w"] / 2
edge([(nx, nifi["b"]), (nx, kafka["y"])], E_STREAM); badge(nx + 22, mid(nifi["b"], kafka["y"]), 4)
# Kafka -> Flink streaming bypass through the lake corridor
edge([(kafka["r"], 392), (flink["x"], 392)], E_STREAM, 3.2)
badge(kafka["r"] + 20, 392 - 17, 5)
label(sx + sw_ / 2, 376, "stream path: no waiting for file landing", 15, True, E_STREAM, "middle")
# processing <-> lake
lake_r = X["sto"] + Wd["sto"]
edge([(flink["x"], 454), (lake_r, 454)], E_STREAM, 2.8, start=True); badge(mid(lake_r, flink["x"]), 438, 6)
edge([(spark["x"], 246), (lake_r, 246)], E_BATCH, 2.8, start=True); badge(mid(lake_r, spark["x"]), 230, 8)
edge([(ge["x"], 522), (lake_r, 522)], E_BATCH, 2.4, start=True)
nxa = air["x"] + air["w"] / 2
edge([(nxa, air["b"]), (nxa, spark["y"])], E_CTRL, 2.0, dash=True)
# flink -> postgres
edge([(flink["r"], 400), (pg["x"], 400)], E_STREAM, 3.0); badge(mid(flink["r"], pg["x"]), 384, 7)
# lake -> trino (read corridor under processing column)
edge([(lake_r, 592), (tri["x"], 592)], E_QUERY, 2.8); badge(lake_r + 18, 576, 9)
label(px + pw / 2, 584, "Iceberg reads via S3 API", 15, True, E_QUERY, "middle")
# serving internals + consumers
edge([(sup["x"] + vw / 2, sup["b"]), (sup["x"] + vw / 2, tri["y"])], E_QUERY, 2.2)
edge([(jup["r"], jup["cy"]), (c1["x"], jup["cy"])], E_QUERY)
edge([(pg["r"], 400), (c2["x"], 400)], E_STREAM, 3.0); badge(mid(pg["r"], c2["x"]), 384, 10)
edge([(sup["r"], sup["cy"]), (c3["x"], sup["cy"])], E_QUERY)
edge([(tri["r"], tri["cy"]), (c4["x"], tri["cy"])], E_QUERY)

# ---------------------------------------------------------------- cross-cutting bands
bands = [
    (634, "meta", "METADATA, CATALOG, LINEAGE",
     [("Apicurio Registry", "Avro / JSON schemas with compatibility rules"),
      ("Apache Polaris", "Iceberg REST catalog: table metadata and snapshots"),
      ("Pipeline config", "PostgreSQL + Git: one generic job per source type"),
      ("OpenMetadata", "catalog, lineage, owners, glossary, quality results")]),
    (720, "sec", "SECURITY, PRIVACY, AUDIT",
     [("TLS on every hop", "encrypted in transit; per-service identities"),
      ("Ceph SSE + OpenBao", "encrypted at rest; keys held in OpenBao"),
      ("Keycloak", "single sign-on (OIDC), MFA, role mapping"),
      ("Open Policy Agent", "row (facility) + column (PHI) rules in Trino; audit trail")]),
    (806, "ops", "OPERATIONS, RECOVERY",
     [("Prometheus + Grafana", "lag, throughput, errors, alerts"),
      ("Backup + DR", "RGW multisite copy, PostgreSQL PITR, timed restore drills"),
      ("Kubernetes", "portable runtime, autoscaling, rolling upgrades"),
      ("SLO dashboards", "data freshness, query latency, availability")]),
]
BH = 78
for y0, key, name, tiles_ in bands:
    box(M, y0, W - 2 * M, BH + 4, key, sw=1.6)
    # band label chip under SOURCES column
    t_lines = wrap(name, FB, 15.5, Wd["src"] - 22)
    items.append(dict(t="chip", x=bx("src"), y=y0 + 4, w=bw("src"), h=BH - 4, lines=t_lines, fill=C[key][0], size=15.5))
    targets = [("ing", 1), ("sto", 1), ("pro", 1), ("srv", 2)]
    for (k, span), (tt, dd) in zip(targets, tiles_):
        x0 = bx(k)
        w0 = bw(k) if span == 1 else (X["con"] + Wd["con"] - PAD) - bx("srv")
        tile(x0, y0 + 4, w0, BH - 4, tt, dd, key, tsize=16.5, dsize=15)
# metadata dashed links up into the layers
for k in ("ing", "sto", "pro"):
    xm = X[k] + Wd[k] / 2
    edge([(xm, 634 + 4), (xm, BOT)], "#A16207", 2.0, dash=True)
xm = X["srv"] + Wd["srv"] / 2
edge([(xm, 638), (xm, BOT)], "#A16207", 2.0, dash=True)

# ---------------------------------------------------------------- key
label(M, 912, "DATA FLOWS", 17, True, INK)
flows = ["Files and APIs in: ZIP, CSV, TXT, XML, JSON", "CDC row changes into Kafka (Avro / JSON)",
         "Original files land unchanged in RAW", "Validated records published to Kafka",
         "Stream path: Kafka to Flink, event time", "Flink commits Iceberg / Parquet tables",
         "Flink upserts live state to PostgreSQL", "Spark batch: raw to standardized to curated",
         "Trino reads tables via S3 API, no copies", "Consumers: JDBC / ODBC, REST, HTTPS"]
col_w, rows = 372, 4
for i, t_ in enumerate(flows):
    cxi, ryi = i // rows, i % rows
    xx, yy = M + cxi * col_w, 938 + ryi * 22
    badge(xx + 12, yy - 5, i + 1)
    if stringWidth(t_, F, 15) > col_w - 34:
        errors.append("flow text too wide: " + t_)
    label(xx + 30, yy, t_, 15, False, SUB)
lx, ly = 1180, 912
label(lx, ly, "LINE KEY", 17, True, INK)
for i, (col, txt, dsh, wd) in enumerate([
        (E_STREAM, "streaming / near-real-time", False, 3.2), (E_BATCH, "batch / file path", False, 2.4),
        (E_QUERY, "query and read", False, 2.4), (E_CTRL, "control and metadata", True, 2.0),
        (E_FAIL, "failure: quarantine, replay", True, 2.4)]):
    yy = 934 + i * 16
    edge([(lx, yy - 5), (lx + 60, yy - 5)], col, wd, dsh)
    label(lx + 72, yy, txt, 15, False, SUB)

if errors:
    print("LAYOUT ERRORS:")
    for e in errors:
        print("  -", e)
    sys.exit(1)

# ================================================================ renderers
def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def arrow_poly(p0, p1, size=11):
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    tip = p1
    a1 = (tip[0] - size * math.cos(ang - 0.42), tip[1] - size * math.sin(ang - 0.42))
    a2 = (tip[0] - size * math.cos(ang + 0.42), tip[1] - size * math.sin(ang + 0.42))
    return [tip, a1, a2]


def edge_segments(it):
    pts = it["pts"]
    heads = []
    if it["end"]:
        heads.append((pts[-2], pts[-1]))
    if it["start"]:
        heads.append((pts[1], pts[0]))
    # shorten line ends under arrowheads
    p = [list(q) for q in pts]
    def shorten(a, b, d=8):
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        return [b[0] - d * math.cos(ang), b[1] - d * math.sin(ang)]
    if it["end"]:
        p[-1] = shorten(p[-2], p[-1])
    if it["start"]:
        p[0] = shorten(p[1], p[0])
    return p, heads


# ---- PDF
os.makedirs(OUT, exist_ok=True)
pdf_path = os.path.join(OUT, "DataLakeSolutionArchitectureDiagram.PDF")
c = canvas.Canvas(pdf_path, pagesize=(W, H))
c.setTitle("Data Lake Solution Architecture Diagram - Medical Data Processing Company")
c.setAuthor("Data Architect")
c.setSubject("Open-source enterprise data lake: ingestion, storage, processing, serving")
c.setFillColorRGB(1, 1, 1); c.rect(0, 0, W, H, stroke=0, fill=1)


def Y(y): return H - y


def rrect(x, y, w, h, r, fill=None, stroke=None, sw=1, dash=False):
    if fill: c.setFillColorRGB(*hexrgb(fill))
    if stroke: c.setStrokeColorRGB(*hexrgb(stroke)); c.setLineWidth(sw)
    c.setDash(5, 4) if dash else c.setDash()
    c.roundRect(x, Y(y + h), w, h, r, stroke=1 if stroke else 0, fill=1 if fill else 0)
    c.setDash()


def ctext(x, y, s, size, bold, color, anchor="start"):
    c.setFont(FB if bold else F, size)
    c.setFillColorRGB(*hexrgb(color))
    if anchor == "middle": c.drawCentredString(x, Y(y), s)
    elif anchor == "end": c.drawRightString(x, Y(y), s)
    else: c.drawString(x, Y(y), s)


for it in items:
    t = it["t"]
    if t == "box":
        rrect(it["x"], it["y"], it["w"], it["h"], 10, it["fill"], it["stroke"], it["sw"], it["dash"])
    elif t == "banner":
        rrect(it["x"], it["y"], it["w"], it["h"], 8, it["fill"], None)
        ctext(it["x"] + it["w"] / 2, it["y"] + it["h"] / 2 + it["size"] * 0.34, it["text"], it["size"], True, "#FFFFFF", "middle")
    elif t == "tile":
        rrect(it["x"], it["y"], it["w"], it["h"], 7, it["fill"], it["acc"], 1.6)
        c.setFillColorRGB(*hexrgb(it["acc"])); c.rect(it["x"] + 1, Y(it["y"] + it["h"] - 1), 6, it["h"] - 2, stroke=0, fill=1)
        ty = it["y"] + 9 + it["tsize"] * 0.95
        ctext(it["x"] + 14, ty, it["title"], it["tsize"], True, INK)
        for i, ln in enumerate(it["lines"]):
            ctext(it["x"] + 14, ty + it["tsize"] * 0.35 + (i + 1) * it["dsize"] * 1.25, ln, it["dsize"], False, SUB)
    elif t == "chip":
        rrect(it["x"], it["y"], it["w"], it["h"], 7, it["fill"], None)
        n = len(it["lines"]); lh = it["size"] * 1.3
        y0 = it["y"] + it["h"] / 2 - (n - 1) * lh / 2 + it["size"] * 0.34
        for i, ln in enumerate(it["lines"]):
            ctext(it["x"] + it["w"] / 2, y0 + i * lh, ln, it["size"], True, "#FFFFFF", "middle")
    elif t == "label":
        ctext(it["x"], it["y"], it["text"], it["size"], it["bold"], it["color"], it["anchor"])
    elif t == "edge":
        p, heads = edge_segments(it)
        c.setStrokeColorRGB(*hexrgb(it["color"])); c.setLineWidth(it["w"])
        c.setDash(6, 4) if it["dash"] else c.setDash()
        c.setLineCap(0); c.setLineJoin(1)
        path = c.beginPath(); path.moveTo(p[0][0], Y(p[0][1]))
        for q in p[1:]: path.lineTo(q[0], Y(q[1]))
        c.drawPath(path, stroke=1, fill=0); c.setDash()
        c.setFillColorRGB(*hexrgb(it["color"]))
        for a, b in heads:
            poly = arrow_poly(a, b)
            pp = c.beginPath(); pp.moveTo(poly[0][0], Y(poly[0][1]))
            for q in poly[1:]: pp.lineTo(q[0], Y(q[1]))
            pp.close(); c.drawPath(pp, stroke=0, fill=1)
    elif t == "badge":
        c.setFillColorRGB(*hexrgb("#0F172A")); c.circle(it["cx"], Y(it["cy"]), 11, stroke=0, fill=1)
        ctext(it["cx"], it["cy"] + 5.2, it["n"], 14.5, True, "#FFFFFF", "middle")
c.showPage(); c.save()

# ---- SVG
def esc(s): return html.escape(s, quote=True)
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">',
       f'<title>Data Lake Solution Architecture Diagram</title><rect width="{W}" height="{H}" fill="#FFFFFF"/>']
for it in items:
    t = it["t"]
    if t == "box":
        svg.append(f'<rect x="{it["x"]}" y="{it["y"]}" width="{it["w"]}" height="{it["h"]}" rx="10" fill="{it["fill"]}" stroke="{it["stroke"]}" stroke-width="{it["sw"]}"/>')
    elif t == "banner":
        svg.append(f'<rect x="{it["x"]}" y="{it["y"]}" width="{it["w"]}" height="{it["h"]}" rx="8" fill="{it["fill"]}"/>')
        svg.append(f'<text x="{it["x"]+it["w"]/2}" y="{it["y"]+it["h"]/2+it["size"]*0.34}" font-size="{it["size"]}" font-weight="bold" fill="#fff" text-anchor="middle">{esc(it["text"])}</text>')
    elif t == "tile":
        svg.append(f'<g><rect x="{it["x"]}" y="{it["y"]}" width="{it["w"]}" height="{it["h"]}" rx="7" fill="{it["fill"]}" stroke="{it["acc"]}" stroke-width="1.6"/>')
        svg.append(f'<rect x="{it["x"]+1}" y="{it["y"]+1}" width="6" height="{it["h"]-2}" fill="{it["acc"]}"/>')
        ty = it["y"] + 9 + it["tsize"] * 0.95
        svg.append(f'<text x="{it["x"]+14}" y="{ty}" font-size="{it["tsize"]}" font-weight="bold" fill="{INK}">{esc(it["title"])}</text>')
        for i, ln in enumerate(it["lines"]):
            svg.append(f'<text x="{it["x"]+14}" y="{ty+it["tsize"]*0.35+(i+1)*it["dsize"]*1.25}" font-size="{it["dsize"]}" fill="{SUB}">{esc(ln)}</text>')
        svg.append('</g>')
    elif t == "chip":
        svg.append(f'<rect x="{it["x"]}" y="{it["y"]}" width="{it["w"]}" height="{it["h"]}" rx="7" fill="{it["fill"]}"/>')
        n = len(it["lines"]); lh = it["size"] * 1.3
        y0 = it["y"] + it["h"] / 2 - (n - 1) * lh / 2 + it["size"] * 0.34
        for i, ln in enumerate(it["lines"]):
            svg.append(f'<text x="{it["x"]+it["w"]/2}" y="{y0+i*lh}" font-size="{it["size"]}" font-weight="bold" fill="#fff" text-anchor="middle">{esc(ln)}</text>')
    elif t == "label":
        a = {"start": "start", "middle": "middle", "end": "end"}[it["anchor"]]
        svg.append(f'<text x="{it["x"]}" y="{it["y"]}" font-size="{it["size"]}" {"font-weight=\"bold\"" if it["bold"] else ""} fill="{it["color"]}" text-anchor="{a}">{esc(it["text"])}</text>')
    elif t == "edge":
        p, heads = edge_segments(it)
        d = "M " + " L ".join(f"{q[0]:.1f},{q[1]:.1f}" for q in p)
        svg.append(f'<path d="{d}" fill="none" stroke="{it["color"]}" stroke-width="{it["w"]}" {"stroke-dasharray=\"6 4\"" if it["dash"] else ""} stroke-linejoin="round"/>')
        for a, b in heads:
            poly = arrow_poly(a, b)
            svg.append(f'<polygon points="{" ".join(f"{q[0]:.1f},{q[1]:.1f}" for q in poly)}" fill="{it["color"]}"/>')
    elif t == "badge":
        svg.append(f'<circle cx="{it["cx"]}" cy="{it["cy"]}" r="11" fill="#0F172A"/><text x="{it["cx"]}" y="{it["cy"]+5.2}" font-size="14.5" font-weight="bold" fill="#fff" text-anchor="middle">{it["n"]}</text>')
svg.append("</svg>")
open(os.path.join(OUT, "DataLakeSolutionArchitectureDiagram.svg"), "w").write("\n".join(svg))

# ---- draw.io
cells, nid = [], [2]
def newid():
    nid[0] += 1; return f"c{nid[0]}"
def vtx(x, y, w, h, value, style):
    cells.append(f'<mxCell id="{newid()}" value="{esc(value)}" style="{style}" vertex="1" parent="1"><mxGeometry x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" as="geometry"/></mxCell>')
for it in items:
    t = it["t"]
    if t == "box":
        vtx(it["x"], it["y"], it["w"], it["h"], "", f"rounded=1;arcSize=3;fillColor={it['fill']};strokeColor={it['stroke']};strokeWidth={it['sw']};")
    elif t == "banner":
        vtx(it["x"], it["y"], it["w"], it["h"], it["text"], f"rounded=1;arcSize=20;fillColor={it['fill']};strokeColor=none;fontColor=#FFFFFF;fontStyle=1;fontSize={it['size']};fontFamily=Helvetica;")
    elif t == "tile":
        body = f"<b style='font-size:{it['tsize']}px'>{esc(it['title'])}</b>" + "".join(f"<br>{esc(l)}" for l in it["lines"])
        vtx(it["x"], it["y"], it["w"], it["h"], body, f"rounded=1;arcSize=6;html=1;whiteSpace=wrap;align=left;verticalAlign=top;spacingLeft=10;spacingTop=2;fillColor={it['fill']};strokeColor={it['acc']};strokeWidth=1.6;fontColor={SUB};fontSize={it['dsize']};fontFamily=Helvetica;")
    elif t == "chip":
        vtx(it["x"], it["y"], it["w"], it["h"], " ".join(it["lines"]), f"rounded=1;arcSize=8;fillColor={it['fill']};strokeColor=none;fontColor=#FFFFFF;fontStyle=1;fontSize={it['size']};fontFamily=Helvetica;whiteSpace=wrap;html=1;")
    elif t == "label":
        al = {"start": "left", "middle": "center", "end": "right"}[it["anchor"]]
        w_ = stringWidth(it["text"], FB if it["bold"] else F, it["size"]) + 8
        x_ = it["x"] if al == "left" else (it["x"] - w_ / 2 if al == "center" else it["x"] - w_)
        vtx(x_, it["y"] - it["size"], w_, it["size"] * 1.4, it["text"], f"text;html=1;align={al};verticalAlign=middle;fontColor={it['color']};fontSize={it['size']};{'fontStyle=1;' if it['bold'] else ''}fontFamily=Helvetica;")
    elif t == "badge":
        vtx(it["cx"] - 11, it["cy"] - 11, 22, 22, it["n"], "ellipse;fillColor=#0F172A;strokeColor=none;fontColor=#FFFFFF;fontStyle=1;fontSize=13;fontFamily=Helvetica;")
    elif t == "edge":
        pts = it["pts"]
        wp = "".join(f'<mxPoint x="{q[0]:.1f}" y="{q[1]:.1f}"/>' for q in pts[1:-1])
        style = (f"edgeStyle=none;html=1;strokeColor={it['color']};strokeWidth={it['w']};endArrow={'block' if it['end'] else 'none'};endFill=1;"
                 f"startArrow={'block' if it['start'] else 'none'};startFill=1;{'dashed=1;' if it['dash'] else ''}")
        cells.append(f'<mxCell id="{newid()}" style="{style}" edge="1" parent="1"><mxGeometry relative="1" as="geometry">'
                     f'<mxPoint x="{pts[0][0]:.1f}" y="{pts[0][1]:.1f}" as="sourcePoint"/><mxPoint x="{pts[-1][0]:.1f}" y="{pts[-1][1]:.1f}" as="targetPoint"/>'
                     f'{"<Array as=\"points\">" + wp + "</Array>" if wp else ""}</mxGeometry></mxCell>')
dio = (f'<mxfile host="app.diagrams.net"><diagram name="DataLakeArchitecture" id="dl1"><mxGraphModel dx="1600" dy="990" grid="1" gridSize="10" page="1" pageWidth="{W}" pageHeight="{H}">'
       f'<root><mxCell id="0"/><mxCell id="1" parent="0"/>{"".join(cells)}</root></mxGraphModel></diagram></mxfile>')
open(os.path.join(OUT, "DataLakeSolutionArchitectureDiagram.drawio"), "w").write(dio)
print("OK", pdf_path)
