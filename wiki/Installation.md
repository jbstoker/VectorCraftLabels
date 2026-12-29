# Installation and upgrades (Inkscape)



## Manual installation (recommended)

Find the **User extensions** directory in Inkscape Preferences → System. The actual path depends on your profile and installation; use the displayed path rather than guessing a platform-specific default.

Create a `csv-labels` subdirectory there and copy these files into it:

- `csv_labels.inx` — native dialog/menu definition.
- `csv_labels.py` — executable Python entry point.
- `csv_labels_core.py` — template and export implementation.

Keep all three together. Restart all Inkscape windows, then look under Extensions → Text → CSV Label Generator. You do not need pip, administrator access, a running web server, or a separate GUI toolkit.

## Script installation

Run the package's `install.py` using an available Python 3 interpreter. Provide `--extensions-dir` and the absolute directory copied from Preferences, for example `python install.py --extensions-dir "C:/Users/you/AppData/Roaming/inkscape/extensions"`. Without `--extensions-dir` the installer installs the VectorCraft script instead.

The installer adds a `csv-labels` subfolder. If it exists, installation stops unless `--replace` is supplied. Upgrades replace only the three known extension files; unrelated files are left alone. Close Inkscape during upgrades and restart afterwards.

## Distribution

The builder (`python build.py`) produces `dist/csv-labels-2.0.0.zip`. It contains the Inkscape extension, the VectorCraft script, the installer, examples, changelog, README, and offline wiki. It intentionally excludes local IDE state, virtual environments, tests, caches, and customer output.

## Uninstall

Close Inkscape and remove only the `csv-labels` folder you installed. Restart Inkscape. Your templates, CSV files, preview copies, and exported documents remain wherever you saved them.

## Compatibility

Actual renderer testing was performed with Windows Inkscape 1.3.2. The implementation uses Python's standard library and an INX descriptor validated against that installed version's schema. Newer Inkscape releases, Linux, and macOS are not claimed as tested. Inkscape 1.2+ and Python 3.9+ are the intended baseline.

PNG/PDF generation needs the Inkscape executable. Discovery checks the explicit Advanced setting, `INKSCAPE_COMMAND`, PATH, the common Windows installation, and the standard macOS application bundle. If discovery fails, choose the executable explicitly. Plain SVG generation does not need a second renderer process.