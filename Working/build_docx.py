#!/usr/bin/env python3
"""Fill the official Udacity design template (datalakearchitecturedesign-starter-1.docx)."""
import copy, re, sys, os
import docx
from docx.shared import Pt, Inches, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(ROOT, "source_templates", "datalakearchitecturedesign-starter-1.docx")
DIAGRAM = os.path.join(ROOT, "diagram", "DataLakeSolutionArchitectureDiagram.png")
OUT = os.path.join(ROOT, "..", "Deliverables", "DataLakeArchitectureDesign.docx")
BLUE = RGBColor(0x2F, 0x54, 0x96)
ACCESSED = "14 Nov 2026"

d = docx.Document(TEMPLATE)
body = d.element.body
paras = list(d.paragraphs)

# ------------------------------------------------------------------ tracker tables
def set_cell(cell, text, bold=None):
    p = cell.paragraphs[0]
    for r in p.runs[1:]:
        r._r.getparent().remove(r._r)
    if p.runs:
        p.runs[0].text = text
    else:
        p.add_run(text)

t_change, t_review, t_contacts = d.tables
set_cell(t_change.rows[1].cells[0], "11/14/2026")
set_cell(t_change.rows[1].cells[1], "Suleiman Ojo")
set_cell(t_change.rows[1].cells[2], "1.0")
set_cell(t_change.rows[1].cells[3], "Complete design for CTO and architecture review: requirements, principles, assumptions and risks, architecture, four layer designs, evaluation, references")
set_cell(t_review.rows[1].cells[0], "Udacity Reviewer")
set_cell(t_review.rows[1].cells[1], "Pending review")
set_cell(t_contacts.rows[1].cells[0], "Suleiman Ojo")
set_cell(t_contacts.rows[1].cells[1], "Data Architect (author)")
set_cell(t_contacts.rows[1].cells[3], "see Udacity submission")

for t_ in (t_change, t_review, t_contacts):
    for c_ in t_.rows[0].cells:
        shade_tc = c_._tc.get_or_add_tcPr()
        sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), "2F5496")
        shade_tc.append(sh)
        for p_ in c_.paragraphs:
            for r_ in p_.runs:
                r_.font.bold = True; r_.font.color.rgb = RGBColor(255, 255, 255)

# ------------------------------------------------------------------ cut instructor text
start = next(p for p in paras if p.text.startswith("Note from Instructor"))
cut = False
for el in list(body):
    if el is start._p:
        cut = True
    if cut and el.tag != qn("w:sectPr"):
        body.remove(el)
sect_body = body.find(qn("w:sectPr"))
for pn in sect_body.findall(qn("w:pgNumType")):
    sect_body.remove(pn)
# remove template spacer paragraphs that follow the last tracker table
tail = t_contacts._tbl.getnext()
while tail is not None and tail.tag == qn("w:p") and not "".join(tail.itertext()).strip() and tail.find(".//" + qn("w:br")) is None:
    nxt = tail.getnext(); body.remove(tail); tail = nxt

# ------------------------------------------------------------------ styles
normal = d.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(10.5)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
normal.paragraph_format.space_after = Pt(5)
normal.paragraph_format.line_spacing = 1.08
for hn, sz in (("Heading 1", 16), ("Heading 2", 13)):
    d.styles[hn].font.size = Pt(sz)
    d.styles[hn].font.color.rgb = BLUE
    d.styles[hn].paragraph_format.space_before = Pt(14 if hn == "Heading 1" else 10)
    d.styles[hn].paragraph_format.space_after = Pt(4)
    d.styles[hn].paragraph_format.keep_with_next = True
h3 = d.styles["Heading 3"]
h3.font.name = "Calibri"; h3.font.size = Pt(11); h3.font.bold = True
h3.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)
h3.paragraph_format.space_before = Pt(8); h3.paragraph_format.space_after = Pt(2)
h3.paragraph_format.keep_with_next = True

# ------------------------------------------------------------------ builders (append before final sectPr)
def _add(el):
    sect_body.addprevious(el)
    return el

def runs(p, text, size=None, color=None, italic=False):
    for i, seg in enumerate(re.split(r"\*\*", text)):
        if not seg:
            continue
        r = p.add_run(seg)
        r.bold = (i % 2 == 1) or None
        if size: r.font.size = Pt(size)
        if color: r.font.color.rgb = color
        if italic: r.italic = True

def P(text="", style=None, size=None, align=None, italic=False, after=None, color=None, keep=False):
    p = d.add_paragraph(style=style)
    runs(p, text, size, color, italic)
    if align: p.alignment = align
    if after is not None: p.paragraph_format.space_after = Pt(after)
    if keep: p.paragraph_format.keep_with_next = True
    _add(p._p)
    return p

def H1(t): return P(t, "Heading 1")
def H2(t): return P(t, "Heading 2")
def H3(t): return P(t, "Heading 3")

def BUL(items, size=None):
    for it in items:
        p = d.add_paragraph(style="List Paragraph")
        pf = p.paragraph_format
        pf.left_indent = Inches(0.3); pf.first_line_indent = Inches(-0.2); pf.space_after = Pt(2)
        pf.tab_stops.add_tab_stop(Inches(0.3))
        runs(p, "•\t" + it, size)
        _add(p._p)

def shade(cell, hexfill):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hexfill)
    tcPr.append(sh)

def place(tblPr, els):
    """Insert table-property children in schema order (before tblLook if present)."""
    look = tblPr.find(qn("w:tblLook"))
    for el in els:
        if look is not None:
            look.addprevious(el)
        else:
            tblPr.append(el)

def TABLE(headers, rows, widths, size=9, header_fill="2F5496", zebra=True):
    t = d.add_table(rows=1 + len(rows), cols=len(headers))
    tblPr = t._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}"); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:color"), "A6A6A6")
        b.append(e)
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed")
    cm = OxmlElement("w:tblCellMar")
    for side, w in (("top", 40), ("left", 80), ("bottom", 40), ("right", 80)):
        e = OxmlElement(f"w:{side}"); e.set(qn("w:w"), str(w)); e.set(qn("w:type"), "dxa"); cm.append(e)
    place(tblPr, [b, lay, cm])
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.paragraphs[0].paragraph_format.space_after = Pt(0)
        r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(size); r.font.color.rgb = RGBColor(255, 255, 255)
        shade(c, header_fill)
    trPr = t.rows[0]._tr.get_or_add_trPr(); th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); trPr.append(th)
    for ri, row in enumerate(rows, 1):
        cs = t.rows[ri]
        trPr = cs._tr.get_or_add_trPr(); cs_ = OxmlElement("w:cantSplit"); cs_.set(qn("w:val"), "true"); trPr.append(cs_)
        for ci, val in enumerate(row):
            c = cs.cells[ci]
            lines = val.split("\n")
            for li, ln in enumerate(lines):
                p = c.paragraphs[0] if li == 0 else c.add_paragraph()
                p.paragraph_format.space_after = Pt(1)
                p.paragraph_format.line_spacing = 1.0
                runs(p, ln, size)
            if zebra and ri % 2 == 0:
                shade(c, "F2F6FC")
    for row in t.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Inches(w)
    _add(t._tbl)
    sp = d.add_paragraph(); sp.paragraph_format.space_after = Pt(2); sp.paragraph_format.line_spacing = 0.6
    _add(sp._p)
    return t

def NOTE(text):
    t = d.add_table(rows=1, cols=1)
    c = t.rows[0].cells[0]
    shade(c, "FFF8E1")
    tblPr = t._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right"):
        e = OxmlElement(f"w:{edge}"); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "6"); e.set(qn("w:color"), "E0A800"); b.append(e)
    place(tblPr, [b])
    c.width = Inches(6.5)
    p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(1)
    runs(p, text, 9.5)
    _add(t._tbl)
    sp = d.add_paragraph(); sp.paragraph_format.space_after = Pt(2); sp.paragraph_format.line_spacing = 0.6
    _add(sp._p)


def section_break(landscape):
    """Insert a paragraph carrying a sectPr that CLOSES the section built so far."""
    sp = copy.deepcopy(sect_body)
    for ch in list(sp):
        if ch.tag in (qn("w:headerReference"), qn("w:footerReference")):
            continue
    pg = sp.find(qn("w:pgSz"))
    mar = sp.find(qn("w:pgMar"))
    if landscape:
        pg.set(qn("w:w"), "15840"); pg.set(qn("w:h"), "12240"); pg.set(qn("w:orient"), "landscape")
        for k in ("left", "right"): mar.set(qn(f"w:{k}"), "720")
        for k in ("top", "bottom"): mar.set(qn(f"w:{k}"), "720")
    p = OxmlElement("w:p"); pPr = OxmlElement("w:pPr"); pPr.append(sp); p.append(pPr)
    _add(p)

def FOOTER():
    s = d.sections[-1]
    f = s.footer
    f.is_linked_to_previous = False
    p = f.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Medical Data Processing Company | Enterprise Data Lake Architecture Design v1.0 | Page ")
    r.font.size = Pt(8.5); r.font.color.rgb = RGBColor(0x59, 0x59, 0x59)
    r2 = p.add_run()
    for typ, txt in (("begin", None), (None, "PAGE"), ("end", None)):
        if typ:
            fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), typ); r2._r.append(fc)
        else:
            it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = txt; r2._r.append(it)
    r2.font.size = Pt(8.5); r2.font.color.rgb = RGBColor(0x59, 0x59, 0x59)

FOOTER()

