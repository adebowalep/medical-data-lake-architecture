# Audit, Source Facts and Architecture Decision

## 1. Audit of existing work (Phase 0)
| Item | Status |
|---|---|
| `companyprofile-problemstatement-3.docx` | Present, read in full |
| `datalakearchitecturedesign-starter-1.docx` | Present, structure extracted (Purpose, Requirements, Principles, Assumptions, Architecture, Ingestion/Storage/Processing/Serving, Conclusion, References + 3 tracker tables) |
| `datalakeexecutivepresentation-starter-1.pptx` | Present, 9 slides, 16:9 (10in x 5.625in), Udacity IPS template |
| Prior drafts / diagrams / slides by student | None found in the folder |
| Video | Not created (must be recorded by the student) |

## 2. Confirmed facts from the company profile (authoritative)
- Founded 2007/2008, San Francisco; ~1,100 customers, 370 employees, ~8,000 facilities.
- Monolithic 3-tier app on proprietary SQL Server; 1 master + 1 stage SQL Server (64 vCPU, 512 GB RAM, 12 TB disk ~70% full, ~8.4 TB).
- 70+ ETL jobs (SSIS) over 100+ tables; nightly processing only; 3 small ingestion servers (FTP, file/API extract agents).
- Input: ZIP (gzip, password protected) containing CSV / TXT / XML; 99% of ZIPs 20 KB - 1.5 MB, edge cases to 40 MB; XML ZIPs hold 20-300 one-record files.
- ~77,000 ZIPs/day (~3,500/h) and ~15,000,000 data files/day (~700,000/h).
- Growth 15-20% YoY (assignment states 20%).
- Failure: nightly ETL surge crashed the single SQL Server -> hours of downtime; backups nightly, restore takes hours; no rapid recovery; SQL Server is a single point of failure; nightly exports to separate analytics servers cause duplication, silos, version confusion.
- Business reqs: uptime, lower query latency, reliable/fault tolerant, scale, agility/automation, open source / no vendor lock-in, metadata-driven design (common scripts), central storage and easy access.
- Technical reqs: process files on the fly, separate metadata/data/compute, unlimited history, scale processing with volume, survive node failures with no downtime, CDC + UPSERT on some tables, multiple use cases from the same data without copies, ML integration (TensorFlow), dashboards (PowerBI/Tableau/MicroStrategy), scheduled reports via scripts or SQL, ad-hoc interactive SQL.

NOT in the profile (so labelled assumptions/proposed targets in deliverables): HL7/FHIR feeds, latency SLOs, RPO/RTO, retention periods, budget, hosting, headcount, current peak/burst factors.

## 3. Patterns compared
| Pattern | Verdict |
|---|---|
| A. Bigger/clustered SQL warehouse (scale-out MPP, same ETL) | Rejected as the core: keeps nightly batch, proprietary or tightly coupled storage+compute, does not give raw/unstructured retention or independent scaling |
| B. Hadoop (HDFS + Hive/YARN) data lake | Rejected: storage and compute coupled, heavy ops, small-file pain on HDFS NameNode (15M files/day), ecosystem shifting to object storage + open table formats |
| **C. Object-store lakehouse: Ceph + Iceberg/Parquet + Kafka/NiFi ingest + Flink/Spark compute + Trino serving (CHOSEN)** | Decoupled storage/compute, S3 API portable, open formats, ACID tables with upserts, both stream and batch, no vendor-managed services |

## 4. Chosen stack (single consistent set used in diagram, DOCX, PPTX)
Ingestion: Apache NiFi, Apache Kafka (+ Kafka Connect/Debezium), Apicurio Registry.
Storage: Ceph (RGW, S3 API), Apache Parquet, Apache Iceberg, Apache Polaris (Iceberg REST catalog).
Processing: Apache Flink (streaming), Apache Spark (batch), Apache Airflow (orchestration), Great Expectations (data quality).
Serving: Trino (SQL), Apache Superset (dashboards), PostgreSQL + REST API (operational bed/encounter state), JupyterHub (ML).
Cross-cutting: OpenMetadata (catalog, lineage, glossary), Keycloak (SSO), Open Policy Agent (row/column policy in Trino), OpenBao (keys; Vault-API compatibility to be validated), Prometheus + Grafana, Kubernetes (portable runtime).

## 5. Verification caveats found during research (carried into the DOCX as stated limits)
- Apache Polaris: homepage shows ASF copyright and Apache 2.0, but does not state incubating/top-level status; documented as "Apache project (status to verify)".
- OpenBao: described as Linux Foundation/OpenSSF fork of Vault; Vault API compatibility NOT confirmed on pages read -> PoC validation item. Ceph's documented Vault integration (KV v2, Transit, SSE-KMS, SSE-S3) is what we rely on.
- Ceph docs read are "development version" pages; object lock is documented under bucket operations.
- Trino OPA page documents row filters and column masks (verified). Trino Iceberg connector reads v1/v2, supports MERGE.
- hhs.gov and ecfr.gov blocked automated fetch: HIPAA text cited via Cornell LII (45 CFR 164.308/.312/.316/.502/.514, 160.103) and NIST SP 800-66r2, all actually read.
- Netflix Iceberg origin and Uber's own engineering post could NOT be read; public references limited to pages actually read (Apache Hudi powered-by, ByteDance Hudi blog).
