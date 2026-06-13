import importlib.util
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("deck_app", ROOT / "interactive-deck" / "app.py")
APP = importlib.util.module_from_spec(SPEC)
assert SPEC.loader
SPEC.loader.exec_module(APP)


class SlideParserTests(unittest.TestCase):
    def test_preserves_images_code_mermaid_and_chart_blocks(self):
        markdown = """# Slide: Rich slide
## category: Demo

![Alt](assets/reference-slides/example.png "Caption")

```python
print("---")
```

```mermaid
flowchart LR
A --> B
```

```chart
{"type":"bar","labels":["A"],"datasets":[{"label":"Score","data":[1]}]}
```
---
# Slide: Next
Body
"""
        slides = APP.parse_slides(markdown)
        self.assertEqual(2, len(slides))
        body = slides[0]["bodyMarkdown"]
        self.assertIn("![Alt]", body)
        self.assertIn("```python", body)
        self.assertIn("```mermaid", body)
        self.assertIn("```chart", body)
        self.assertIn('print("---")', body)

    def test_extracts_controls_and_parts(self):
        markdown = """# Slide: Parts
[button: run_demo | label="Run demo"]
## part: 1
First
## part: 2
Second
"""
        slide = APP.parse_slides(markdown)[0]
        self.assertEqual(["First", "Second"], slide["parts"])
        self.assertEqual("run_demo", slide["controls"][0]["name"])


class AssetPathTests(unittest.TestCase):
    def test_resolves_existing_asset(self):
        path = APP.resolve_asset_path(
            "/assets/reference-slides/agentic-workflow-m1-p03.png?cache=1"
        )
        self.assertIsNotNone(path)
        self.assertTrue(path.is_file())

    def test_rejects_traversal_and_missing_assets(self):
        self.assertIsNone(APP.resolve_asset_path("/assets/../interactive-deck/slides.md"))
        self.assertIsNone(APP.resolve_asset_path("/assets/%2e%2e/interactive-deck/slides.md"))
        self.assertIsNone(APP.resolve_asset_path("/assets/reference-slides/missing.png"))


if __name__ == "__main__":
    unittest.main()