# ================================================================== CONTENT
h_purpose = H1("1. Purpose"); h_purpose.paragraph_format.page_break_before = True
P("This document proposes an open-source enterprise data lake that replaces the company’s single-node, nightly-batch SQL Server pipeline as the place where electronic medical record (EMR) data from about 8,000 facilities is ingested, stored, processed and served. "
  "The company needs it because a data surge during the nightly ETL crashed the only database server and left customers without service for several hours, and the current design can neither scale, recover quickly, nor process files as they arrive. "
  "The design separates storage, compute and metadata so each can grow and fail independently, and it keeps every original file so data can be reprocessed, audited and traced. "
  "A small operational serving path keeps facility bed-availability views fresh without competing with large analytic queries. "
  "The document is an architecture proposal, not an implementation of a production healthcare platform. "
  "Its readers are enterprise architects, software engineers and technical directors.")
H3("Target audience")
P("Enterprise architects, software and data engineers, security architects and technical directors who will review, challenge and eventually build the platform; the CTO is the decision owner.")
H3("In scope")
BUL(["Ingestion of facility ZIP files (CSV, TXT, XML), customer APIs, database change data capture (CDC) and, as a proposed adapter, HL7 v2 / FHIR feeds",
     "Storage design: object store, open table and file formats, zones, tiers, retention, growth plan, backup and disaster recovery",
     "Batch and near-real-time processing, data quality, orchestration and ad-hoc SQL access",
     "Serving design for dashboards, compliance reports, bed-availability views, ML datasets and BI tools",
     "Metadata, lineage, access control, encryption, audit and monitoring as cross-cutting capabilities",
     "A phased migration approach from the current SQL Server environment, with validation gates"])
H3("Out of scope")
BUL(["Building or operating the platform, detailed hardware sizing, procurement and budget (a proof of concept follows approval)",
     "Redesign of the customer web portal user interface and application servers beyond the data access they need",
     "Changes to facilities’ own EMR systems or their clinical workflows",
     "Formal legal determination of HIPAA, HITECH and state-law obligations (requires the company’s compliance counsel)",
     "Selection of the hosting provider or data center; the design targets portable Kubernetes on any infrastructure",
     "Development of machine-learning models (only the data access and platform to support them)"])

# ------------------------------------------------------------------ 2 requirements
H1("2. Requirements")
H2("2.1 Summary of the problem")
P("Medical Data Processing Company (San Francisco, founded 2007) turns EMR data from about 8,000 facilities (urgent care, hospitals, nursing homes, emergency rooms, critical care units) run by roughly 1,100 customers into insight for regulatory compliance, patient health metrics, admissions and discharges, and bed availability. "
  "Since 2008 the platform has been a monolithic three-tier application on proprietary SQL Server. Over the last three years data volume grew faster than the infrastructure: indexes were added and the single server was upgraded to its maximum CPU, memory and storage, with no meaningful gain. "
  "Last week a surge during the nightly ETL crashed the database server and took the whole system offline for hours. Backups are nightly, and restoring one takes hours, so the SQL Server is a single point of failure for all customer data.")
P("**Why the failure happened (analysis).** Ingestion, transformation, indexing, reporting and portal queries all depend on one master database and one stage database. More than 70 custom ETL jobs run in a single nightly window, one script per file type although they perform similar transformations, so a surge hits every dependency at once and nothing buffers it. Analytics is served from nightly copies on separate servers, which creates duplicated data, version confusion and silos.")
TABLE(["Failure mode today", "Root cause", "How the data lake design responds"],
      [["Nightly ETL surge crashed the server", "Single node does load, transform, index and serve; no buffer; all work in one window", "Durable buffer (Kafka) and back-pressure (NiFi) absorb surges; processing scales out on separate compute; work runs continuously instead of in one nightly burst"],
       ["Hours offline, slow restore", "Nightly backups restored to a new DB; no replica; no tested recovery", "Replicated object store, second-site copy, immutable raw files and tested restore drills; no single database to restore"],
       ["Slow queries and reports", "Indexes and hardware maxed out; analytics competes with ETL", "Columnar Parquet in Iceberg tables, distributed SQL (Trino) on separate compute; operational views served from a small dedicated store"],
       ["Data duplication and silos", "Nightly exports to separate analytics servers; no catalog", "One copy in the lake serves many use cases; catalog and lineage make datasets discoverable"],
       ["Hundreds of custom scripts", "One SSIS script per file type", "Metadata-driven pipelines: a generic job parameterized by source configuration"],
       ["Only nightly processing", "Compute limits of one server", "Files processed as they arrive; streaming path for near-real-time views"]],
      [1.55, 2.0, 2.95])
H2("2.2 Existing technical environment (confirmed from the company profile)")
TABLE(["Item", "Current state"],
      [["Database tier", "1 master SQL Server and 1 stage SQL Server; 64 vCPU, 512 GB RAM, 12 TB disk about 70% full (about 8.4 TB)"],
       ["ETL", "70+ jobs (SSIS and scripts) managing 100+ tables; run nightly; purge of stage data after load"],
       ["Ingestion servers", "3 smaller servers: company-hosted FTP server, data and API extract agents; customers push files or the company pulls from customer FTP or API"],
       ["Application tier", "Web and application servers (16 vCPU, 32 GB RAM each) calling APIs that query the master database; stored procedures and indexes for reports"],
       ["Backup / recovery", "Nightly database backups; restore to a new database takes hours; no rapid recovery plan"]],
      [1.6, 4.9])
H2("2.3 Current data volume (confirmed) and derived rates")
TABLE(["Metric", "Value", "Note"],
      [["Facilities", "about 8,000", "Confirmed"],
       ["ZIP files per day / per hour", "about 77,000 / 3,500", "Confirmed averages; 99% between 20 KB and 1.5 MB, edge cases up to 40 MB"],
       ["Data files per day / per hour", "about 15,000,000 / 700,000", "Confirmed averages; ZIPs unzip to CSV, TXT or XML; XML ZIPs hold 20-300 one-record files"],
       ["Growth", "15-20% per year", "Confirmed range; this design plans for 20%"],
       ["Derived: records per second", "about 174 per second on average (15 M / 86,400)", "Derived arithmetic, not a measured peak"],
       ["Derived: daily compressed intake ceiling", "at most about 115 GB per day (77,000 x 1.5 MB)", "Derived upper bound; true average is unknown and probably lower"]],
      [2.1, 2.1, 2.3])
P("Two engineering consequences follow. First, the workload is **many small files** (15 million records a day), not a few huge ones, so the design must batch records into larger Parquet files and compact them regularly, otherwise table metadata and query planning degrade. Second, the average rate (about 1 ZIP per second) is modest; the danger is **burstiness and single-node coupling**, which a buffered, scale-out design addresses directly.")
H2("2.4 Business requirements")
BUL(["Improve uptime of the overall system", "Reduce latency of SQL queries and reports", "Be reliable and fault tolerant",
     "Scale as data volume and velocity increase", "Improve business agility and speed of innovation through automation and the ability to experiment with new frameworks",
     "Embrace open-source tools and avoid proprietary solutions that create vendor lock-in",
     "Metadata-driven design: common scripts process different incoming data sets instead of one custom script per source",
     "Store all enterprise data centrally and make it easy to access"])
H2("2.5 Technical requirements and where the design answers them")
TABLE(["Technical requirement (company profile)", "Design answer", "Section"],
      [["Process incoming files on the fly, not nightly", "NiFi + Kafka + Flink process each file and record on arrival", "6.1, 6.3"],
       ["Separate metadata, data and compute", "Ceph (data), Iceberg + Polaris + OpenMetadata (metadata), Flink/Spark/Trino on Kubernetes (compute)", "6.2, 6.3"],
       ["Unlimited historical data", "Immutable raw zone plus tiered, growing object store; policy-based retention", "6.2"],
       ["Scale processing speed with volume", "Kafka partitions, Flink parallelism, Spark executors and Trino workers scale horizontally", "6.1, 6.3"],
       ["Survive individual node failures without downtime", "Replicated Kafka, replicated or erasure-coded Ceph, checkpointed Flink, HA PostgreSQL", "6.1-6.4"],
       ["CDC and UPSERT on some tables", "Debezium CDC into Kafka; Flink upserts and Spark MERGE into Iceberg v2 tables", "6.1, 6.3"],
       ["Many use cases from one dataset without moving data", "Curated Iceberg tables read in place by Trino, Spark, Flink, Jupyter", "6.2, 6.4"],
       ["Integrate with ML frameworks (e.g. TensorFlow)", "JupyterHub with TensorFlow/PyTorch reading de-identified Iceberg data via Spark or PyIceberg", "6.4"],
       ["Dashboards with Power BI, Tableau or MicroStrategy", "These are customer-chosen consumers connecting over Trino JDBC/ODBC; Superset is the bundled open-source option", "6.4"],
       ["Daily, weekly, nightly reports by script or SQL", "Airflow-scheduled SQL on curated tables, delivered by Superset or file export", "6.3, 6.4"],
       ["Ad-hoc interactive SQL", "Trino over Iceberg with resource groups and row/column policy", "6.3, 6.4"]],
      [2.3, 3.5, 0.7])
H2("2.6 Where these requirements come from")
P("The facts above are taken from the company profile and problem statement supplied with the assignment (companyprofile-problemstatement-3.docx); that document is treated as authoritative. Anything not in it (HL7/FHIR feeds, latency targets, recovery objectives, retention periods, hosting, budget) is labeled below as an assumption or a proposed target and needs stakeholder confirmation.")

