# Designing templates and selecting fields

## Matching order

For each regular text object, the engine uses its own matching Label first. If enabled, its matching SVG ID is another explicit match. Otherwise it inherits the nearest matching containing group/layer field. The match is against trimmed CSV headings; matching is case-sensitive unless Ignore case is checked.

A matching child label overrides an inherited parent field. Unmatched group names do not cancel inherited matches. Definitions, symbols, and metadata are not searched for fields. A clone is not an independently editable text field: bind the original text or unlink the clone first.

The Label is Inkscape's human-readable object label, not necessarily its SVG `id`. Use Inkscape's object properties or layer naming interface to name it. For example, use `Name` in both the spreadsheet heading and the text object's Label.

## Layer/group matching

If a layer named `Address` contains three text objects without their own matching labels, all three receive the entire Address value. The engine does not divide that value between objects. For multiple address lines, use one multiline CSV cell and one text object, or separate headings such as `Street`, `City`, and `Postcode`.

Do not put a static title such as "Price:" in a `Price`-labelled group unless you intend it to be replaced too. Put static art in a separate group or give only the intended text object the field label.

## Selection scope

Select the text objects, groups, or layers in Inkscape before opening the extension. Choose **Only selected text / groups / layers**. Selecting a group includes its descendant text. A text object can still inherit its field name from a parent that was not selected. Empty selection is an error rather than silently exporting everything.

Selection controls which text is personalized, not what artwork is exported. The full template page is always retained. Hidden objects stay hidden and selected locked layers are not automatically unlocked.

## Typography

The engine retains the outer text object's attributes (position, transform, anchor, and style), and uses the first tspan's style for replacement spans. Existing runs are removed. Each newline creates a new tspan, with subsequent baselines separated by 1.2 em.

Rich formatting, per-character kerning/rotation, and special nested span layouts are not preserved as rich text. Use uniformly styled fields and simple x/y positioning for predictable results. Text anchored at the center or end retains that alignment.

There is no measured automatic fitting or overflow detection. Preview the longest names and descriptions. If they overflow, enlarge the field, reduce its font size in the template, or shorten the data. Check installed fonts and PDF appearance on the machine doing the export.

Matched legacy flowed text and text-on-path are rejected with an actionable error. Convert to regular text, not outlines: outlined letters are paths and cannot receive CSV text. Modern SVG text with shape-inside relies on Inkscape's rendering and should be visually checked.

## Artwork and page geometry

Use a single-page SVG template with an explicit page size. All visible page artwork is exported; art outside the page is outside the PNG/PDF export area. Combined sheets need positive page dimensions in px, mm, cm, in, pt, or pc and preserve each template's viewBox.

Local image links are embedded in generated copies. Save the template first so relative image paths can be resolved through Inkscape's document path. Remote links must be embedded manually first. Fonts are not bundled. External stylesheets and arbitrary linked SVG resources are not packaged automatically.

Combined output duplicates the page in nested SVG viewports, adds a layer per record, prefixes IDs, and rewrites common fragment/paint references. Prefer inline styles: document-wide CSS selectors can affect other records. Scripts, animation, exotic references, and external CSS are outside the supported template workflow.