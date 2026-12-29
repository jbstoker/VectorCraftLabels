# Coming from Inkscape

This script grew out of an Inkscape extension with the same name and the same job (version 1.0.0). If you used
that extension, or have label templates made in Inkscape, this is what changes.

## Your templates and CSV files still work

- **CSV files** need no change. Delimiters, encodings, quotes and line breaks in cells are read the same way.
- **Inkscape SVG templates open in VectorCraft with their fields in place.** The Label you gave a text or a layer
  in Inkscape becomes its name in VectorCraft's Layers panel, and that name is what this script matches.

Open the SVG in VectorCraft and run **Check the CSV file and the label only** to see that every heading still
fills its text.

## What is called differently

| Inkscape extension | VectorCraft script |
|---|---|
| Extensions › Text › CSV Label Generator | File › Scripts › CSV Label Generator |
| A field is the **Label** of a text (Object Properties) | A field is the **name** of a text in the Layers panel |
| A layer with the label of a heading fills its texts | A layer or a **group** with the name of a heading fills its texts |
| The page is the label | The **artboard** is the label, and the document has one artboard |
| Preview opens a new document | *Show one row in this document* changes the open document, as one undo step |
| Validate | *Check the CSV file and the label only* |
| Separate files, or one combined sheet | The same two, and new: **one PDF with a page per label** |
| Inkscape renders PNG and PDF | VectorCraft's own export writes PDF, PNG and SVG |

## Things to look at after the move

- **Fonts.** A text set in a generic family such as `sans-serif` is written in VectorCraft's fallback font, with a
  remark in the summary. Choose a real font for those texts.
- **One artboard.** The script wants a document with one artboard, the size of the label.
- **Texts without a label.** In VectorCraft a text nobody named counts under its own words. A caption that reads
  exactly like a CSV heading is filled; give it another name.
- **Check the look.** Two programs do not draw every SVG feature the same way. Look at one exported label before
  you print a batch.

## Where the Inkscape extension went

The extension is no longer part of this repository. Its last state is kept under the tag
[`inkscape-extension-1.0.0`](https://github.com/jbstoker/VectorCraftLabels/tree/inkscape-extension-1.0.0), in the
folder `extension`, with its own tests and wiki pages. It is not maintained there.

Back to [Home](Home.md)