# ------------------------------------------------------------------ 3 principles
H1("3. Data Lake Architecture design principles")
P("Three principles guide every later choice. Each is stated, justified against the company’s business and technical requirements, and tied to a concrete mechanism and its trade-off.")
H3("Principle 1: Decouple what changes at different speeds (durable ingestion, separate storage, compute and metadata)")
BUL(["**Why (business):** the outage cost customers hours of service; one failing component must no longer stop everything. Customers grow unevenly, so capacity must be added where needed.",
     "**Why (technical):** the profile requires separating metadata, data and compute, surviving node failures without downtime, and scaling processing with volume.",
     "**How:** NiFi and Kafka decouple arrival from processing; Ceph holds data independently of any engine; Flink, Spark and Trino scale as separate compute pools; Iceberg and the catalog hold table metadata outside the engines.",
     "**Trade-off:** more moving parts and network hops than one database; mitigated by Kubernetes operators, monitoring and a staged rollout."])
H3("Principle 2: Open, portable and metadata-driven by default")
BUL(["**Why (business):** the company explicitly wants no vendor lock-in and faster experimentation; custom per-file-type scripts slow every change.",
     "**Why (technical):** open formats (Parquet, Iceberg, Avro), the S3 API and standard SQL let any compliant engine read the same data; one generic job driven by source configuration replaces 70+ bespoke ETL jobs.",
     "**How:** every component is open source; hosting is abstracted behind Kubernetes and the S3 API; source definitions (parser, schema, validation rules, target table) live in versioned configuration and the schema registry.",
     "**Trade-off:** the company owns operations; mitigated by optional third-party support contracts for open-source components, which preserve open interfaces."])
H3("Principle 3: Secure, governed and recoverable by design")
BUL(["**Why (business):** the data is protected health information (PHI) for 8,000 facilities; a breach or failed restore is a business and regulatory event.",
     "**Why (technical):** least-privilege access, encryption, audit and tested backup are architecture-level properties that are costly to retrofit; immutable raw data plus lineage lets any report be reproduced and any error replayed.",
     "**How:** raw files are write-once; Keycloak and policy rules enforce facility-level and column-level access; keys and secrets sit in a dedicated manager; every access and pipeline run is logged; restores are drilled and timed.",
     "**Trade-off:** governance adds engineering effort and some query overhead; these controls support, but do not by themselves establish, HIPAA compliance (see Section 6.2.7)."])

# ------------------------------------------------------------------ 4 assumptions
H1("4. Assumptions and risks")
H2("4.1 Assumptions and their effect on the design")
TABLE(["#", "Assumption (labeled as such)", "Effect on the design", "How to validate"],
      [["A1", "The company acts as a HIPAA business associate for its customers and handles PHI; BAAs are in place.", "Drives encryption, audit, minimum-necessary access and de-identification for ML.", "Compliance counsel confirmation; review customer contracts."],
       ["A2", "Source formats stay CSV, TXT and XML in ZIPs; HL7 v2 and FHIR feeds are not confirmed in the profile and are a proposed adapter path.", "Core parsers are CSV/TXT/XML; HL7/FHIR handled by the same NiFi file/API paths and mapped to the same standardized schemas.", "Sample feeds from pilot facilities in Phase 1."],
       ["A3", "Facilities send each ZIP at least once; duplicates, late and out-of-order records occur.", "Idempotent writes with a dedupe key (facility, source record id, content hash), event-time processing, late-data table.", "Replay the same day twice in the proof of concept and compare."],
       ["A4", "Near-real-time means seconds to a few minutes, not sub-second; facilities’ own batching limits true freshness.", "Flink checkpoint and Iceberg commit cadence set to about a minute; operational store updated in seconds.", "Confirm with product owners which views need which freshness."],
       ["A5", "Retention is governed by customer contracts and state law, not by HIPAA documentation rules (six years applies to Security Rule documentation, 45 CFR 164.316).", "Raw data kept indefinitely by default; policy tags per dataset enable deletion or legal hold.", "Legal review of retention classes per data type."],
       ["A6", "Facilities that allow CDC permit read access to a replica or log and accept the load.", "CDC is optional per facility; file paths remain the default.", "Pilot with two facilities that run databases."],
       ["A7", "A platform team (SRE, data engineers, security) will exist; Kubernetes on company-controlled infrastructure.", "Operators and automation chosen to reduce manual work; commercial support remains an option.", "Skills assessment and staffing plan before Phase 1."],
       ["A8", "The 8.4 TB SQL Server size is the logical starting point; the lake footprint also holds raw ZIPs and curated copies.", "Capacity model uses a multiplier (illustrative) and is re-baselined after the backfill.", "Measure actual Parquet and raw sizes in the pilot."]],
      [0.35, 2.15, 2.2, 1.8], size=8.5)
H2("4.2 Confirmed facts versus proposed targets")
NOTE("All numbers in the right-hand column are **proposed service-level objectives (SLOs) and assumptions**. They must be confirmed by product, security and finance stakeholders and then verified by load and recovery tests; they are not facts about the company.")
TABLE(["Confirmed (company profile)", "Proposed targets, assumptions requiring stakeholder confirmation"],
      [["About 8,000 facilities; 8.4 TB in SQL Server; 12 TB disk\n77,000 ZIPs/day; 15 M files/day\nGrowth 15-20% per year\nNightly-only processing; several-hour outage; restore takes hours",
        "File to queryable in curated tables: 95th percentile within 5 minutes\nBed-availability view freshness: 95th percentile within 60 seconds of event arrival\nIngestion availability: 99.9% per month (about 43 minutes of downtime a month)\nBurst headroom: design for 10 times the average hourly rate\nRPO: 15 minutes for streams, 1 hour for batch; RTO: no outage for single-node failure, 4 hours for loss of the primary site\nRetention: raw indefinite; Iceberg snapshots 30 days"]],
      [3.0, 3.5])
H2("4.3 Risks, mitigation, owner and validation")
TABLE(["Risk (current / future)", "Impact and likelihood", "Mitigation", "Owner (role)", "Validation"],
      [["R1 Data quality and clinical semantics: inconsistent code sets, units, identifiers across facilities (future)", "High / High", "Per-source validation rules, terminology mapping tables, quarantine with reasons, steward ownership in catalog", "Data steward, clinical informatics lead", "Quality dashboards; sampled clinical review per source type"],
       ["R2 PHI exposure or over-broad access (current and future)", "Very high / Medium", "Facility row filters, column masks, SSO and MFA, encryption, audit review, de-identification pipeline, break-glass process", "Security architect", "Access reviews, penetration test, policy unit tests"],
       ["R3 Migration parity: results differ from SQL Server (future)", "High / Medium", "Shadow run, record counts and checksums per partition, reconciliation reports, no cut-over without sign-off", "Migration lead", "Parity gate in Phase 1 and 2 (Section 7)"],
       ["R4 Platform availability and operational complexity: many components (future)", "High / Medium", "Kubernetes operators, runbooks, SLO monitoring, game days, start with fewer components, optional vendor support", "Platform/SRE lead", "Chaos tests: kill broker, node, pod; measure impact"],
       ["R5 Streaming delay and backlog during surges (current)", "Medium / Medium", "Kafka retention, consumer-lag alerts, autoscaling, back-pressure thresholds, priority for operational topics", "Streaming engineer", "Load test at 10x average rate"],
       ["R6 Small-file explosion degrades query performance (future)", "Medium / High", "Batch writes per checkpoint, scheduled compaction, snapshot expiry, partition design", "Data engineer", "Files-per-partition and planning-time metrics"],
       ["R7 Capacity and cost growth at 20% a year (future)", "Medium / High", "Capacity model, 60% utilization trigger to add nodes, tiering to erasure-coded pools", "Platform/SRE lead, finance", "Quarterly capacity review"],
       ["R8 Disaster recovery untested or too slow (current)", "Very high / Medium", "Second-site replication, immutable raw, timed restore drills documented against RPO/RTO", "Platform/SRE lead", "Quarterly drill report"],
       ["R9 Skills gap and key-person dependency (future)", "Medium / High", "Training, pairing, documentation, commercial support option", "CTO / engineering managers", "Skills matrix; on-call readiness review"],
       ["R10 Open-source license or project-direction change (future)", "Medium / Low", "Open formats and S3 API keep exits open; prefer ASF/CNCF/Linux Foundation projects; review licenses yearly", "Architecture board", "Annual license review"],
       ["R11 Facility feed schema drift (current)", "Medium / High", "Schema registry with compatibility checks, versioned parsers, quarantine on mismatch", "Data engineer", "Contract tests per source"]],
      [1.6, 0.8, 2.0, 1.0, 1.1], size=8)

# ------------------------------------------------------------------ 5 architecture (landscape)
section_break(landscape=False)   # close the portrait section built so far
H1("5. Data Lake Architecture for Medical Data Processing Company")
P("The diagram below is the same file as the stand-alone deliverable DataLakeSolutionArchitectureDiagram.PDF; it is vector-based in the PDF and can be zoomed. Numbered badges map to the flow table that follows.", size=9.5, after=3)
pic = d.add_paragraph(); pic.alignment = WD_ALIGN_PARAGRAPH.CENTER; pic.paragraph_format.space_after = Pt(0)
pic.add_run().add_picture(DIAGRAM, width=Inches(9.3))
_add(pic._p)
section_break(landscape=True)    # close the landscape section

