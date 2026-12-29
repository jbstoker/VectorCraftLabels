# Development and verification



## Architecture (Inkscape)

- `extension/csv_labels.inx`: native dialog with Data, Output, and Advanced pages.
- `extension/csv_labels.py`: argparse adapter accepting Inkscape selection IDs, document filename, and INX arguments. Uses `DOCUMENT_PATH` for relative image resolution. Returns empty stdout so the source is not modified.
- `extension/csv_labels_core.py`: standard-library XML/CSV engine, text bindings, cloned document generation, contact-sheet layout, filename safety, asset embedding, subprocess renderer, and manifest output.
- `install.py`: installer for both versions, guarded updates. `--extensions-dir` selects the Inkscape extension.
- `build.py`: distribution ZIP builder.
- `tests/test_labels.py`: unittest suite for the Inkscape extension, isolated temporary outputs, optional real renderer coverage.

No inkex runtime dependency is needed. Inkscape supplies Python for extension execution; the core can also run in a normal interpreter. No shell commands are constructed from CSV values: subprocess calls use argument lists.

## Commands (PowerShell, from the project folder)

```powershell
python -m unittest discover -s tests -v
$env:TEST_INKSCAPE = 'C:/Program Files/Inkscape/bin/inkscape.exe'
python -m unittest discover -s tests -v
python build.py
```

Example headless validation with Inkscape's own Python:

```powershell
& 'C:/Program Files/Inkscape/bin/python.exe' extension/csv_labels.py examples/template.svg '--csv=examples/labels.csv' '--action=validate'
```

Run the entry point with `--help` for all parameters. For exporting, pass `--action=export`, an existing absolute `--output-dir`, `--mode=separate` or `--mode=combined`, and `--format=svg`, `png`, `pdf`, or `all`. For headless preview, add `--open-preview=false`. Repeat `--id` to supply multiple selected IDs and use `--scope=selected`.

## Automated coverage

Tests exercise delimiter/encoding basics, malformed CSV, Unicode and multiline text, matching precedence and selection, empty cells, safe names, duplicate rejection, immutability, combined IDs/references, image embedding, previews, validation, renderer failure cleanup, the command-line adapter, and installer collision handling. Real renderer tests generate both separate and combined SVG/PNG/PDF and check file signatures/XML validity.

INX can also be checked with lxml against the schema bundled at `C:/Program Files/Inkscape/share/inkscape/extensions/inkex/tester/inkscape.extension.rng`. lxml is only used for this verification via Inkscape's bundled interpreter; it is not a dependency of the extension.

## Manual UI acceptance checklist

Automated rendering is not a substitute for these interactive checks:

1. Install from the ZIP into a disposable user-extension profile; restart Inkscape and locate the menu item.
2. Open the example SVG and select the example CSV using the native file picker.
3. Apply Preview and verify the new document opens, while the original remains unchanged.
4. Preview record 3 and inspect multiline description, euro symbol, alignment, and all artwork.
5. Select only the Name text, choose selected scope, and verify other text remains unchanged.
6. Select the Description layer and verify its child text is bound.
7. Export all formats, separately and combined; inspect the resulting PDF and PNG visually.
8. Edit a template field, preview again, and verify unsaved Inkscape document content is used.
9. Test a relative linked image from a saved document, a missing font, and intentionally overlong text.
10. Repeat on every claimed supported OS/Inkscape release before expanding compatibility claims.

The implementation session verified the descriptor, Python code, installer, ZIP, and actual renderer outputs. Interactive menu clicks, visual typography approval, and cross-platform behavior remain manual acceptance work.

## Maintenance notes

Keep customer files, local IDE settings, credentials, and generated documents out of commits. Use synthetic examples. Do not add dependencies silently. Changes to field matching should add tests for nested groups and explicit child overrides; changes to combined output should cover both ID uniqueness and rendered results. Never test cleanup against an existing user output directory: use a newly created temporary directory.

## VectorCraft script

`vectorcraft/csv-label-generator.js` is one file without dependencies. VectorCraft runs it from File › Scripts; it talks to the program through `vc.run(command, parameters)` and builds its dialog with ScriptUI.

How it works:

- **CSV**: the script reads the file itself and has its own parser, because VectorCraft's data-set import reads commas and tabs only. A file with a byte order mark arrives already decoded (VectorCraft does that in every encoding setting, which shows as fewer characters than bytes); other files arrive as bytes and are decoded in the script.
- **Fields**: `document.inspect` gives the layer tree. A text is a field when its name, or the name of the nearest group or layer around it, is a heading.
- **One file per label**: per row one `command.batch` with `discard: true`: set the texts, export, and VectorCraft takes the edits back.
- **One PDF or one sheet**: fill the label and copy the artboard with its art (`artboard.duplicate`) once per row; for a sheet lay the artboards in a grid (`artboard.rearrange`) and put one artboard around the grid as the page. Then `app.undo()` takes back every step. `app.undo()` only undoes the run's own edits, so the person's undo list is safe.
- **Show one row**: plain `text.setText` calls. A run is one undo step.
- **Dialogs**: a file picker or a message cannot open from inside a button's handler. So the Choose… buttons close the dialog with their own result code, the picker opens, and the dialog is shown again with its values kept.
- **Files**: a script may read where a person allowed it (`File.openDialog`) and write where a person allowed it (`Folder.selectDialog`), and always in `Folder.userData`, where the settings of the last run are kept.
- **The engine** has ES5's library: `String.fromCodePoint`, `Array.prototype.includes` and `String.prototype.padStart` do not exist. `let` runs, but VectorCraft's own check (**Check Script…**, or the `script.check` command) reports it as newer syntax, so the script uses `var` and `const` and passes that check without remarks.

### Tests

`tests/test_vectorcraft.py` runs the script through `vectorcraft-cli run`, which works without a window and does not touch a VectorCraft that is open. Settings go in as arguments (`vc.args`); dialogs are answered with `answers` of `script.run`, by control name. The tests copy the script and their CSV files to `tests/work`, because a script without a person may read only its own folder, and they export to the data folder VectorCraft keeps for that copy. Both are removed afterwards.

Covered: field matching (names, groups and layers, selection, capitals), delimiters, encodings with and without byte order mark, quoted and multi-line cells, malformed CSV files, empty cells, file names, row ranges, all three outputs in all formats, locked and hidden art, that an export leaves the document and earlier edits alone, refused settings, and the dialog: running, changing settings, a wrong value, the Choose… buttons, cancel and remembered settings.

Not covered by the tests, check by hand after a change to the dialog:

1. The script is listed in File › Scripts and its dialog opens and looks right.
2. Choose… opens the file picker and the folder picker, VectorCraft asks for permission, and the dialog comes back with the choice shown.
3. Show one row changes the label, and Edit › Undo takes it back in one step.
4. An export writes to the chosen folder, and the undo list is as before.
5. The second run starts with the settings of the first.
