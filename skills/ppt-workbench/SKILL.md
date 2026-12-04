---
name: ppt-workbench
description: Create, edit, convert, and verify presentations, including editable PowerPoint PPTX, template updates, Markdown or HTML slides, paper talks, pitch decks, slide reconstruction and speaker notes. Use for PPT、幻灯片、答辩、路演、套模板、逐页改稿、图片转可编辑 PPT or 演示文稿质检.
license: MIT
---

# PPT Workbench

Follow the user's format, template, audience and delivery channel. Match the user's language unless the brief specifies another. Keep technical notation and citations in their source language when needed.

## Choose a workflow

- Use [PowerPoint authoring and editing](references/powerpoint.md) for new PPTX, template edits, charts, tables, notes and preserving existing objects. Choose the host's native presentation workflow or a local library based on the required editability and template fidelity.
- Use [Web, Markdown and live decks](references/web-and-cloud.md) for browser slides, Markdown, Beamer or a requested cloud service. For an existing PPTX, retain the format unless the user asks for a conversion.
- Use [Visual production and conversion](references/visual-and-qa.md) for image-first output or editable rebuilding from screenshots and PDFs.
- Use [Editorial workflows](references/editorial.md) for academic, engineering, business and investor decks.
- Read [Editable delivery and verification](references/delivery.md) when the user needs native objects, preservation of specific content, or a review of an existing deck. It includes commands for structural inspection, baseline comparison and rendered-page comparison.

## Build and deliver

1. Identify the audience, decision or teaching goal, time or slide count, source material and what must remain editable. For a template update, record which slides and objects may change and keep the original as a baseline.
2. Plan one takeaway per slide with the supporting exhibit, if any. Trace material figures to their original source and preserve units, baselines and time periods. For a dense or unfamiliar template, prototype its hardest slide before building the full deck.
3. Build in the target format. Keep text, tables or data-backed charts native when the recipient needs to edit them. Include speaker notes in the actual notes area when requested.
4. Open and render the saved deck in the destination renderer when available. Review all pages at overview scale and dense or changed pages at presentation size. For a PPTX, use `scripts/check_pptx.py` to inspect slide order and package references. When preserving unedited pages matters, compare both package parts and rendered PDFs with the baseline.
5. Deliver the requested formats and report what was actually checked. Mention any visual, data or editing constraints that affect reuse. Supply separate source files when requested or needed to edit the deliverable.
