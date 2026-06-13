# Agentic AI 101

A professional Agentic AI 101 presentation focused on grounded, governed coding-agent delivery.

## Application

The presentation content lives in [`interactive-deck/slides.md`](interactive-deck/slides.md).
The Python application parses that Markdown, serves the deck, and provides a small live editor.
It uses only the Python standard library.

The renderer supports styled prose, tables, fenced code, Mermaid diagrams,
interactive widgets, standard Markdown images, and fenced Chart.js charts.

```bash
python3 interactive-deck/app.py
```

Open `http://127.0.0.1:8000`.

Use **Edit Markdown** and **Save & Apply** to update the structured deck.

Image example:

```md
![Accessible alt text](assets/reference-slides/example.png "Caption")
```

Chart example:

````md
```chart
{
  "type": "bar",
  "title": "Example",
  "labels": ["A", "B"],
  "datasets": [{"label": "Score", "data": [4, 7], "color": "#818cf8"}]
}
```
````

Optional flags:

```bash
python3 interactive-deck/app.py --host 0.0.0.0 --port 8080
```

## GitHub Pages

The repository includes [`.github/workflows/pages.yml`](.github/workflows/pages.yml).
Every push to `main` tests the parser, recompiles the static deck, packages only
`index.html` and `assets/`, and deploys them to GitHub Pages.

The local `references/deeplearning-ai/agentic-ai-public/` source repository is
ignored because it is research material and is not required by the live deck.

One-time repository setup:

1. Open **Settings → Pages**.
2. Set **Source** to **GitHub Actions**.
3. Push the repository changes to `main`, or run **Deploy GitHub Pages**
   manually from the Actions tab.

The expected live URL is:

```text
https://kunaldargan.github.io/agentic-ai-101-slides/
```

GitHub Pages is static. **Save & Apply** stores edits in that browser's local
storage; export `slides.md` and commit it when changes should become permanent.

## References

- [`interactive-deck/lecture_parsed.txt`](interactive-deck/lecture_parsed.txt): parsed text from the IIT Delhi COL772 lecture
- [`references/deeplearning-ai/course-slides`](references/deeplearning-ai/course-slides): five DeepLearning.AI Agentic AI learner slide PDFs
- [`references/deeplearning-ai/agentic-ai-public`](references/deeplearning-ai/agentic-ai-public): public Python/FastAPI research-agent example
- [`references/cisco-live/BRKETI-1008.pdf`](references/cisco-live/BRKETI-1008.pdf): Cisco Live "AI Agents 101" presentation
- [`references/agentic-coding-presentation/README.md`](references/agentic-coding-presentation/README.md): DG1001 practitioner presentation overview

The DeepLearning.AI community team warns that the learner slides are unmaintained and may contain missing topics or incorrect information. Treat them as supporting material, not the final authority.

The deck is visually and narratively inspired by DG1001's professional framing, especially context engineering, governance, quality gates, and critical evaluation. Content claims remain attributed to their sources.
