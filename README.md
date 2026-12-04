# Enterprise Data Lake for a Medical Data Processing Company

Architecture design project: an open-source, vendor-neutral data lake that replaces a single-server SQL warehouse and its nightly batch processing. All scenarios and examples are synthetic, and performance targets are proposals, not measured results.

![Solution architecture diagram](Working/diagram/DataLakeSolutionArchitectureDiagram.png)

## Layers and tools

| Layer | Tools |
|---|---|
| Ingestion | Apache NiFi, Apache Kafka, Kafka Connect with Debezium, Apicurio Registry |
| Storage | Ceph (S3 API), Apache Iceberg on Parquet, Apache Polaris |
| Processing | Apache Flink, Apache Spark, Apache Airflow, Great Expectations |
| Serving | Trino, Apache Superset, PostgreSQL with a REST API, JupyterHub |
| Cross-cutting | OpenMetadata, Keycloak, Open Policy Agent, OpenBao, Prometheus, Grafana, Kubernetes |

## Contents

| Item | Location |
|---|---|
| Architecture diagram | [PDF](Deliverables/DataLakeSolutionArchitectureDiagram.PDF) |
| Technical design document | [DOCX](Deliverables/DataLakeArchitectureDesign.docx) |
| Executive presentation with speaker notes | [PPTX](Deliverables/DataLakeExecutivePresentation.pptx) |
| Presentation script, timing, recording instructions | [Recording_Materials](Recording_Materials/) |
| Architecture decision and research limits | [Audit and decision](Working/docs/00_Audit_and_Architecture_Decision.md) |
| Rubric review | [Rubric matrix](Working/docs/01_Rubric_Matrix.md) |
| Editable diagram sources and generators | [Working](Working/) |

The recorded presentation is still pending.

## Rebuilding

The Python generators in `Working/` use `python-docx`, `python-pptx`, `reportlab`, `pymupdf` and `Pillow`. The course starter templates are not redistributed here, so the DOCX and PPTX generators need your own copies in `Working/source_templates/`.
