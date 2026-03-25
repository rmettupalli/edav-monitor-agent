# Workbook Gap

## What Was Inferred
- The workbook is a monitoring dashboard, not the system of record.
- The app should present summary tiles, trend views, resource tables, and drill-down evidence.
- The important alerts are resource health and operational alerts, not cost or generic governance views.
- The workbook likely groups by scope and check type, so the UI should follow that structure.

## What Still Needs The Export
- Exact workbook layout and section order.
- Exact KQL queries and field mappings.
- Exact naming of tiles, tabs, and charts.
- Any workbook-specific filters or parameter defaults.
- Any additional checks that the workbook displays but the current v1 scope does not yet include.

## Current Decision
- Build a workbook-inspired Angular dashboard now.
- Keep the implementation flexible so workbook sections can be mapped 1:1 later when the exported JSON or screenshots are available.
