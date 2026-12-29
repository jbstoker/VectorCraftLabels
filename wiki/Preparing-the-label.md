# Preparing the label

The open document is the label. Two things make it ready: an artboard of the right size, and names on the texts
that change.

## The artboard is the label

Use a document with **one artboard, the size of one label**. The artboard is what each file or page shows, and
what is repeated on a sheet.

- A small label on a large artboard gives pages that are mostly empty. **Object › Artboards › Fit to Artwork
  Bounds** makes the artboard as large as the art. The script remarks on it when the art fills less than a
  quarter of the artboard.
- A document with more than one artboard is refused, because the script could not tell which one is the label.
  Keep the label on one artboard, or copy it to a new document.
- Art outside the artboard is not part of the label.

## Name the texts that change

Open the **Layers** panel and rename each text object that changes to a CSV heading.

| In the Layers panel | What is filled |
|---|---|
| A text named `Name` | That text, with the cell under `Name` |
| Several texts named `Name` | All of them, each with the same cell. Handy for a label with a front and a back |
| A group or layer named `Description` | Every text in it, also in groups inside it |
| A text nobody named, which reads `Price` | That text. VectorCraft shows a text without a name under its own words, and those words count as its name |

### The rules, exactly

- A name and a heading match when they are the same, letter for letter. Spaces before and after do not count.
- With **Ignore capitals** on, `name`, `Name` and `NAME` are the same.
- A text's own name comes first. A text named `Price` inside a group named `Description` gets the price.
- When a text has no heading as its name, the nearest group or layer around it that has one decides.
- A CSV heading that no text is named after is not an error. The summary lists those headings, so you notice a
  typing error.
- Texts that match nothing stay as they are. So do all shapes, images and other art.

### Captions that must stay

A text that nobody named counts under its own words. A caption that reads exactly `Price` would therefore be
filled by the heading `Price`. Give such a caption another name in the Layers panel, for example `Price caption`,
or write it differently (`Price:`).

### Only some of the texts

Turn on **Only the selected objects** to fill only what is selected: the selected texts, and the texts in selected
groups and layers. The whole label is still exported; texts that are not selected keep their own text.

## What happens to a text

- **Place, font, size, color and alignment stay.** Only the words change. A centered text stays centered around
  the same point.
- **One style per text.** A replaced text takes the style of its first character. A text in which one word is
  bold becomes one style. Use two text objects when two styles are needed.
- **Point type grows** with the text. Check your longest value with *Show one row in this document*.
- **Area type keeps its frame.** When a value does not fit, the rest is not shown; the summary and the report tell
  which text in which row no longer fits.
- **Line breaks** in a CSV cell become line breaks in the text.
- **An empty cell** empties the text, unless you choose otherwise under *Empty cells* in
  [the dialog](The-dialog.md).

Text is not made smaller to fit. Leave room for the longest value, or shorten the value in the CSV file.

## Other art

- **Locked** objects are part of the label and are on every label. A locked text is filled like any other.
- **Hidden** objects and layers stay hidden and are not exported.
- Use fonts that are installed. When a font is missing, VectorCraft writes the text in a fallback font and the
  summary says so.

## A checklist

1. One artboard, as large as the label.
2. Every text that changes has the name of a CSV heading.
3. Captions that stay do not read exactly like a heading.
4. **Check the CSV file and the label only** lists the headings you expect after *Fills:*.
5. **Show one row in this document** looks right for the row with the longest texts.

Next: [Preparing the CSV file](Preparing-the-CSV-file.md)
