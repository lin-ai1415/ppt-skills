# Web, Markdown and live decks

## Choose the format

- **Marp** fits text-heavy, version-controlled decks and uncomplicated exports. Use fixed slide breaks and test overflow after rendering. Standard Marp PPTX often uses rendered slide imagery. Check the current CLI's documented conversion modes if text-level editability is requested. [Marp CLI](https://github.com/marp-team/marp-cli)
- **Slidev** fits technical talks with code highlighting, diagrams, presenter mode and Vue components. Keep Markdown and assets together. Validate the web build and any requested exports separately. [Slidev exporting](https://sli.dev/guide/exporting)
- **reveal.js** or self-contained HTML fits interactive layouts. Include keyboard access, usable contrast and reliable navigation. Test its actual viewport and projector size. Bundle assets for offline use when requested and test with networking disabled. For PDF, verify print sizing and the animation state per exported page. [reveal.js PDF export](https://revealjs.com/pdf-export/)
- **Beamer** fits math-heavy or scholarly LaTeX talks. Use a CJK-capable engine and installed fonts for Chinese. Review page breaks, equations, references and overlays. Agree the expected page mapping before combining an overlay PDF with PPTX editing. [Beamer project](https://github.com/josephwright/beamer)
- **Live decks** require the chosen service and a writable destination. If access is unavailable, explain the dependency and continue the work that can be completed from the supplied inputs. Only share the saved presentation with recipients or change permissions when the user requested it. [Google Slides API](https://developers.google.com/workspace/slides/api/guides/overview)

For generated images, diagrams and fonts in browser slides, check that saved and published versions have access to the assets. Keep notes and alt text in an editable form where the target supports them. In live chart workflows, open the saved presentation and compare each chart to its actual linked source.
