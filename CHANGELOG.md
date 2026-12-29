# Changelog

## 2.0.0 — 2026-12-29

CSV Label Generator for VectorCraft: a script for File › Scripts (`vectorcraft/csv-label-generator.js`) that does
what the Inkscape extension does, in the open VectorCraft document.

- Fields are the names in the Layers panel: a text object, or a group or layer around it, named after a CSV heading.
- CSV files with commas, semicolons, tabs or pipes, in UTF-8, UTF-16 or Windows-1252, with quoted and multi-line cells.
- Show one row in the document, check only, or export.
- Export as one file per label (PDF, PNG, SVG), as one PDF with a page per label, or as one sheet with a grid of labels.
- An export leaves the document and its undo list as they were. Each export gets a new folder and a `report.json`.
- The settings of the last run are remembered.
- `install.py` installs the VectorCraft script by default; `--extensions-dir` still installs the Inkscape extension.
- Tests that run the script in VectorCraft without a window (`tests/test_vectorcraft.py`).

The Inkscape extension is unchanged.

## 1.0.0 — 2026-10-18

Initial implementation: native Inkscape extension dialog, CSV parser, label/layer/selection matching, safe text replacement, explicit preview, validation, separate and combined output, SVG/PNG/PDF rendering, installers, ZIP builder, example artwork, offline wiki, automated tests, and real-renderer verification.
