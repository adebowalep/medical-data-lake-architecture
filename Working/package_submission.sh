#!/usr/bin/env bash
# Builds "Data Architect Big Data Project.zip" ONLY if all four real deliverables exist.
set -euo pipefail
cd "$(dirname "$0")/../Deliverables"
need=("DataLakeSolutionArchitectureDiagram.PDF" "DataLakeArchitectureDesign.docx" "DataLakeExecutivePresentation.pptx")
for f in "${need[@]}"; do [ -f "$f" ] || { echo "MISSING: $f"; exit 1; }; done
video=""
for v in "DataLakeExecutivePresentation-Video.MP4" "DataLakeExecutivePresentation-Video.MOV"; do [ -f "$v" ] && video="$v"; done
if [ -z "$video" ]; then
  echo "NOT PACKAGED: the recorded video is missing (DataLakeExecutivePresentation-Video.MP4 or .MOV)."
  echo "Record it yourself (see Recording_Materials/RecordingInstructions.md), place it here, then re-run."
  exit 2
fi
rm -f "../Data Architect Big Data Project.zip"
zip -j "../Data Architect Big Data Project.zip" "${need[@]}" "$video"
echo "--- zip contents ---"; unzip -l "../Data Architect Big Data Project.zip"
