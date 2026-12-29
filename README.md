# CSV Label Generator for VectorCraft

Make a label for every row of a spreadsheet. Draw the label once in [VectorCraft](https://github.com/storytold/vectorcraft),
give the texts that change the name of a CSV heading, and the script fills them in for each row: as one file per
label, one PDF with a page per label, or one sheet with all labels.

| The label you draw | The CSV file |
|---|---|
| <img src="images/template.png" alt="A label with the placeholder texts Product name, Description and Price" width="300"> | <pre>Name,Description,Price<br>Lavender Soap,Handmade botanical soap,€5.50<br>Citrus Soap,"Orange, lemon &amp; sunshine",€6.00<br>Gift Set,"Three soaps<br>Wrapped with care",€15.00</pre> |

What the script exports, here as one sheet:

![Three labels, each with the name, description and price of one CSV row](images/labels-sheet.png)

Price tags, jar and spice labels, name badges, place cards, address labels, product stickers for a cutting
machine: anything where the design stays the same and the text changes.

## What it does

- **No setup in the document.** A text is filled when its name in the Layers panel is a CSV heading. A group or
  layer with that name fills every text in it.
- **Reads the CSV files that spreadsheet programs write.** Commas, semicolons, tabs and pipes are detected, and so
  are UTF-8, UTF-16 and Windows-1252. Quoted cells may hold delimiters and line breaks.
- **Three kinds of output.** One file per label (PDF, PNG or SVG), one PDF with a page per label, or one sheet
  with the labels in a grid.
- **Look before you export.** Show one row in the document, or check that the CSV file and the label fit together
  without changing or writing anything.
- **Your document stays as it is.** An export takes back every change it makes and leaves the undo list alone.
- **Nothing is overwritten.** Each export goes to a new numbered folder, with a report of what was made.
- **Runs without the dialog too**, for `vectorcraft-cli` and AI agents.

It is one JavaScript file without dependencies. No account, no network access, nothing to build.

## Requirements

VectorCraft with File › Scripts. Made and tested on Windows 11 with VectorCraft 0.27.0; not yet tried on macOS or
Linux. Python is needed only for the optional installer and for the tests.

## Install

1. Download [`csv-label-generator.js`](csv-label-generator.js) (open the file on GitHub and use the download
   button, or download the whole repository as a ZIP).
2. Put it in VectorCraft's **Scripts** folder, which is next to VectorCraft's settings. On Windows that is
   `%APPDATA%\VectorCraft\Scripts`; make the folder when it is not there yet.
3. Rename the file to `CSV Label Generator.js`. File › Scripts shows a script under its file name.
4. In VectorCraft choose **File › Scripts › CSV Label Generator**. Restart VectorCraft when the script is not
   listed yet.

With Python on Windows, `python install.py` does steps 2 and 3, and `python install.py --replace` updates the
script later. On another system add `--scripts-dir` with the Scripts folder.

To try the script without installing it, use VectorCraft's **Other Script…** command and pick the file.
VectorCraft shows what the script needs and asks before it runs a script that is not in its Scripts folder.

## Your first labels in five minutes

1. Open [`examples/template.svg`](examples/template.svg) in VectorCraft.
2. Choose **File › Scripts › CSV Label Generator**.
3. Click **Choose…** next to *CSV file* and pick [`examples/labels.csv`](examples/labels.csv).
4. Leave **Show one row in this document** on and click **Run**. The label shows row 1. Edit › Undo brings the
   label's own text back.
5. Run the script again, choose **Export the labels**, set *Output* to *One sheet with all labels*, pick a folder
   with **Choose…** and click **Run**. The sheet is in a new folder `labels-001` inside the folder you chose.

## Your own label

**1. Make the artboard the label.** Use a document with one artboard, the size of one label. The artboard is
what gets exported and what is repeated on a sheet. Object › Artboards › Fit to Artwork Bounds makes the artboard
as large as the art.

**2. Name the texts that change.** In the Layers panel, give each text the name of a CSV heading, spelled as in
the CSV file.

| In the Layers panel | What is filled |
|---|---|
| A text named `Name` | That text, with the cell under `Name` |
| Several texts named `Name` | All of them |
| A group or layer named `Description` | Every text in it |
| A text nobody named, which reads `Price` | That text: a text's own words are its name until you give it one |

**3. Write the CSV file.** The first line holds the headings, every further line is one label:

```csv
Name,Description,Price
Lavender Soap,Handmade botanical soap,€5.50
Citrus Soap,"Orange, lemon & sunshine",€6.00
```

Save a spreadsheet as CSV from Excel, LibreOffice or Google Sheets and it works as it is, also when the program
writes semicolons instead of commas.

**4. Check.** Choose **Check the CSV file and the label only** and click **Run**. The summary tells how many rows
there are and which headings fill a text. Nothing is changed and nothing is written.

## The dialog

<img src="images/dialog.png" alt="The dialog: 1. Data, 2. What to do, 3. Export" width="520">

| Part | What you set |
|---|---|
| **1. Data** | The CSV file, its delimiter and encoding (both detected), what an empty cell does, whether capitals matter, and whether only the selected objects are filled |
| **2. What to do** | Show one row in the document, check only, or export |
| **3. Export** | The kind of output, the format, the folder, the rows, the file name, and for a sheet the columns and the gap |

The settings are remembered for the next run. Every setting is explained in the wiki: [The dialog](wiki/The-dialog.md).

## Output

| Output | What you get |
|---|---|
| One file per label | `label-0001.pdf`, `label-0002.pdf`, … as PDF, PNG, SVG or all three. The file name can use the row number and CSV headings, for example `{Name}` or `{Name}-{row}` |
| One PDF, a page per label | `labels-pages.pdf` |
| One sheet with all labels | `labels-sheet.pdf` (or PNG, SVG): the labels in a grid, with the number of columns and the gap you set |

Each export makes a new folder (`labels-001`, `labels-002`, …) in the folder you chose, with a `report.json` that
lists the rows, the fields, the files and any remarks. An earlier export is never overwritten.

**Your document stays as it is.** An export takes back every change it makes; what you did before the export
stays, also on the undo and redo lists. Only *Show one row in this document* changes the text, as one undo step.

## The Variables panel or this script?

VectorCraft has data-driven graphics built in: in **Window › Variables** you bind objects to variables, import
data sets from a CSV file, and a batch can export every data set. Use that when images, visibility or graphs
must change per row, or when the data should be kept in the document.

This script is the short route for text labels:

- There is nothing to define or bind: the name of a text in the Layers panel is the field.
- It reads semicolon and pipe separated files. The built-in import reads commas and tabs (VectorCraft 0.27).
- It lays the labels out for you, on one sheet or in one PDF with a page per label.
- It leaves the document without variables, data sets or changes.

## Good to know

- A replaced text takes the style of its first character. A text with two styles becomes one style.
- Text is not fitted. A longer text makes a longer line; for area type the summary tells which text no longer fits.
- A sheet is a plain grid of labels. It does not place them on a printer's label sheet with margins or crop marks.
- One file holds at most 1000 labels. For more, export in ranges with **Rows**, or use one file per label.
- Locked art is copied to every label. Hidden art stays hidden.
- VectorCraft lets a script read and write only what you picked in a file dialog. When the script says it cannot
  read the CSV file or cannot write in the folder, pick it again with **Choose…**. That is also needed once after
  you update the script, because a kept permission belongs to one version of the script file.

More in the wiki: [Troubleshooting](wiki/Troubleshooting.md).

## Without the dialog

With arguments the script shows no dialog and logs its report as one line of JSON, so `vectorcraft-cli` and AI
agents that drive VectorCraft can use it:

```json
[{"command": "script.run", "params": {
  "path": "C:/labels/csv-label-generator.js",
  "args": {"csv": "C:/labels/labels.csv", "action": "export", "layout": "sheet", "format": "pdf", "columns": 3}
}}]
```

```
vectorcraft-cli run --in label.vectorcraft --commands steps.json
```

All arguments and the rules for file access are in the wiki: [Automation](wiki/Automation.md).

## Documentation

The wiki is in the [`wiki`](wiki) folder of this repository and on the repository's Wiki tab.

| Page | What is in it |
|---|---|
| [Installation](wiki/Installation.md) | Install, update, remove, and run without installing |
| [Quick start](wiki/Quick-start.md) | The example label, step by step |
| [Preparing the label](wiki/Preparing-the-label.md) | The artboard, naming texts, groups and layers, what happens to styles |
| [Preparing the CSV file](wiki/Preparing-the-CSV-file.md) | Headings, delimiters, encodings, quotes, saving from a spreadsheet |
| [The dialog](wiki/The-dialog.md) | Every setting |
| [Output](wiki/Output.md) | The three kinds of output, file names, the folder and the report |
| [Automation](wiki/Automation.md) | Running the script with arguments, from the command line or an agent |
| [Troubleshooting](wiki/Troubleshooting.md) | Every message and what to do about it |
| [How it works](wiki/How-it-works.md) | The script from the inside, the tests, and notes on VectorCraft's script engine |
| [Coming from Inkscape](wiki/Coming-from-Inkscape.md) | Differences with the Inkscape extension this script grew out of |

## Develop and test

```
python -m unittest discover -s tests -v
```

The tests run the script in VectorCraft without a window, through `vectorcraft-cli`, and leave an open VectorCraft
alone. Without VectorCraft they are skipped; set `VECTORCRAFT_CLI` to the full path of `vectorcraft-cli` when it is
not in `C:\Program Files\VectorCraft`. Python 3.9 or later is enough; no packages are needed.

Bug reports and improvements are welcome as issues and pull requests. Use made-up data in examples and tests;
keep customer files and exported labels out of the repository. See [How it works](wiki/How-it-works.md).

## History

The script grew out of an Inkscape extension with the same job (version 1.0.0). That extension is no longer in
this repository; the tag `inkscape-extension-1.0.0` holds its last state. See [CHANGELOG.md](CHANGELOG.md).

## Licence

[MIT](LICENSE) © 2026 JB Stoker. VectorCraft is a separate project by its own authors; this script is not
affiliated with it.
