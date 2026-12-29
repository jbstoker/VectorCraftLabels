# Changelog

## 2.0.0 — 2026-12-29

First public release: CSV Label Generator as a script for VectorCraft (`csv-label-generator.js`, for File › Scripts).

- Fields are the names in the Layers panel: a text object, or a group or layer around it, named after a CSV heading.
- CSV files with commas, semicolons, tabs or pipes, in UTF-8, UTF-16 or Windows-1252, with quoted and multi-line cells.
- Show one row in the document, check only, or export.
- Export as one file per label (PDF, PNG, SVG), as one PDF with a page per label, or as one sheet with a grid of labels.
- An export leaves the document and its undo list as they were. Each export gets a new folder and a `report.json`.
- The settings of the last run are remembered.
- Runs without the dialog when it gets arguments, for `vectorcraft-cli` and agents.
- `install.py` copies the script into VectorCraft's Scripts folder.
- Tests that run the script in VectorCraft without a window (`tests/test_csv_label_generator.py`).

## 1.0.0 — 2026-10-18

The first version was an extension for Inkscape: a dialog under Extensions › Text, a CSV parser, matching by label,
layer and selection, preview, validation, and separate and combined output as SVG, PNG and PDF.

The Inkscape extension is no longer part of this repository. The tag `inkscape-extension-1.0.0` holds its last state.
