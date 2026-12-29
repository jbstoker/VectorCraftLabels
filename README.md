# CSV Label Generator

Make a label for every row of a spreadsheet. Draw the label once, give the texts that change the name of a
CSV heading, and export one file per row, one PDF with a page per label, or one sheet with all labels.

It works in **VectorCraft** as a script (`vectorcraft/`). The original **Inkscape** extension is kept in
`extension/` and still works.

## VectorCraft

### Install

Run `python install.py` in this folder. On Windows it copies the script to
`%APPDATA%\VectorCraft\Scripts\CSV Label Generator.js`; on another system add `--scripts-dir` with VectorCraft's
Scripts folder. Add `--replace` to update. By hand: copy `vectorcraft/csv-label-generator.js` into the Scripts
folder and name it `CSV Label Generator.js`.

Then choose **File › Scripts › CSV Label Generator**. Restart VectorCraft when the script is not listed yet. To try
it without installing, use VectorCraft's **Other Script…** command and pick `vectorcraft/csv-label-generator.js`;
VectorCraft warns before it runs a script that is not in its Scripts folder.

Tested on Windows 11 with VectorCraft 0.27.0.

### First label in five minutes

1. Open `examples/template.svg` in VectorCraft.
2. Choose File › Scripts › CSV Label Generator.
3. Click **Choose…** next to CSV file and pick `examples/labels.csv`. VectorCraft asks whether the script may read it.
4. Leave **Show one row in this document** on and click **Run**. The label shows row 1. Edit › Undo brings the
   label's own text back.
5. Run the script again, choose **Export the labels**, pick the output, the format and a folder, and click **Run**.
   The files are in a new folder `labels-001` inside the folder you chose.

### Your own label

- **The artboard is the label.** Use a document with one artboard, the size of one label
  (Object › Artboards › Fit to Artwork Bounds makes it as large as the art).
- **Name the texts that change.** In the Layers panel, give a text object the name of a CSV heading, exactly as it
  is spelled in the CSV file. Several texts may have the same name: each gets the value.
- A **group or layer** with the name of a heading fills every text in it.
- A text that nobody named has its own text as its name. So a placeholder text that reads `Name` is filled by the
  heading `Name` without naming it. Give a fixed caption that reads like a heading another name to keep it as it is.
- **The CSV file** has the headings on its first line. Commas, semicolons (what Excel writes on a Dutch computer),
  tabs and pipes are detected, as are UTF-8, UTF-16 and Windows-1252. A cell in quotes may hold line breaks.

**Check the CSV file and the label only** tells which headings fill which texts, and changes and writes nothing.

### Output

| Output | What you get |
|---|---|
| One file per label | `label-0001.pdf`, `label-0002.pdf`, … as PDF, PNG, SVG or all three. The file name can use `{row}` and headings, for example `{Name}-{row}` |
| One PDF, a page per label | `labels-pages.pdf` |
| One sheet with all labels | `labels-sheet.pdf` (or PNG, SVG): the labels in a grid, with the number of columns and the gap you set |

Each export goes to a new numbered folder, with a `report.json` that lists the rows, the fields, the files and
any remarks. An earlier export is never overwritten.

**Your document stays as it is.** An export takes back every change it makes, and what you did before the export
stays, also on the undo list. Only *Show one row in this document* changes the text, as one undo step.

### Good to know

- A replaced text takes the style of its first character. Mixed styles in one text become that one style.
- Text is not fitted. A longer text makes a longer line; for area type the summary tells which text no longer fits.
- A sheet is a plain grid of labels. It does not place them on a printer's sheet with margins or crop marks.
- One file holds at most 1000 labels. For more, export in ranges with **Rows**, or use one file per label.
- Locked art is copied to every label. Hidden art stays hidden.
- VectorCraft lets a script read and write only where you allow it. When the script says it cannot read the CSV
  file or cannot write in the folder, choose it again with **Choose…**.

More in `wiki/VectorCraft.md`: every setting, the report, problems and how to run the script without the dialog.

## Inkscape

The Inkscape extension (Inkscape 1.2 or later, Extensions › Text › CSV Label Generator) is in `extension/`.
Install it with `python install.py --extensions-dir <User extensions folder>`; Inkscape shows that folder in
Preferences › System. The wiki pages `Installation.md`, `Templates.md`, `CSV-data.md`, `Preview-and-export.md`
and `Troubleshooting.md` describe it.

The two versions do the same job with the same CSV files. In Inkscape a field is a text's **Label**; in
VectorCraft it is the text's name in the Layers panel. An Inkscape SVG template opens in VectorCraft with its
labels as names, so it works without changes.

## Develop and test

```
python -m unittest discover -s tests -v
python build.py
```

`tests/test_vectorcraft.py` runs the script in VectorCraft without a window (through `vectorcraft-cli`) and leaves
an open VectorCraft alone. Without VectorCraft those tests are skipped; set `VECTORCRAFT_CLI` when the program is
not in `C:\Program Files\VectorCraft`. `tests/test_labels.py` covers the Inkscape extension; set `TEST_INKSCAPE`
to Inkscape's full path to add its rendering tests. `build.py` writes `dist/csv-labels-2.0.0.zip`.

No packages are needed, only Python 3.9 or later. Keep customer CSV files and exported labels out of the source.
See `wiki/Development.md`.