H2("5.1 How to read the diagram")
P("Data flows left to right through the four layers: **Ingestion** (NiFi, Kafka with Kafka Connect and Debezium), **Storage** (Ceph object store holding Iceberg tables in Parquet, split into raw, quarantine, standardized and curated zones), **Processing** (Flink for streams, Spark for batch, Airflow for orchestration, Great Expectations for quality) and **Serving** (Trino, Superset, PostgreSQL with an API, JupyterHub). Three horizontal bands (metadata, security, operations) apply to every layer. Orange lines are the streaming path, blue lines the batch and file path, teal lines read and query access, grey dashes control and metadata links and red dashes failure handling.")
TABLE(["#", "Flow", "Format / interface", "What it provides"],
      [["1", "Facility files and APIs to NiFi", "ZIP of CSV/TXT/XML over SFTP/FTP; REST JSON; HL7 v2 / FHIR (proposed)", "On-the-fly intake instead of nightly pull; same path for backfill exports"],
       ["2", "Facility database changes to Kafka", "CDC log events via Debezium on Kafka Connect, Avro/JSON", "Row-level change capture without polling the source"],
       ["3", "NiFi to RAW (and to QUARANTINE)", "S3 PUT of the original ZIP plus manifest", "Immutable original; invalid files isolated with a reason"],
       ["4", "NiFi to Kafka", "Validated records, Avro/JSON with schema id, keyed by facility", "Durable buffer; replay by offset"],
       ["5", "Kafka to Flink (stream path)", "Kafka consumer protocol", "Seconds-level processing; does not wait for file landing or nightly jobs"],
       ["6", "Flink to lake tables", "Iceberg commit of Parquet files over S3 API", "Standardized and curated tables, deduplicated and upserted"],
       ["7", "Flink to PostgreSQL", "JDBC upsert", "Live bed and encounter state for the portal"],
       ["8", "Spark and quality checks to lake", "Iceberg read/write, MERGE INTO", "Backfill, reprocessing, compaction, ML features, rule-based quarantine"],
       ["9", "Lake to Trino", "Iceberg scans over S3 API (read-only)", "One copy of data serves interactive and ad-hoc SQL"],
       ["10", "Serving to consumers", "HTTPS/REST, JDBC/ODBC, notebooks", "Dashboards, reports, BI tools, ML"]],
      [0.3, 1.8, 2.3, 2.1], size=8.5)
H2("5.2 Two synthetic scenarios (no real patient data)")
P("**Scenario A: near-real-time encounter update.** A synthetic facility (id F-0042) sends a FHIR Encounter resource whose status changes from in-progress to discharged and a Location resource whose bed operational status changes to cleaning. NiFi validates the JSON against the registered schema, writes the original bytes to RAW, and publishes two records keyed by facility to Kafka. Flink checks the dedupe key, assigns event time, upserts the standardized encounter and bed tables in Iceberg, and upserts the current bed state into PostgreSQL. The portal API reads PostgreSQL, so the bed shows as available in seconds, while the complete history stays queryable in Iceberg.", size=10)
P("**Scenario B: nightly batch file.** A synthetic nursing home (id F-0107) drops a ZIP with 250 CSV records at 02:10. NiFi records the checksum and manifest, lands the ZIP in RAW, finds three rows with a malformed discharge date and routes those rows with a reason code to QUARANTINE while the other 247 continue. Flink writes them to the standardized zone; Airflow’s morning job has Spark build the daily capacity mart in the curated zone; a compliance report reads that mart through Trino. When the facility sends a corrected file the quarantined rows are replayed and the mart is rebuilt for that day from RAW.", size=10)

# ------------------------------------------------------------------ 6 design considerations
H1("6. Design considerations and rationale")
# ---------------------------------------------------------------- 6.1 ingestion
H2("6.1 Ingestion layer")
H3("6.1.1 Plan for ingesting each type of data and source")
TABLE(["Source / data type", "Examples", "Mechanism and tool", "Landing and validation"],
      [["Structured, delimited (facility file drops)", "CSV, TXT inside gzip ZIP (password protected)", "Company SFTP drop and NiFi ListSFTP/FetchSFTP from customer servers; UnpackContent for ZIP", "Original ZIP to RAW; per-source parser; rows to Kafka"],
       ["Semi-structured", "XML (20-300 one-record files per ZIP), JSON", "NiFi record readers with schema from Apicurio Registry", "XML well-formedness and schema check; quarantine on failure"],
       ["APIs", "Customer REST endpoints, FHIR REST (proposed)", "NiFi InvokeHTTP with scheduled, paged pulls and rate limits", "Response stored in RAW, then parsed"],
       ["Standard clinical messages (proposed)", "HL7 v2 messages, FHIR Encounter, Location, Patient", "NiFi ExtractHL7Attributes and RouteHL7; FHIR JSON as records", "Mapped to the same standardized schemas as CSV/XML feeds"],
       ["Databases (where permitted)", "Facility or partner databases", "Debezium on Kafka Connect, log-based CDC", "Change events with before/after images to Kafka topics"],
       ["Unstructured (if present)", "Scanned reports, PDFs, images", "Same file path; stored as objects with metadata only", "Checksum, size, type; no parsing in v1"],
       ["Legacy history", "8.4 TB in SQL Server", "One-time export to files or Spark JDBC read (Section 7)", "Lands in RAW or directly standardized after validation"]],
      [1.3, 1.5, 2.0, 1.7], size=8.5)
P("**Pipeline steps.** (1) NiFi receives or pulls the file and retrieves any ZIP password from the secrets manager instead of storing it in a flow. (2) It computes a checksum, writes a manifest and puts the original ZIP in the RAW bucket **before** transforming anything, so no input can be lost. (3) It unzips and validates format, size and schema version. (4) Valid records are published to Kafka topics, one per record type, keyed by facility id so each facility’s events stay ordered and processing parallelises across facilities. (5) Invalid files or rows go to QUARANTINE and a dead-letter topic with a reason code. NiFi’s UnpackContent handling of encrypted ZIPs must be proven in the proof of concept; the fallback is a small decryption step in a script processor or a Spark task.")
P("**Metadata-driven design.** A source registry (PostgreSQL, versioned in Git) holds, for each source type, the parser, schema id, validation rules, dedupe key and target table. Adding a new file type means adding configuration and a schema, not writing a new ETL script, which answers the profile’s requirement to replace per-source scripts.")
H3("6.1.2 Tools selected and why")
TABLE(["Tool", "Role", "Why it fits this company"],
      [["Apache NiFi", "Data flow engine for file, API and message intake", "Ready-made SFTP/FTP, HTTP, ZIP, Kafka and HL7 processors; visual flows; back pressure on queues; data provenance for every file; clusters to scale out. Matches the file-drop and API patterns in the profile."],
       ["Apache Kafka", "Durable, replayable event log", "Replicated log (replication factor 3, min in-sync replicas 2 recommended by the docs) absorbs bursts; consumers replay by offset; decouples intake from processing."],
       ["Kafka Connect + Debezium", "CDC from databases into Kafka", "Apache-licensed connectors for PostgreSQL, MySQL, SQL Server and Oracle sources; avoids polling queries against facility systems."],
       ["Apicurio Registry", "Schema registry", "Apache 2.0; stores Avro/JSON schemas with compatibility rules and offers a Confluent-compatible API; supports schema evolution without breaking consumers."]],
      [1.4, 1.8, 3.3], size=8.5)
H3("6.1.3 Scaling, throughput and replay")
BUL(["**Headroom.** Average load is about 3,500 ZIPs and 700,000 files per hour. The proposed design target is 10 times that (35,000 ZIPs and about 7 million records per hour, roughly 1,900 records per second), well within a small Kafka cluster; the target is an assumption to be load-tested.",
     "**Scale-out.** NiFi adds nodes and uses load-balanced connections; Kafka adds brokers and partitions (start with 24-48 partitions on high-volume topics, keyed by facility); consumers scale up to the partition count.",
     "**Back pressure.** NiFi queue thresholds on object count and size stop upstream pulls when downstream is slow, so memory is protected and Kafka and RAW remain the buffers.",
     "**Replay, short window.** Reset consumer-group offsets within Kafka retention (default seven days; proposed 7-14 days).",
     "**Replay, long window.** Re-publish from RAW using a Spark or NiFi replay job, because original ZIPs are kept indefinitely. Writes are idempotent (dedupe key), so replays are safe.",
     "**Error handling.** Poison messages go to a dead-letter topic; invalid files stay in QUARANTINE with a reason code until fixed, then are re-queued. Alerts fire on quarantine rate, consumer lag and NiFi queue depth."])
