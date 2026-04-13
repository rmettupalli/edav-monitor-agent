# Workbook Gap

## What Was Inferred
- Any legacy workbook should be treated as a visual reference, not the system of record.
- EDAV Resource Monitor should present summary tiles, trend views, resource tables, run transparency, and drill-down evidence.
- The product must cover cost, optimization, orphaned-resource, public-exposure, and operational health signals rather than only a narrow monitoring slice.
- The UI should stay organized around scope, check type, finding priority, and remediation ownership.

## What Still Needs The Export
- Exact workbook layout and section order.
- Exact KQL queries and field mappings, if the workbook encoded legacy logic worth preserving.
- Exact naming of tiles, tabs, and charts.
- Any workbook-specific filters or parameter defaults.
- Any score or prioritization visuals that should map directly into the EDAV Resource Monitor dashboard.

## Current Decision
- Build a workbook-inspired monitoring workspace, not a workbook clone.
- Keep the implementation flexible so workbook sections can be mapped later if exported JSON or screenshots become available.
- Treat the initiative proposal, architecture, backlog, and score pack in this repo as the authoritative source for current product behavior and prioritization.
