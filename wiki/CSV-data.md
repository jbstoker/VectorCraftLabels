# Preparing spreadsheet data

## Basic example

```csv
Name,Description,Price
Lavender Soap,Handmade botanical soap,€5.50
Citrus Soap,"Orange, lemon & sunshine",€6.00
```

The first record supplies headings. Every following nonblank record is a label. Spreadsheet formulas are not evaluated: their exported cell text is used literally. Leading zeroes are preserved if they are present in the CSV, so export codes as text from your spreadsheet.

## CSV rules

- Headings are stripped of surrounding whitespace and a UTF BOM. They must be nonempty and unique.
- In case-insensitive mode, `Name` and `name` are duplicate headings and are rejected.
- Data cells preserve their whitespace and Unicode characters.
- Blank records and records whose cells are all whitespace are skipped.
- Nonblank records must have exactly as many cells as headings. Extra and missing cells are errors.
- A quoted cell may contain separators or newlines. Use doubled quotes to include literal quotes according to CSV conventions.
- Data-row numbers are counted after skipping blank records; the heading does not count. Parser error line numbers refer to physical file lines, which can differ for multiline cells.

## Delimiters and encodings

Default UTF-8 supports both BOM and non-BOM files. Alternatives are UTF-16 with BOM, Windows-1252, and Latin-1. If text looks like `Ã©` rather than `é`, choose the correct encoding or re-export as UTF-8. UTF-16 without its BOM is not the default supported UTF-16 workflow.

Auto detection looks for comma, semicolon, tab, or pipe. It is heuristic: for a small or unusual file, choose the separator explicitly. If automatic detection cannot decide, it falls back to comma. Selecting the wrong delimiter can make the entire header look like a single field.

## Empty values

**Clear** removes the original visible text; an empty replacement span contains a nonbreaking space for stable text layout. **Keep** leaves that field's original template text. **Error** stops preflight if a bound field is empty. These policies apply to genuinely empty cells; whitespace-only values are kept as text when the record itself is not blank.

## Extra and missing fields

Extra CSV headings are allowed and reported as unused. They can still be useful for filename tokens. Unmatched artwork is left unchanged; not every text object needs to match a heading. A document with no matching text is rejected.

Every selected record is validated before export files are created. Choose Validate to check binding, ranges, images, empty-cell policy, and generated filenames without rendering or writing output. Validation is structural, not proof of typography or printable layout.

## Privacy and scale

CSV values become visible in SVG/PNG/PDF output. Using a value in a filename exposes it in directory listings. The report includes field metadata, record numbers, and filenames, but not a separate copy of all cell values. Handle output folders as customer data.

The engine loads the CSV and materializes selected document copies in memory for preflight. Large templates and large datasets should be split with First/Last data row. There is no promise of million-record throughput; the dialog's numerical limits are not a performance guarantee.