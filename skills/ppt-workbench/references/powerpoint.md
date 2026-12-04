# PowerPoint authoring and editing

## Authoring

- Use editable text boxes, shapes, tables and native charts for data and labels meant to change. Use images for photographs, complex approved artwork or deliberately fixed backgrounds. Treat editable body text, editable labels and a chart backed by editable data as separate requirements.
- Use the host's presentation workflow if it can satisfy the output. Otherwise, use [PptxGenJS](https://gitbrent.github.io/PptxGenJS/) for code-driven layout and charts or [python-pptx](https://python-pptx.readthedocs.io/) for working with an existing deck in Python. Confirm the selected library supports the objects and editing fidelity the task requires.
- Set layout dimensions from the source template or brief. For a new widescreen talk, 16:9 is a reasonable starting point. For Chinese, select a rendering environment with a suitable CJK font. Verify the font is present on the export system and the target can access it or has a usable fallback.
- Treat legacy binary `.ppt` as a separate input. Use a renderer or editor that can open it and save a working OOXML copy if conversion fits the request. Verify the copy against the original. For macro-enabled files, check which format and application preserve the VBA project and signatures before editing.
- Save source data in embedded or linked chart workbooks as requested. Check series values, ordering, units, axis scale, missing values and number formats against the source. Verify static raster parts actually belong to the intended chart or slide.

## Editing a supplied deck

1. Inventory slide order and sizes, masters and layouts, theme colors and fonts, background images, notes, transitions and animations. Note requested pages and objects. Work from a copy.
2. For text replacement match the paragraph as a whole. A Chinese phrase or other visible string may span formatted runs. Replace the affected range while preserving formatting, hyperlinks and nearby runs. Keep separate paragraphs, line breaks and list levels.
3. Use high-level APIs when they preserve the original structure. For changes those APIs cannot represent, edit only the intended OOXML package parts. Reuse established relationship IDs where possible. If a new part is needed, update relationships and content types together. Check for shared assets and charts before replacing their bytes.
4. Preserve objects outside scope, particularly master/layout relationships, source notes, alternate images, embedded workbooks, hyperlinks and timing trees. Reopen the output and render before and after. Compare changed slides against the brief and unchanged slides against their source.
5. To verify a PowerPoint conversion, inspect actual types in the file and open representative slides in the target application when available. Preserve or report lost notes, editable equations, fonts, charts, animations and SmartArt as applicable.

For exact part comparisons and same-renderer PDF comparisons, use [Editable delivery and verification](delivery.md).

[PowerPoint Open XML structure](https://learn.microsoft.com/en-us/office/open-xml/presentation/structure-of-a-presentationml-document) and [PptxGenJS chart guide](https://gitbrent.github.io/PptxGenJS/docs/api-charts/).
