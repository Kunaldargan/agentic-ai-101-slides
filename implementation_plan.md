# Markdown Slide Renderer Enhancement

## Goal

Provide a small Python and Markdown demo that turns `interactive-deck/slides.md`
into structured slides with styled prose, images, Mermaid diagrams, code,
Chart.js charts, and interactive widgets. Editing remains an explicit
**Save & Apply** workflow.

## Architecture

- `interactive-deck/app.py` parses slide metadata, serves JSON APIs, saves
  Markdown, safely serves repository assets, and compiles the static root
  `index.html`.
- `interactive-deck/templates/index.html` contains the browser renderer,
  styling, Mermaid and Chart.js integration, editor, and interactive widgets.
- `interactive-deck/slides.md` is the single source of presentation content.
- `assets/reference-slides/` contains exact PNG renders of selected supplied
  reference PDF pages. Captions identify the source module and page.

## Markdown Interfaces

Images use standard Markdown with an optional caption:

```md
![Accessible alt text](assets/reference-slides/example.png "Caption")
```

Charts use a fenced `chart` block. Only `bar` and `line` types are accepted.
The allowlisted keys are `type`, `title`, `labels`, `datasets`,
`xAxisLabel`, and `yAxisLabel`.

```chart
{
  "type": "bar",
  "title": "Example",
  "labels": ["A", "B"],
  "datasets": [{"label": "Score", "data": [4, 7], "color": "#818cf8"}],
  "xAxisLabel": "Group",
  "yAxisLabel": "Score"
}
```

## Grounded Asset Strategy

- Exact replicas are rendered directly from the supplied local reference PDFs;
  they are not regenerated or redrawn.
- Each integrated image includes a source-page caption.
- Data-heavy comparisons remain code-native charts so values stay readable.
- `$imagegen` is reserved for future original or derivative raster assets where
  exact source fidelity is not required.

## Acceptance Criteria

- Save & Apply renders images, charts, Mermaid, code, tables, and widgets.
- Invalid chart JSON displays an error card without breaking the slide.
- Unsafe image URLs are rejected.
- The Python server serves only valid files below `/assets/` and rejects
  traversal.
- The compiled root `index.html` works as a static GitHub Pages artifact.
- Standard-library tests pass and a headless browser smoke test reports no
  renderer errors.
