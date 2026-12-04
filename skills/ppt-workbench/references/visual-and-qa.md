# Visual production and quality checks

## Image-first slides and reconstruction

- When the deliverable is a set of hero images or flattened slides, maintain slide dimensions and a consistent visual system. If precise text matters, keep it as native text layered over rendered artwork. Verify any text baked into images at full output size.
- For a supplied slide image or PDF, inventory text, figures, colors, shapes, chart values and reference geometry. Rebuild text and simple geometry natively. Trace complex diagrams only when editability or the brief justifies it. Keep image regions as assets when needed and state which parts remain raster.
- Treat text extraction or OCR as a draft. Check symbols, subscripts, Chinese glyphs and image/chart text against the source. Request missing chart data if the user needs an editable chart with exact numbers.

## Review saved outputs

1. Open or render the saved artifact with PowerPoint, LibreOffice or the format's own renderer. Prefer the destination application for high-fidelity template edits. Be aware that alternate renderers can differ on fonts, masters and effects.
2. Verify all pages at montage scale, then inspect each page where small labels, charts or conversion fidelity matter at full size. Check overflow, clipping, accidental overlaps, thin lines, alignment, margins, image crop and legibility. Review the cover, appendix and transitions between sections.
3. Verify the actual output includes the requested file type, intended page order, editable objects, exact data values, notes, citations and hyperlinks. For PowerPoint, a package integrity pass is available in the skill's `scripts/check_pptx.py`.
4. Correct issues in the editable source, render again, and recheck affected pages. If visual rendering is unavailable, state what was verified structurally and what still needs visual verification.
