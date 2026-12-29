# Quick start

Ten minutes with the example that comes with the script. You need the script installed
([Installation](Installation.md)) and the two example files from the repository:

- [`examples/template.svg`](https://github.com/jbstoker/VectorCraftLabels/blob/main/examples/template.svg): a
  product label of 90 × 55 mm
- [`examples/labels.csv`](https://github.com/jbstoker/VectorCraftLabels/blob/main/examples/labels.csv): three
  products

## 1. Open the label

Open `template.svg` in VectorCraft. The label has three placeholder texts: *Product name*, *Description* and
*Price*.

![The example label with its placeholder texts](https://raw.githubusercontent.com/jbstoker/VectorCraftLabels/main/images/template.png)

Look at the Layers panel. The text *Product name* is called `Name`, the price is called `Price`, and the
description sits in a group called `Description`. Those are the headings of the CSV file:

```csv
Name,Description,Price
Lavender Soap,Handmade botanical soap,€5.50
Citrus Soap,"Orange, lemon & sunshine",€6.00
Gift Set,"Three soaps
Wrapped with care",€15.00
```

The line *THE LITTLE SOAP SHOP* has no such name, so it stays the same on every label.

## 2. Start the script and pick the CSV file

Choose **File › Scripts › CSV Label Generator**. Click **Choose…** next to *CSV file* and pick `labels.csv`. The
dialog comes back with the path filled in.

![The dialog](https://raw.githubusercontent.com/jbstoker/VectorCraftLabels/main/images/dialog.png)

## 3. Check

Choose **Check the CSV file and the label only** and click **Run**. The summary reads:

```
The CSV file and the label fit together.
3 row(s), 3 text field(s).

Fills: Price, Description, Name
```

Nothing was changed and nothing was written. This is the place to find a heading with a typing error before you
export a hundred labels.

## 4. Look at one row

Start the script again. Choose **Show one row in this document**, type `3` as the row and click **Run**. The label
now shows the gift set, with the description on two lines, as in the CSV file.

Choose Edit › Undo once. The placeholder texts are back.

## 5. Export

Start the script once more.

1. Choose **Export the labels**.
2. Set *Output* to **One sheet with all labels** and *Format* to **PNG**.
3. Click **Choose…** next to *Folder* and pick a folder.
4. Set *Sheet* to `3` columns.
5. Click **Run**.

The summary tells where the file is: a new folder `labels-001` in the folder you picked, with
`labels-sheet.png` and `report.json` in it.

![The exported sheet](https://raw.githubusercontent.com/jbstoker/VectorCraftLabels/main/images/labels-sheet.png)

Your document still shows the placeholder texts, and Edit › Undo has nothing new on it.

## 6. Try the other outputs

- **One file per label** with the file name `{Name}` gives `Lavender Soap.pdf`, `Citrus Soap.pdf` and
  `Gift Set.pdf`.
- **One PDF, a page per label** gives `labels-pages.pdf` with three pages.

Each export gets its own folder: `labels-002`, `labels-003`, and so on.

Next: [Preparing the label](Preparing-the-label.md) for your own design.
