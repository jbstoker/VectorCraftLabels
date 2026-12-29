# CSV Label Generator for VectorCraft

One label design and one CSV file give a label for every row. You draw the label once in VectorCraft, name the
texts that change after the headings of the CSV file, and the script fills them in: as one file per label, one PDF
with a page per label, or one sheet with all labels.

![Three labels made from one design and three CSV rows](https://raw.githubusercontent.com/jbstoker/VectorCraftLabels/main/images/labels-sheet.png)

## Start here

1. [Installation](Installation.md): put the script in VectorCraft's Scripts folder.
2. [Quick start](Quick-start.md): the example label, from opening it to an exported sheet.
3. [Preparing the label](Preparing-the-label.md) and [Preparing the CSV file](Preparing-the-CSV-file.md): your own label.

## Look things up

- [The dialog](The-dialog.md): every setting.
- [Output](Output.md): the three kinds of output, file names, folders and the report.
- [Troubleshooting](Troubleshooting.md): every message and what to do about it.
- [Automation](Automation.md): running the script without the dialog.

## Background

- [How it works](How-it-works.md): the script from the inside, the tests, and notes on VectorCraft's script engine.
- [Coming from Inkscape](Coming-from-Inkscape.md): differences with the Inkscape extension this script grew out of.

## The idea in one minute

The document is the label. The **artboard** is its size, and everything on it is repeated on every label. A
**text** changes when its name in the Layers panel is a heading of the CSV file; all other art stays as it is.

Each line of the CSV file below the headings is one label. For a file with the headings `Name`, `Description` and
`Price`, a text named `Name` gets the name of row 1 on the first label, of row 2 on the second, and so on.

An export never changes your document. The script fills the texts, exports, and takes its changes back; your own
undo list is as it was. Only *Show one row in this document* changes the text on purpose, as one undo step.

## What it does not do

- It fills text only. For images, visibility or graphs that change per row, use VectorCraft's own
  **Window › Variables**.
- It does not fit text. A longer text makes a longer line.
- It does not place labels on a printer's label sheet with margins and crop marks. A sheet is a plain grid.
- It does not send anything anywhere. The script reads the CSV file you pick and writes in the folder you pick.

## Version

This wiki describes version 2.0.0, made and tested with VectorCraft 0.27.0 on Windows 11.