H3("6.1.4 Tools considered but not selected")
TABLE(["Tool", "Where it is strong", "Why not selected here", "Where third-party help could still apply"],
      [["Apache Sqoop", "Bulk database-to-Hadoop transfer", "Retired by the Apache project and tied to Hadoop; no streaming or CDC; replaced by Debezium for changes and Spark JDBC for one-time backfill", "None; avoid"],
       ["Apache Flume", "Log and event collection into HDFS", "Limited routing, validation and provenance for file and API intake; the NiFi model is a better fit for varied healthcare feeds", "Not needed"],
       ["Apache Pulsar", "Multi-tenant messaging with tiered storage", "Capable alternative, but adds BookKeeper and a smaller connector and CDC ecosystem for our team; no decisive benefit at about 200 records per second average", "Commercial support if multi-tenancy needs grow"],
       ["RabbitMQ", "Task queues and routing", "Queue semantics with deletion on consume; no long retention and offset replay needed for reprocessing", "Could carry small control messages only"],
       ["Airbyte / Singer taps", "SaaS and database connectors", "Aimed at connector-based ELT, not file-drop validation with back pressure; license mix of components must be reviewed against the open-source rule", "Possible for future SaaS sources after license review"],
       ["Custom scripts or Apache Camel routes", "Flexible integration code", "Recreates the 70+ hand-written scripts the company wants to retire; no built-in provenance", "Integrators could build NiFi flows"],
       ["Cloud-managed streaming and ETL services (e.g. AWS Kinesis/Glue, Azure Event Hubs/Data Factory, GCP Pub/Sub)", "Managed operation", "Excluded by the vendor-lock-in requirement; proprietary APIs and formats", "Could host the same open-source stack on plain virtual machines"]],
      [1.3, 1.3, 2.7, 1.2], size=8)

# ---------------------------------------------------------------- 6.2 storage
H2("6.2 Storage layer")
H3("6.2.1 Storing a vast amount of data")
P("Ceph provides a distributed object store; its RADOS Gateway (RGW) exposes an S3-compatible API, which the Iceberg-based engines use. Data is spread over many nodes, so capacity and throughput grow by adding nodes, and the design avoids a single node or single disk as a point of failure. Storage is separate from compute: Flink, Spark and Trino read the same objects without owning them.")
TABLE(["Zone (bucket prefix)", "Content", "Format", "Notes"],
      [["RAW (lake-raw/)", "Original ZIPs, API responses and manifests, exactly as received", "ZIP / JSON / XML", "Write-once (object lock and versioning); prefix by ingest_date and facility_id; source of truth for replay"],
       ["QUARANTINE (lake-quarantine/)", "Files or rows that failed validation plus reason code", "Original bytes + JSON sidecar", "Reviewed by data stewards; replayed after fixes"],
       ["STANDARDIZED (Iceberg)", "Validated, deduplicated, one schema per record type (encounter, admission, bed status, observation...)", "Iceberg v2 tables over Parquet", "Hidden partitioning by day of event time and a bucket of facility id to keep partition counts bounded with 8,000 facilities"],
       ["CURATED (Iceberg)", "Marts: bed capacity, admissions and discharges, compliance datasets, de-identified research sets", "Iceberg over Parquet", "Built by Spark/Flink; the only zone most consumers can read"],
       ["Audit and logs (object-locked bucket)", "Access and pipeline audit records", "JSON / Parquet", "Append-only; queryable by Trino for investigations"]],
      [1.5, 2.1, 1.2, 1.7], size=8.5)
H3("6.2.2 Planning for 20% year-over-year growth")
P("Planning formula: **capacity_y = capacity_0 * (1.20 ** y)**, where y is years from today. The baseline below is **illustrative**: 8.4 TB is the confirmed SQL Server data size, used as the logical starting point; the true lake footprint (raw ZIPs plus Parquet) is unknown until measured. Raw disk is computed as logical capacity x multiplier f x erasure-coding overhead (1.5 for 4+2) / target utilization (0.70).", keep=True)
base = 8.4
rows = []
for y in range(0, 6):
    cap = base * 1.2 ** y
    rows.append([str(y), f"{cap:.1f}", f"{cap*1.5/0.70:.1f}", f"{cap*2*1.5/0.70:.1f}"])
TABLE(["Year y", "Logical TB: 8.4 x 1.2^y", "Raw disk TB, f=1 (illustrative)", "Raw disk TB, f=2: raw + curated copies (illustrative)"],
      rows, [0.8, 1.7, 1.9, 2.1], size=9)
BUL(["**How growth is absorbed.** Add storage nodes to the Ceph cluster; data rebalances automatically. No schema, table or engine changes are needed because Iceberg tables are partitioned by event day and a facility bucket.",
     "**Triggers.** Start the procurement process at 60% raw utilization (proposed); never plan above about 70-75% so recovery after a node loss still has space.",
     "**Control of growth.** Parquet with a compression codec, compaction of small files, snapshot expiry (proposed 30 days, above Trino’s documented seven-day minimum), orphan-file cleanup, and moving aged partitions to the erasure-coded tier."])
H3("6.2.3 Data formats and why")
TABLE(["Format", "Used for", "Reason"],
      [["Original ZIP / XML / CSV", "RAW zone", "Evidence and replay fidelity; never altered"],
       ["Apache Avro (or JSON with schema)", "Kafka messages", "Compact row format with explicit, evolvable schemas validated through the registry"],
       ["Apache Parquet", "Standardized and curated data files", "Columnar, compressed, supports predicate and column pruning; readable by Spark, Flink, Trino and Python; fits the analytic queries that are slow today"],
       ["Apache Iceberg (table format v2)", "Table layer over Parquet", "Atomic commits, snapshots and time travel for audit and rollback, schema and partition evolution, row-level deletes and MERGE for CDC and UPSERT, engine-neutral REST catalog"],
       ["ORC, Delta Lake, Hudi (not chosen)", "-", "See Section 6.2.8"]],
      [1.9, 1.8, 2.8], size=8.5)
H3("6.2.4 Storage tiers, retention and archival (hot versus cold)")
TABLE(["Tier", "Medium and protection", "Typical content", "Policy (proposed)"],
      [["Hot", "NVMe/SSD pool, 3 replicas", "Recent standardized and curated partitions; catalog and Iceberg metadata", "Last 90 days of event time; fast interactive queries"],
       ["Warm", "HDD pool, erasure coding 4+2 (1.5x overhead)", "Older curated and standardized partitions", "90 days to 2 years; Ceph storage class transitioned by bucket lifecycle rule"],
       ["Cold", "HDD erasure-coded pool, optionally second site only", "Old partitions and RAW originals", "Beyond 2 years or by access frequency; still queryable (slower)"],
       ["Legal hold / deletion", "Policy tags in the catalog", "Datasets under hold or subject to contractual deletion", "Hold overrides lifecycle; deletion executed and logged"]],
      [0.9, 1.7, 2.0, 1.9], size=8.5)
P("Ceph’s documented mechanism is a storage class per placement target mapped to a data pool, with S3 lifecycle transitions moving objects between classes; because the object key does not change, Iceberg metadata stays valid. Retention for RAW is indefinite by default, matching the company’s requirement to keep unlimited history, and is overridden by customer contract or legal hold (assumption A5). Ceph\u2019s erasure-coding documentation suggests 4+2 or 6+3 profiles when unsure and discourages m=1 for production data; RGW only needs full-object writes, which erasure-coded pools support.")
H3("6.2.5 Backup, disaster recovery and recovery testing")
TABLE(["Layer of protection", "Mechanism", "Protects against"],
      [["Media and node failure", "3 replicas (hot) or 4+2 erasure coding (warm/cold) with failure domains by host", "Disk or node loss without downtime"],
       ["Accidental or malicious deletion", "Bucket versioning and object lock on RAW and audit buckets; Iceberg snapshots and rollback", "Operator error, ransomware, bad job output"],
       ["Site loss", "RGW multisite: second zone in another location replicates data; read-only or active-passive standby", "Data-center failure; the real RPO equals measured sync lag and must be tracked"],
       ["Catalog and registry state", "PostgreSQL with continuous WAL archiving to object storage (point-in-time recovery); Git for pipeline config and infrastructure code", "Loss of catalog, registry or configuration"],
       ["Streams in flight", "Kafka replication; RAW is the replay source, so no separate stream backup", "Broker loss; reprocessing after logic changes"]],
      [1.6, 3.2, 1.7], size=8.5)
P("**Recovery tests, not just backups (proposed quarterly drills):** (1) fail a Ceph node and an Iceberg writer during a load test and record the recovery time; (2) roll one curated table back to a previous snapshot and time it; (3) restore the catalog database to a point in time on a clean cluster and verify that every table opens; (4) promote the secondary RGW zone, run row-count and checksum reconciliation, and compare the observed data loss with the 15-minute target; (5) rebuild one day of standardized data from RAW using Spark and report throughput. Results are compared against the proposed RPO/RTO and recorded; an untested backup counts as not existing. This addresses HIPAA’s contingency plan items (data backup plan, disaster recovery plan, emergency mode operation plan are required; testing and revision is addressable) in 45 CFR 164.308(a)(7).")
H3("6.2.6 Metadata: what is stored and where")
TABLE(["Metadata type", "Held in", "Examples of fields"],
      [["Technical (table)", "Iceberg metadata + Polaris REST catalog", "table name, schema and version, partition spec, snapshot ids, file counts and sizes, min/max statistics"],
       ["Schema contracts", "Apicurio Registry", "schema id, record type, compatibility mode, version, owner"],
       ["Ingestion / file", "Manifest in RAW and an ingestion table", "file_id, facility_id, source_system, received_at_utc, sha256, original_size_bytes, record_count, parser_version, validation_status, quarantine_reason, ingest_run_id"],
       ["Business and governance", "OpenMetadata", "data owner, steward, glossary term, sensitivity label (PHI, de-identified, public), retention class, legal-hold flag, purpose of use"],
       ["Lineage and operations", "OpenMetadata, harvested from Airflow, Kafka, Trino, Flink and NiFi connectors", "upstream and downstream datasets, job run ids, durations, row counts, data-quality results"],
       ["Pipeline configuration", "PostgreSQL + Git", "source type, parser, schema id, validation ruleset, dedupe key, target table, freshness SLO"]],
      [1.4, 2.0, 3.1], size=8.5)
