---
name: ppt-workbench
description: Create, edit, convert, and review presentations, including editable PowerPoint PPTX, template updates, Markdown or HTML slides, image-first decks, academic defenses, pitch decks, speaker notes, and slide quality checks. Use for PPT、演示文稿、幻灯片、答辩、路演、套模板、逐页改稿、图片转可编辑 PPT.
license: MIT
---

# PPT Workbench

Follow the user's format, template, audience and delivery channel. When the user writes in Chinese and does not choose another language, draft the presentation in Chinese. Keep names, technical notation and cited wording in their source language when appropriate.

## Choose the deliverable

- For editable PowerPoint or changes to an existing PPTX, use the host's native presentation tools when available, or author locally with PptxGenJS or python-pptx. Read [PowerPoint authoring and editing](references/powerpoint.md) for template preservation, editable charts and package checks.
- For browser slides, Markdown source, Beamer, or a live deck in Google Slides, Canva or Feishu, use [Web, Markdown and live decks](references/web-and-cloud.md). If the user simply requests a PPT and provides an existing PPTX, keep that format.
- For image-first slides, PDF or screenshot conversion, and visual quality checks, read [Visual production and conversion](references/visual-and-qa.md).
- For academic talks, engineering reports, defenses, investor or business decks, read [Editorial workflows](references/editorial.md) alongside the format reference.

## Build the deck

1. Identify the desired outcome, audience, time or slide count, source material and which objects the user wants to edit. Reuse supplied dimensions and styles. When a routine choice is open, make a reversible choice and mention it if it affects delivery.
2. Structure the narrative as slide-sized claims, each with appropriate support. Record sources while extracting quantitative or technical claims. Preserve source units, periods, baselines and definitions. Put citations near the claim or in the speaker notes as appropriate.
3. Build in the target format with the requested editable objects represented natively where practical. Preserve structure and content outside the requested edit. Keep track of conversion loss, such as effects, text editability or live chart links.
4. Render the saved deck and inspect all slides. Use full-size review for dense tables, charts, converted slides and edited template layouts. Verify page order, notes, editable objects, chart data, Chinese glyphs, wrapping and linked assets against the brief.
5. Deliver the requested files. State which edits or conversions were verified and mention material limitations that affect reuse. Include the editable source or extra exports when requested.

For a PPTX, run `python scripts/check_pptx.py your-deck.pptx` from this skill directory to verify ZIP integrity, XML parsing and internal relationships. Use a renderer to verify the visible slides.
