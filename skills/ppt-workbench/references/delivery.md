# Editable delivery and verification

## Before authoring

Capture four decisions from the brief. Record the audience and action, the target file and renderer, the source or template, and any object types the recipient must be able to edit. Keep an untouched baseline for updates. If a selected template has macros, a signature or an unusual package format, confirm the chosen editing tool preserves the parts the user relies on.

Create one representative detailed slide early. It should include whichever constraint is most likely to fail, such as a Chinese title in the supplied layout, a native chart with data, or an equation. Render it in the destination app before scaling the design across the deck.

## Track evidence and editability

| User asks to change | Build and verify |
| --- | --- |
| Wording, labels or citations | Native text, locatable by slide and object. Reopen and check wrapping, styling and hyperlinks. |
| Chart values | A native chart plus an embedded workbook or an explicitly requested live data source. Edit a sample value in a copy and verify the chart responds in the target app when available. |
| Table cells or diagram labels | Native table cells or text and shapes with usable grouping. Inspect objects individually after reopening. |
| Speaker notes | Text in the actual notes part. Confirm it through the presentation app or inspect the PDF notes export if requested. |
| A reference photo or illustration | Keep the actual image at adequate resolution. Explain when a page is flattened or reconstructions are approximate. |

For a data-led deck, retain a working note for each material figure with source location, relevant period, series and units. Derivations or projections need their assumptions next to the value or in the notes. Add only the requested source files to the deliverables.

## Verify a saved PPTX

Run from the skill directory with Python 3.9 or later.

```bash
python scripts/check_pptx.py report.pptx --expect-slides 12 --json
python scripts/check_pptx.py revised.pptx --against original.pptx --protect 'ppt/slideMasters/*' --protect 'ppt/slideLayouts/*' --protect 'ppt/notesSlides/*'
```

The first check lists slides in presentation order, including hidden slides, and reports representative text shapes, chart references, tables, pictures and notes. Counts identify objects for inspection. Check workbook data, linked content and visual appearance separately. The second command reports exact ZIP-part changes. Use patterns taken from the actual source package. A pattern matching no parts is an error, so omit patterns for content the original lacks. Review changes to targeted slides as well as shared layouts, masters, media and notes when those are in scope. Binary changes caused by an app resaving a deck may be legitimate. Use visual and semantic inspection to decide whether they matter.

## Check that unedited pages render the same

Export the baseline and edited deck using the same app, version, fonts, output settings and page range. Use a PDF export with one page per visible slide. Set page exceptions using **PDF page numbers**, which can differ from PowerPoint slide numbers when slides are hidden. Keep paired source and output files closed during the test.

```bash
python -m pip install PyMuPDF
python scripts/compare_pdfs.py original.pdf revised.pdf --ignore-page 3
```

The default comparison flags any pixel change on each compared page. The optional channel tolerance and maximum changed-pixel ratio support small renderer variation. Use the default first and inspect changed pages before relaxing the thresholds. Page-count or geometry changes warrant review and cannot be passed through a ratio. The comparison supplements manual review of edited pages, text, data, reading order and animation. [PyMuPDF page rendering](https://pymupdf.readthedocs.io/en/latest/page.html#Page.get_pixmap)