P("Synthetic example record: file_id=7c1e... facility_id=F-0107 source_system=sftp-dropbox received_at_utc=2026-11-14T02:10:07Z sha256=ab12... record_count=250 validation_status=PARTIAL quarantine_reason=BAD_DATE(3 rows) retention_class=PHI-7y-default (the class label is illustrative).", size=9.5)
H3("6.2.7 Securing the data (security mechanisms)")
TABLE(["Mechanism", "Tool and detail", "Technical safeguard it supports (45 CFR 164.312)"],
      [["Encryption in transit", "TLS on every hop; RGW server-side encryption requires HTTPS", "Transmission security (encryption addressable, integrity controls addressable)"],
       ["Encryption at rest", "Ceph SSE (SSE-KMS/SSE-S3) with keys held in OpenBao, a Vault fork whose API compatibility must be proven in the proof of concept (Ceph documents Vault integration); AES-256-GCM recommended in Ceph docs for new deployments; encrypted PostgreSQL volumes and backups", "Access control: encryption and decryption (addressable)"],
       ["Identity and authentication", "Keycloak (OIDC/SAML, MFA); service identities for jobs; unique user ids", "Person or entity authentication; unique user identification (required)"],
       ["Least-privilege authorization", "Open Policy Agent with Trino: facility row filters and column masks for PHI fields; Polaris roles; bucket policies", "Access control; minimum necessary use (45 CFR 164.502(b))"],
       ["Audit logging", "Access, query and pipeline events to an object-locked bucket; alerting on anomalies", "Audit controls"],
       ["Integrity", "Checksums at intake, immutable RAW, Iceberg snapshots, signed container images", "Integrity: mechanism to authenticate ePHI (addressable)"],
       ["De-identification for ML and research", "Remove Safe Harbor identifiers or use expert determination; re-identification mapping kept in a separate, restricted store, not derived from the individual (45 CFR 164.514)", "Minimum necessary; reduces PHI footprint"],
       ["Emergency access", "Documented break-glass role with automatic alerts and review", "Emergency access procedure (required)"],
       ["Network isolation", "Kubernetes namespaces and network policies; PHI zones separated from tooling", "Defense in depth"]],
      [1.5, 3.1, 1.9], size=8.5)
NOTE("**Compliance statement.** These mechanisms implement technical controls that support the HIPAA Security Rule; they do not make the system “HIPAA compliant” on their own. Compliance also needs risk analysis and management (required), policies and training, business associate agreements, incident response and breach-notification procedures, and legal review of the company’s actual obligations as a business associate. NIST SP 800-66 Rev. 2 (Feb 2024) is the recommended implementation guide.")
H3("6.2.8 Storage tools considered but not selected")
TABLE(["Tool", "Why not selected", "Where it could help"],
      [["HDFS", "Couples storage and compute; NameNode memory pressure with very many small files; heavier operations than an object store; ecosystem shift to S3 API", "Not recommended"],
       ["MinIO", "Strong S3-compatible store, but AGPL licensing and commercially licensed enterprise features need legal review for a vendor-neutral policy; Ceph also offers block and file if needed", "Reasonable swap behind the S3 API after license review"],
       ["OpenStack Swift", "Mature object store but a less common choice for analytics workloads and S3 compatibility depends on a middleware layer", "Possible if the company already operates OpenStack"],
       ["Delta Lake", "Good Spark integration; we prefer Iceberg for its engine-neutral REST catalog and first-class use from Trino and Flink", "Viable alternative for a Spark-only shop"],
       ["Apache Hudi", "Excellent upsert and incremental processing (used at very large scale, see Section 8 references); chosen against because Iceberg’s multi-engine catalog support matches our Trino and Flink mix", "Strong fallback if CDC upserts dominate"],
       ["Apache Atlas (catalog)", "Described as a metadata framework for Hadoop; OpenMetadata has connectors for Trino, Kafka, Airflow, Iceberg and NiFi", "Hadoop-heavy environments"],
       ["NoSQL stores (Cassandra, HBase, MongoDB)", "No requirement for key-value scale beyond a modest facility-state table; MongoDB’s source-available license conflicts with the open-source rule; PostgreSQL with JSONB covers document needs", "Cassandra or HBase as scale-out upgrade for the operational store (Section 6.4.4)"]],
      [1.5, 3.7, 1.3], size=8.5)
P("**Where NoSQL fits.** The lake is itself NoSQL-style at its core (an object store for raw data, an append-only Kafka log, and Iceberg metadata files), and the design deliberately reserves a wide-column or key-value store only if PostgreSQL cannot sustain the facility-state read rate. Third-party commercial support for Ceph, Kafka or Trino from vendors could reduce operations risk while keeping open APIs; the commercial vendors’ proprietary extensions are not adopted.")

# ---------------------------------------------------------------- 6.3 processing
H2("6.3 Processing layer")
H3("6.3.1 How data is processed (batch and stream)")
TABLE(["Stage", "Engine", "What happens"],
      [["Streaming standardization", "Apache Flink", "Reads Kafka topics; applies the registered mapping for the record type; validates; deduplicates by key; assigns event time; writes Iceberg standardized tables and upserts current state to PostgreSQL"],
       ["Quality gate", "Great Expectations (called from Flink/Spark/Airflow tasks)", "Rule suites per record type: schema conformity, nulls, ranges (admission before discharge), referential checks (facility exists), duplicate rate; failures quarantine and publish results to OpenMetadata"],
       ["Batch curation", "Apache Spark", "Builds curated marts (capacity, admissions/discharges, compliance), MERGE INTO upserts, reprocessing from RAW after rule changes, ML feature sets"],
       ["Backfill", "Apache Spark", "One-time load of 8.4 TB history into Iceberg with reconciliation reports"],
       ["Table maintenance", "Spark and Trino procedures via Airflow", "Compaction (rewrite data files), snapshot expiry, orphan file removal, manifest rewrite"],
       ["Orchestration", "Apache Airflow", "DAGs per source type generated from configuration; retries, SLAs, backfills, lineage events"]],
      [1.4, 1.5, 3.6], size=8.5)
H3("6.3.2 Satisfying different latency needs")
TABLE(["Need", "Path", "Proposed latency"],
      [["Live bed and encounter state", "Kafka, Flink, PostgreSQL upsert", "Seconds (target 95th percentile under 60 s end to end)"],
       ["Lake tables for dashboards and queries", "Flink Iceberg commits on checkpoint (about 1 minute)", "Minutes (target under 5 minutes)"],
       ["Compliance and capacity marts", "Spark/Flink scheduled by Airflow", "Hourly to daily"],
       ["Reprocessing and backfill", "Spark from RAW", "Hours; runs off-peak and is throttled"],
       ["CDC and UPSERT tables", "Debezium to Kafka to Flink upsert (Iceberg v2 equality deletes) and Spark MERGE", "Minutes; compacted regularly"]],
      [2.2, 2.7, 1.6], size=8.5)
H3("6.3.3 Late, out-of-order and duplicate events; quality and observability")
BUL(["**Duplicates:** dedupe key (facility, source record id, content hash) held in Flink state with a time-to-live; replays and file re-sends do not create duplicate rows; a final MERGE makes the table idempotent.",
     "**Late and out-of-order:** event-time processing with bounded out-of-orderness watermarks; events later than the allowed delay go to a side table and are folded in by a scheduled Spark correction, so reports show a clear “as of” time.",
     "**Schema evolution:** registry compatibility rules (backward or full) protect consumers; Iceberg allows add, rename and drop of columns and partition-spec changes without rewriting data.",
     "**Fault tolerance:** Flink checkpoints state and stream positions to Ceph so a failed job resumes from the last checkpoint; Spark tasks are retried; Airflow retries with back-off; Kubernetes restarts failed pods.",
     "**Observability:** Prometheus and Grafana track Kafka consumer lag, NiFi queue depth, Flink checkpoint duration, Spark job times, table file counts, query latency and data freshness against the SLOs; alerts page the on-call engineer; OpenMetadata shows lineage for incident analysis."])
H3("6.3.4 Ad-hoc SQL and scaling")
P("Trino queries Iceberg tables directly in Ceph with standard SQL, so analysts and Superset get interactive access without copies or nightly exports. Resource groups cap per-user and per-tenant resources, and the Trino cluster is separate from the Flink and Spark pools so heavy queries cannot starve ingestion. Horizontal scaling: Flink parallelism follows Kafka partitions; Spark uses dynamic executors on Kubernetes; Trino adds workers; every pool autoscales within quotas. Compute is stateless against Ceph, so engines can be replaced or upgraded independently.")
H3("6.3.5 How the design reduces the risk of a repeat of the nightly ETL crash")
TABLE(["Today", "Proposed design"],
      [["One SQL Server does load, transform, index and serve", "Intake, storage, processing and serving are separate; no shared single database"],
       ["Everything runs in one nightly window; a surge hits all at once", "Files are processed as they arrive; Kafka and NiFi queues absorb bursts and back pressure slows pulls instead of crashing a server"],
       ["A failed script can stall the whole batch", "Failure isolation: bad files go to QUARANTINE; healthy data keeps flowing; failed jobs retry or replay from RAW"],
       ["Hours to restore after a crash", "No single store to restore; replicated storage and stateless compute; recovery by restart and replay"],
       ["Analytics and ETL fight for the same hardware", "Analytics runs in Trino on a separate pool reading the lake; the portal’s bed views read a small PostgreSQL store"]],
      [3.0, 3.5], size=8.5)
