# Rubric-to-Evidence Matrix (independent review)

Status key: **PASS** = checked against the actual file; **NEEDS FIX** = gap found; **NOT VERIFIED** = could not be checked with the tools available, or depends on the student.
Review date: 14 Nov 2026. Files reviewed: `Deliverables/` (PDF, DOCX, PPTX). Renders reviewed via Pages (DOCX) and Keynote (PPTX); PDF rasterized directly.

## Deliverable 1: Architecture diagram (`DataLakeSolutionArchitectureDiagram.PDF`)
| Criterion | Evidence | Status |
|---|---|---|
| Label for all components | Every box carries a tool/role label; text-fit script asserts no overflow; PDF text extraction finds all labels | PASS |
| Four layers represented (Ingestion, Storage, Processing, Serving) | Column banners "1 INGESTION", "2 STORAGE (the lake)", "3 PROCESSING", "4 SERVING" | PASS |
| Layout readable, easy to follow | Left-to-right flow; numbered badges 1-10 with flow key; fonts 15 pt minimum on a 1600 pt page; checked at 100 dpi and at 1920 px on the slide | PASS |
| Where metadata is kept | Metadata band (Apicurio Registry, Apache Polaris, pipeline config, OpenMetadata) with dashed links into each layer | PASS |
| Tool names in Storage and Serving | Ceph RGW, Iceberg/Parquet zones; Trino, Superset, PostgreSQL + API, JupyterHub | PASS |
| Multiple tool names in Ingestion and Processing | NiFi, Kafka, Kafka Connect/Debezium; Flink, Spark, Airflow, Great Expectations | PASS |
| Streaming vs batch, formats, interfaces, failure handling, redundancy | Orange/blue line key, flow key with formats, quarantine + dead-letter, replicas/EC/DR in Ceph tile | PASS |
| No proprietary core components; no Mermaid | All core tools open source; Power BI/Tableau named only as customer-chosen consumers | PASS |
| Editable source retained | `Working/diagram/` SVG + draw.io + generator script | PASS (draw.io file generated, not yet opened in diagrams.net: NOT VERIFIED) |

## Deliverable 2: Design document (`DataLakeArchitectureDesign.docx`)
| Rubric item | Evidence | Status |
|---|---|---|
| Q1 what/why < 10 sentences | Section 1: 6 sentences in the summary (7 with audience line, counted programmatically) | PASS |
| Q1 audience; 3+ in scope; 3+ out of scope | Section 1: audience paragraph, 6 in-scope, 6 out-of-scope | PASS |
| Q2 problem and business requirements summary | Section 2.1-2.5 incl. root-cause table, confirmed environment/volumes, requirement-to-design map | PASS |
| Q3 three principles with justification | Section 3: 3 principles each with business why, technical why, mechanism, trade-off | PASS |
| Q4 3+ assumptions with design impact; current/future risks | Section 4.1 (8 assumptions), 4.2 facts vs proposed targets, 4.3 (11 risks with owner/validation) | PASS |
| Q5 embedded diagram | Section 5: identical image (SHA-256 match with the diagram PNG rendered from the PDF) plus flow table and two synthetic scenarios | PASS (landscape page verified in XML; Pages cannot show mixed orientation, Word not available: layout in Word NOT VERIFIED) |
| Q6.1 ingestion: types/sources, tools justified, scaling, 3+ rejected | Section 6.1.1-6.1.4: 7 source types, 4 tools justified, scaling/replay, 7 rejected with reasons | PASS |
| Q6.2 storage: volume, 20% growth, backup, metadata, format, 2+ security, rejected tools | 6.2.1-6.2.8: formula `capacity_y = capacity_0 * (1.20 ** y)` with illustrative table, 5-layer backup + quarterly drills, metadata fields, formats, 9 security mechanisms, 7 rejected | PASS |
| Q6.3 processing: process, ad hoc, needs, tools, rejected, scaling | 6.3.1-6.3.6 incl. nightly-ETL-crash comparison | PASS |
| Q6.4 serving: definition, data types, usage | 6.4.1-6.4.4 | PASS |
| Q7 synthesis | Section 7: comparison, trade-offs, phased plan with gates, CTO next steps, no ROI invented | PASS |
| Q8 references | Section 8: only pages actually read, with access date; unreadable sources (hhs.gov, Uber/Netflix posts) deliberately not cited | PASS |
| At least 6 pages content (template note) | About 22-24 pages of content in the Pages render | PASS |
| HIPAA wording: no "compliant" claim | Compliance note in 6.2.7; assumptions A1/A5 | PASS |
| Formatting | Contact sheets of all 27 pages reviewed; tracker, tables, headers fine | PASS (Word rendering NOT VERIFIED) |

## Deliverable 3: Executive deck (`DataLakeExecutivePresentation.pptx`)
| Criterion | Evidence | Status |
|---|---|---|
| Definition of data lake | Slide 3 | PASS |
| What a data lake is used for | Slide 3 "Used for" box | PASS |
| 4+ layers described briefly | Slide 4 (front door, vault, kitchen, counter) | PASS |
| 4+ lake vs warehouse differences | Slide 5: 5 differences | PASS |
| 4+ business values tied to company problems | Slide 6: fewer outages, room to grow, faster answers, audit-ready compliance (+ no lock-in/ML) | PASS |
| Same architecture diagram as Deliverable 1 | Slide 7; image hash equals the diagram PNG (rendered from the PDF) | PASS |
| Executive-friendly, no tool names on summary slides | Programmatic check of slides 1-6, 8, 9: zero tool names | PASS |
| Speaker notes per slide matching script | Notes on all 9 slides from the same source as `PresentationScript.md` | PASS |
| 7-9 slides | 9 | PASS |
| Visual quality | Keynote render reviewed for every slide | PASS (PowerPoint rendering NOT VERIFIED) |

## Deliverable 4: Video (`DataLakeExecutivePresentation-Video.MP4`)
| Criterion | Evidence | Status |
|---|---|---|
| Genuine recording by the student | Not recorded. Script, timing, instructions provided in `Recording_Materials/` | **NOT VERIFIED / PENDING STUDENT** |
| Duration 6:30-6:50 (assignment max 7:00; rubric 6-10) | Script estimated 6:39 at 135 wpm; actual video not available | NOT VERIFIED |
| Elaborates, relates to business needs, audible and legible | Script written to elaborate; delivery is the student's | NOT VERIFIED |

## Packaging
| Item | Status |
|---|---|
| `Data Architect Big Data Project.zip` with exactly the four files | **NOT CREATED**: the video does not exist. `Working/package_submission.sh` builds it and refuses to run without the video |
