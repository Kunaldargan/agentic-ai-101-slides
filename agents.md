# Repository Agent Guide

## Purpose

Maintain a compact Markdown-to-slides demo grounded in the supplied Agentic AI
reference material.

## Project Rules

- Treat `interactive-deck/slides.md` as the content source of truth.
- Keep the backend Python standard-library only.
- Update both browser and Python parsing behavior when changing slide syntax.
- Preserve Save & Apply, static compilation, Mermaid, interactive widgets,
  keyboard navigation, themes, and zoom.
- Serve project images only from `assets/`; reject path traversal.
- Recompile root `index.html` after changing slides or the template.
- Attribute exact reference-slide images with source PDF module and page.
- Do not use image generation for an “exact replica”; render the supplied
  source PDF page instead.

## Image Skill

Use [$imagegen](/home/user/.codex/skills/.system/imagegen/SKILL.md) for new,
original, or derivative raster visuals. Save project-bound outputs below
`assets/generated/`, record the prompt and grounding source, and avoid logos,
watermarks, and unverified factual labels.

## Validation

```bash
python3 -m unittest discover -s tests -v
python3 interactive-deck/app.py --port 8765
curl -f http://127.0.0.1:8765/api/slides
curl -f http://127.0.0.1:8765/assets/reference-slides/agentic-workflow-m1-p03.png
```

For a final UI check, load both the Python-served deck and root `index.html` in
headless Chrome and confirm that no `.chart-error` elements appear.