NOTE("**Honest limits.** A data lake does not by itself prevent outages. The design also needs load tests at the proposed 10x rate, capacity alerts, tuned back-pressure thresholds, runbooks and drills. The facilities’ own EMR transactional systems are untouched: they are the sources, and the lake never writes back to them. The lake does not offer sub-second transactional guarantees; operational bed views come from PostgreSQL.")
H3("6.3.6 Processing tools considered but not selected")
TABLE(["Tool", "Why not selected", "Where it could help"],
      [["Spark Structured Streaming only (no Flink)", "Simpler stack, but micro-batch latency and weaker per-key state handling for dedupe and late events at second-level latency", "Valid fallback: fewer components if a minute-level freshness is accepted"],
       ["Apache Storm", "Older streaming engine; limited state and exactly-once support compared with Flink", "None"],
       ["Apache Beam", "Portable programming model but adds another abstraction over Flink or Spark runners", "If multi-runner portability becomes a priority"],
       ["Hive on MapReduce/Tez", "High latency for interactive use; legacy dependence on Hadoop", "None"],
       ["Presto (PrestoDB), StarRocks, Dremio", "Capable SQL engines; Trino’s Iceberg, REST catalog and OPA access control documentation matched our needs; no decisive advantage", "Commercial Trino support (e.g. Starburst) for enterprise features"],
       ["Dagster, Prefect, Luigi", "Good modern orchestrators; Airflow chosen for maturity, broad integrations and lineage hooks", "Dagster if asset-centric modeling is preferred later"],
       ["dbt", "SQL transformation framework; useful on top of Trino for marts but not a replacement for streaming", "Add in Phase 3 for analyst-owned models"],
       ["Proprietary warehouses and managed lakehouses", "Rejected by the vendor-lock-in requirement", "-"]],
      [1.8, 3.1, 1.6], size=8.5)

# ---------------------------------------------------------------- 6.4 serving
H2("6.4 Serving layer")
H3("6.4.1 What the serving layer is")
P("The serving layer is the part of the platform that exposes trusted, curated data to people and applications with the right performance, freshness and authorization. It is separate from ingestion and processing so that consumers never touch raw landing data, and it contains two distinct paths: an **operational path** for small, fast, current-state reads, and an **analytical path** for large historical queries.")
H3("6.4.2 Types of data served")
TABLE(["Data type", "Where it lives", "Examples"],
      [["Current operational state", "PostgreSQL (3-node HA) behind a REST API", "bed_status_current(facility_id, unit_id, bed_id, status, updated_at); encounter_current(...)"],
       ["Curated analytical tables", "Iceberg on Ceph, read by Trino", "daily admissions and discharges by facility, bed capacity history, compliance datasets"],
       ["Aggregates and report outputs", "Iceberg tables and exported files", "weekly compliance report tables, CSV/PDF exports"],
       ["De-identified feature and research sets", "Iceberg (restricted namespace), notebooks", "training tables frozen by snapshot id"]],
      [1.8, 2.3, 2.4], size=8.5)
H3("6.4.3 Consumers, access and expectations")
TABLE(["Consumer", "How the data is used", "Access method", "Freshness (proposed)", "Authorization"],
      [["Facility dashboards in the customer portal", "Live bed availability, admissions and discharges today", "REST API over PostgreSQL", "95th percentile under 60 s", "Facility-scoped; SSO"],
       ["Compliance reports", "Scheduled daily, weekly, nightly reports with provenance (table snapshot id, lineage)", "Airflow runs SQL on curated marts via Trino; Superset or file export", "Hourly to daily", "Role-based; row filter by customer/facility"],
       ["Patient health analytics and metrics", "Aggregated metrics by facility and period", "Trino SQL, Superset dashboards", "Minutes", "Column masks on PHI; minimum necessary"],
       ["Bed-capacity insights", "Current view plus trend and forecasting features", "PostgreSQL for now, Trino for history", "Seconds / minutes", "Facility-scoped"],
       ["Data scientists and researchers", "Model training on de-identified data", "JupyterHub with Spark/PyIceberg, TensorFlow or PyTorch", "Daily snapshot", "De-identified namespace only; approval and audit"],
       ["Analysts (ad hoc)", "Exploratory SQL", "Trino, Superset SQL Lab", "Minutes", "Role and policy based; resource groups"],
       ["BI tools chosen by customers (Power BI, Tableau, MicroStrategy)", "Customer-built dashboards", "Trino JDBC/ODBC (these tools are consumers, not core components)", "Minutes", "SSO tokens; same policies"]],
      [1.35, 1.7, 1.45, 0.9, 1.1], size=8)
H3("6.4.4 Operational versus analytical serving")
TABLE(["Aspect", "Operational path", "Analytical path"],
      [["Purpose", "What is the state of each bed right now?", "What happened over time, at scale?"],
       ["Store and engine", "PostgreSQL with API", "Iceberg on Ceph with Trino"],
       ["Query shape", "Key lookups, small result sets, many concurrent users", "Scans, joins and aggregations over large partitions"],
       ["Latency", "Tens of milliseconds for reads; seconds for freshness", "Seconds to minutes per query"],
       ["Scaling", "Read replicas and connection pooling; upgrade to ClickHouse or Pinot (real-time analytical store) or Cassandra only if concurrency or aggregation needs outgrow it", "Add Trino workers; scale storage"],
       ["Failure behavior", "HA failover within the site", "Queries retry; fault-tolerant execution is available for Iceberg in Trino"]],
      [1.2, 2.7, 2.6], size=8.5)
P("**Authorization.** Keycloak authenticates users and services; Open Policy Agent supplies Trino with row filters (facility, customer) and column masks (PHI fields) as the Trino OPA integration documents; the API enforces the same policy on PostgreSQL; every access is logged. Break-glass access is separate, time limited and alerted. Customers see only their facilities; staff see only what their role and purpose permit (minimum necessary).")

# ------------------------------------------------------------------ 7 conclusion
H1("7. Evaluation, conclusion and recommendations")
H2("7.1 Comparison of approaches")
TABLE(["Criterion", "A. Bigger SQL warehouse", "B. Hadoop data lake", "C. Selected: Ceph + Iceberg lakehouse", "D. Spark-only simplification"],
      [["Removes single point of failure", "Partly (clustering adds cost)", "Yes", "Yes", "Yes"],
       ["Scales storage and compute separately", "No", "No (coupled)", "Yes", "Yes"],
       ["Files processed on arrival", "Limited", "Batch-oriented", "Yes", "Minute-level"],
       ["Seconds-level operational views", "No", "No", "Yes (PostgreSQL path)", "Limited"],
       ["Open formats, no lock-in", "No (proprietary)", "Yes", "Yes", "Yes"],
       ["Operational complexity", "Low-medium", "High", "High (many parts)", "Medium-high"],
       ["Keeps unlimited history cheaply", "Costly", "Yes", "Yes (tiered)", "Yes"]],
      [1.5, 1.2, 1.2, 1.5, 1.1], size=8.5)
H2("7.2 Advantages, limitations and trade-offs")
BUL(["**Advantages:** removes the single point of failure; absorbs surges; one copy serves many uses; open formats and portable runtime; reprocessing from immutable raw; lineage and audit built in; separate paths for live and historical data.",
     "**Limitations:** much higher operational complexity than one database; small-file and compaction discipline required; security configuration is intricate; streaming adds eventual-consistency considerations; sub-second transactional queries are not a lake capability.",
     "**Key trade-offs:** throughput versus governance overhead (policy checks and quality gates add latency); near-real-time versus complexity (two processing engines; fallback is Spark-only at minute-level latency); open-source freedom versus owning operations (mitigated by optional third-party support).",
     "**Dependencies:** confirmed SLOs and retention classes; hosting and network capacity; staffing and training; compliance counsel review; facility agreements for CDC; sample HL7/FHIR feeds if in scope."])
H2("7.3 Public precedents")
P("Apache Hudi’s adopter page states that Hudi was developed at Uber for low-latency database ingestion and runs a data lake of about 100 PB, and lists other organizations (such as JD and Amazon Transportation Service) using open table formats for upserts and near-real-time analytics; ByteDance describes an exabyte-scale lake in its engineering blog. Apache Iceberg’s documentation describes it as an open table format for huge analytic tables used by Spark, Trino, Flink and other engines. These show that the open-table-format-on-object-store pattern operates at scales far above this company’s volume; they are context, not proof of our results (Section 8).")
H2("7.4 Phased implementation and validation gates")
TABLE(["Phase", "Scope", "Validation gate (proposed)"],
      [["0. Foundation and proof of concept", "Kubernetes, Ceph, Kafka, NiFi, Iceberg catalog, identity and key management; one source type end to end with synthetic and anonymized data", "Encrypted-ZIP handling and Ceph-to-OpenBao encryption proven; load test at 10x average; kill-node test; first restore drill; security review passes"],
       ["1. Shadow ingestion", "Pilot facilities send data to both the old and the new pipeline; standardized and curated tables built", "Record counts and checksums reconcile with SQL Server for each partition; unexplained variances resolved"],
       ["2. Backfill and reporting migration", "Historical 8.4 TB loaded; compliance and standard reports moved to Trino; compaction and tiering operating", "Report outputs match the legacy outputs; query latency better than the baseline; recovery drill for catalog and RAW replay passed"],
       ["3. Near-real-time operational path", "Flink to PostgreSQL bed and encounter views for pilot customers; HL7/FHIR adapters if confirmed", "Freshness SLO met at 95th percentile for two weeks; failover test passed"],
       ["4. Scale, ML and retirement of nightly ETL", "All facilities; JupyterHub for de-identified ML; legacy SSIS jobs retired; SQL Server reduced to read-only archive then retired", "Operations review, SLO report, security audit; sign-off by CTO"]],
      [1.4, 2.8, 2.3], size=8.5)
