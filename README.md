# Coding Agents, Grounded

A professional Agentic AI 101 presentation focused on grounded, governed coding-agent delivery.

## Application: Python + Markdown

The presentation content lives in [`interactive-deck/slides.md`](interactive-deck/slides.md).
The Python application parses that Markdown, serves the deck, and provides a small live editor.
It uses only the Python standard library.

```bash
python3 interactive-deck/app.py
```

Open `http://127.0.0.1:8000`.

Optional flags:

```bash
python3 interactive-deck/app.py --host 0.0.0.0 --port 8080
```

## References

- [`interactive-deck/lecture_parsed.txt`](interactive-deck/lecture_parsed.txt): parsed text from the IIT Delhi COL772 lecture
- [`references/deeplearning-ai/course-slides`](references/deeplearning-ai/course-slides): five DeepLearning.AI Agentic AI learner slide PDFs
- [`references/deeplearning-ai/agentic-ai-public`](references/deeplearning-ai/agentic-ai-public): public Python/FastAPI research-agent example
- [`references/cisco-live/BRKETI-1008.pdf`](references/cisco-live/BRKETI-1008.pdf): Cisco Live "AI Agents 101" presentation
- [`references/agentic-coding-presentation/README.md`](references/agentic-coding-presentation/README.md): DG1001 practitioner presentation overview

The DeepLearning.AI community team warns that the learner slides are unmaintained and may contain missing topics or incorrect information. Treat them as supporting material, not the final authority.

The deck is visually and narratively inspired by DG1001's professional framing, especially context engineering, governance, quality gates, and critical evaluation. Content claims remain attributed to their sources.