H2("7.5 Recommendation and next steps for the CTO")
P("**Recommendation:** adopt the open-source, object-store-based data lake described here, in phases, with a short proof of concept first. It addresses the root causes of the outage (single point of failure, no buffer, one-window processing, slow recovery) and the stated business and technical requirements while keeping the company free of vendor lock-in. The main price is operational complexity, which is managed by staging, automation and optional third-party support, not by pretending it is small.")
BUL(["Approve a proof of concept (Phase 0) and nominate a platform team lead and a security owner",
     "Confirm the proposed SLOs, retention classes and de-identification policy with product, legal and security stakeholders",
     "Obtain sample feeds from pilot facilities, including any HL7 or FHIR sources",
     "Decide the hosting approach and procure proof-of-concept infrastructure",
     "Agree migration parity criteria and the shadow-run plan with customer success",
     "Schedule the first recovery drill and load test as acceptance criteria for moving beyond Phase 0"])
P("No return-on-investment figures are claimed; they depend on infrastructure, staffing and contract data that are not in the profile and should be produced after the proof of concept.", size=9.5, italic=True)

# ------------------------------------------------------------------ 8 references
H1("8. References")
P(f"All links were opened and read on {ACCESSED}; descriptions are paraphrased and the pages are the authors’ or standards bodies’ own documentation. Some documentation pages were long; where only part of a page was read, claims in this document are limited to what those parts state.", size=9.5)
refs = [
 ("Company and assignment", [("Medical Data Processing Company profile and problem statement (Udacity supplied, companyprofile-problemstatement-3.docx)", "https://video.udacity-data.com/topher/2020/November/5fc551f2_companyprofile-problemstatement-3/companyprofile-problemstatement-3.docx")]),
 ("Storage, table format and catalog", [
  ("Apache Iceberg documentation", "https://iceberg.apache.org/docs/latest/"),
  ("Apache Iceberg table specification", "https://iceberg.apache.org/spec/"),
  ("Apache Iceberg maintenance (compaction, snapshot expiry, orphan files)", "https://iceberg.apache.org/docs/latest/maintenance/"),
  ("Apache Iceberg REST catalog protocol", "https://iceberg.apache.org/docs/latest/rest-protocol/"),
  ("Apache Polaris (Iceberg REST catalog)", "https://polaris.apache.org/"),
  ("Ceph RGW S3 API compatibility", "https://docs.ceph.com/en/latest/radosgw/s3/"),
  ("Ceph RGW placement targets and storage classes", "https://docs.ceph.com/en/latest/radosgw/placement/"),
  ("Ceph RGW server-side encryption", "https://docs.ceph.com/en/latest/radosgw/encryption/"),
  ("Ceph RGW Vault integration", "https://docs.ceph.com/en/latest/radosgw/vault/"),
  ("Ceph RGW multisite", "https://docs.ceph.com/en/latest/radosgw/multisite/"),
  ("Ceph RGW bucket operations (versioning, object lock)", "https://docs.ceph.com/en/latest/radosgw/s3/bucketops/"),
  ("Ceph erasure coding", "https://docs.ceph.com/en/latest/rados/operations/erasure-code/"),
  ("OpenBao", "https://openbao.org/")]),
 ("Ingestion and streaming", [
  ("Apache NiFi", "https://nifi.apache.org/"),
  ("Apache NiFi documentation and user guide", "https://nifi.apache.org/docs.html"),
  ("Apache Kafka documentation", "https://kafka.apache.org/44/"),
  ("Apache Kafka design", "https://kafka.apache.org/44/design/design/"),
  ("Apache Kafka topic configuration", "https://kafka.apache.org/44/configuration/topic-configs/"),
  ("Debezium documentation", "https://debezium.io/documentation/"),
  ("Debezium supported databases", "https://debezium.io/databases/"),
  ("Apicurio Registry", "https://www.apicur.io/registry/")]),
 ("Processing and orchestration", [
  ("Apache Flink documentation", "https://nightlies.apache.org/flink/flink-docs-stable/"),
  ("Flink checkpointing", "https://nightlies.apache.org/flink/flink-docs-release-2.3/docs/dev/datastream/fault-tolerance/checkpointing/"),
  ("Flink watermarks", "https://nightlies.apache.org/flink/flink-docs-release-2.3/docs/dev/datastream/event-time/generating_watermarks/"),
  ("Iceberg with Flink", "https://iceberg.apache.org/docs/latest/flink/"),
  ("Apache Spark documentation", "https://spark.apache.org/docs/latest/"),
  ("Iceberg with Spark: getting started", "https://iceberg.apache.org/docs/latest/spark-getting-started/"),
  ("Iceberg with Spark: writes (MERGE, DELETE, UPDATE)", "https://iceberg.apache.org/docs/latest/spark-writes/"),
  ("Apache Airflow", "https://airflow.apache.org/docs/apache-airflow/stable/index.html")]),
 ("Serving, metadata, security and operations", [
  ("Trino Iceberg connector", "https://trino.io/docs/current/connector/iceberg.html"),
  ("Trino Open Policy Agent access control", "https://trino.io/docs/current/security/opa-access-control.html"),
  ("Trino security overview", "https://trino.io/docs/current/security.html"),
  ("Apache Superset", "https://superset.apache.org/"),
  ("Apache Pinot", "https://pinot.apache.org/"),
  ("ClickHouse introduction", "https://clickhouse.com/docs/en/intro"),
  ("OpenMetadata", "https://open-metadata.org/"),
  ("OpenMetadata documentation", "https://docs.open-metadata.org/latest"),
  ("Apache Atlas", "https://atlas.apache.org/"),
  ("Keycloak", "https://www.keycloak.org/"),
  ("Open Policy Agent documentation", "https://www.openpolicyagent.org/docs"),
  ("Prometheus overview", "https://prometheus.io/docs/introduction/overview/"),
  ("Grafana OSS", "https://grafana.com/oss/grafana/")]),
 ("Healthcare privacy, security and interoperability", [
  ("45 CFR 164.308 Administrative safeguards (risk analysis, contingency plan)", "https://www.law.cornell.edu/cfr/text/45/164.308"),
  ("45 CFR 164.312 Technical safeguards", "https://www.law.cornell.edu/cfr/text/45/164.312"),
  ("45 CFR 164.316 Policies, procedures and documentation (six-year retention)", "https://www.law.cornell.edu/cfr/text/45/164.316"),
  ("45 CFR 164.502 Uses and disclosures; minimum necessary", "https://www.law.cornell.edu/cfr/text/45/164.502"),
  ("45 CFR 164.514 De-identification", "https://www.law.cornell.edu/cfr/text/45/164.514"),
  ("45 CFR 160.103 Definitions (business associate)", "https://www.law.cornell.edu/cfr/text/45/160.103"),
  ("NIST SP 800-66 Rev. 2, Implementing the HIPAA Security Rule", "https://csrc.nist.gov/pubs/sp/800/66/r2/final"),
  ("HL7 FHIR overview", "https://www.hl7.org/fhir/overview.html"),
  ("HL7 FHIR Encounter resource", "https://www.hl7.org/fhir/encounter.html"),
  ("HL7 FHIR Location resource", "https://www.hl7.org/fhir/location.html"),
  ("HL7 FHIR Bulk Data Access implementation guide", "https://hl7.org/fhir/uv/bulkdata/")]),
 ("Public data lake precedents", [
  ("Apache Hudi", "https://hudi.apache.org/"),
  ("Apache Hudi: powered by (Uber, JD, Amazon Transportation Service and others)", "https://hudi.apache.org/powered-by"),
  ("ByteDance: building an EB-level data lake using Hudi", "https://hudi.apache.org/blog/2021/09/01/building-eb-level-data-lake-using-hudi-at-bytedance/")]),
]
for grp, lst in refs:
    H3(grp)
    for i, (title, url) in enumerate(lst, 1):
        p = d.add_paragraph(style="List Paragraph")
        pf = p.paragraph_format; pf.left_indent = Inches(0.3); pf.first_line_indent = Inches(-0.2); pf.space_after = Pt(1)
        pf.tab_stops.add_tab_stop(Inches(0.3))
        r = p.add_run("•\t" + title + ". "); r.font.size = Pt(9)
        r2 = p.add_run(url + f" (accessed {ACCESSED})"); r2.font.size = Pt(8.5); r2.font.color.rgb = RGBColor(0x1F, 0x4E, 0x9E)
        _add(p._p)
P("Pages that could not be read by the research tooling (for example hhs.gov pages and the original Uber and Netflix engineering posts) are deliberately not cited.", size=9, italic=True)

d.core_properties.title = "Data Lake Architecture - A Comprehensive Design Document"
d.core_properties.author = "Suleiman Ojo"
d.core_properties.subject = "Medical Data Processing Company enterprise data lake design"
os.makedirs(os.path.dirname(OUT), exist_ok=True)
d.save(OUT)
print("saved", OUT)
