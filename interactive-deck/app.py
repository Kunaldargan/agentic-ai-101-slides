#!/usr/bin/env python3
"""Serve the grounded Agentic AI deck from Markdown using only Python."""

from __future__ import annotations

import argparse
import json
import mimetypes
import re
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlsplit


BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent
ASSETS_DIR = ROOT_DIR / "assets"
SLIDES_PATH = BASE_DIR / "slides.md"
TEMPLATE_PATH = BASE_DIR / "templates" / "index.html"
MAX_SAVE_BYTES = 1_000_000
CONTROL_PATTERN = re.compile(
    r"^\[button:\s*([a-zA-Z0-9_-]+)\s*\|\s*label=(?:\"([^\"]+)\"|'([^']+)'|([^\]]+))\]$"
)


def resolve_asset_path(request_path: str) -> Path | None:
    """Resolve an /assets request without allowing traversal outside assets."""
    decoded_path = unquote(urlsplit(request_path).path)
    if not decoded_path.startswith("/assets/"):
        return None

    candidate = (ROOT_DIR / decoded_path.lstrip("/")).resolve()
    try:
        candidate.relative_to(ASSETS_DIR.resolve())
    except ValueError:
        return None
    return candidate if candidate.is_file() else None


def parse_slides(markdown: str) -> list[dict[str, Any]]:
    """Parse the deliberately small slide-oriented Markdown format.

    Supports multi-part slides via ``## part: N`` markers.  When a slide
    contains part markers its body is split into a ``parts`` list so the
    frontend can render part-navigation tabs.
    """
    slides: list[dict[str, Any]] = []

    # Split on --- but not inside fenced code blocks
    def split_slides(md: str) -> list[str]:
        result: list[str] = []
        current: list[str] = []
        in_fence = False
        for line in md.strip().splitlines():
            stripped = line.strip()
            if stripped.startswith("```"):
                in_fence = not in_fence
            if not in_fence and stripped == "---":
                result.append("\n".join(current))
                current = []
            else:
                current.append(line)
        if current:
            result.append("\n".join(current))
        return result

    blocks = split_slides(markdown)

    for index, block in enumerate(blocks):
        slide: dict[str, Any] = {
            "id": f"slide-{index + 1}",
            "title": f"Slide {index + 1}",
            "category": "Agentic AI 101",
            "subtitle": "",
            "source": "",
            "takeaway": "",
            "bodyMarkdown": "",
            "parts": [],
            "controls": [],
        }
        body: list[str] = []
        current_part: int | None = None
        part_bodies: dict[int, list[str]] = {}

        for raw_line in block.splitlines():
            line = raw_line.strip()
            metadata = {
                "# Slide:": "title",
                "## category:": "category",
                "## subtitle:": "subtitle",
                "## source:": "source",
                "## takeaway:": "takeaway",
            }
            matched_metadata = False

            for prefix, key in metadata.items():
                if line.startswith(prefix):
                    slide[key] = line.removeprefix(prefix).strip()
                    matched_metadata = True
                    break

            if matched_metadata:
                continue

            # Detect part markers: ## part: 1, ## part: 2, etc.
            if line.startswith("## part:"):
                try:
                    current_part = int(line.removeprefix("## part:").strip())
                    part_bodies.setdefault(current_part, [])
                except ValueError:
                    pass
                continue

            control_match = CONTROL_PATTERN.match(line)
            if control_match:
                label = next(value for value in control_match.groups()[1:] if value)
                slide["controls"].append(
                    {"type": "button", "name": control_match.group(1), "label": label.strip()}
                )
                continue

            if current_part is not None:
                part_bodies[current_part].append(raw_line)
            else:
                body.append(raw_line)

        if part_bodies:
            slide["parts"] = [
                "\n".join(part_bodies[k]).strip()
                for k in sorted(part_bodies)
            ]
            # bodyMarkdown shows part 1 by default
            slide["bodyMarkdown"] = slide["parts"][0] if slide["parts"] else ""
        else:
            slide["bodyMarkdown"] = "\n".join(body).strip()

        slides.append(slide)

    return slides


def action_logs(action: str) -> list[str]:
    """Return short, source-grounded demonstrations used by interactive slides."""
    actions = {
        "compare_policy": [
            "[pipeline] Step 1: retrieve docs  →  Step 2: inject into prompt  →  Step 3: generate answer",
            "[pipeline] Same fixed sequence every time, regardless of what the environment returns.",
            "",
            "[agent] Observe: test_total FAILED — expected 120, received 100.",
            "[agent] Policy π(state) → action: inspect the failed assertion in test_pricing.py:L42.",
            "[agent] Observe: discount applied AFTER tax instead of before.",
            "[agent] Policy π(state) → action: edit src/pricing.py to apply discount first.",
            "[agent] Observe: pytest PASS (1 test).",
            "[agent] Policy π(state) → action: stop and report the diff.",
            "",
            "[result] The pipeline followed a fixed program.",
            "[result] The agent followed a policy — each observation changed the next action.",
        ],
        "run_reflection": [
            "[coder] Task: write a function to parse ISO dates from mixed-format strings.",
            "[coder] Draft V1:",
            "  def parse_date(s):",
            "      return datetime.strptime(s, '%Y-%m-%d')",
            "",
            "[critic] Bug: only handles one format. Input 'Jan 5, 2025' will raise ValueError.",
            "[critic] Suggestion: try multiple formats with fallback, or use dateutil.parser.",
            "",
            "[coder] Draft V2:",
            "  from dateutil import parser",
            "  def parse_date(s):",
            "      return parser.parse(s).date()",
            "",
            "[execute] parse_date('2025-01-05')  → 2025-01-05  ✓",
            "[execute] parse_date('Jan 5, 2025') → 2025-01-05  ✓",
            "[execute] parse_date('05/01/2025')  → 2025-01-05  ✓",
            "",
            "[result] Reflection caught a single-format bug that zero-shot missed.",
        ],
        "simulate_mcp": [
            "[mcp] Discovering tools via Model Context Protocol...",
            "[mcp] Server: weather-service  →  tools: [get_forecast, get_current_temp]",
            "[mcp] Server: calendar-service →  tools: [check_calendar, make_appointment]",
            "",
            "[user] What's the weather in Auckland and do I have any meetings tomorrow?",
            "",
            "[llm] Tool call 1: get_current_temp(location='Auckland')",
            "[tool] → { \"temp_c\": 14, \"condition\": \"Partly cloudy\" }",
            "",
            "[llm] Tool call 2: check_calendar(date='2026-06-13')",
            "[tool] → { \"meetings\": [\"10:00 AM - Team standup\", \"2:00 PM - Design review\"] }",
            "",
            "[llm] It's 14°C and partly cloudy in Auckland. Tomorrow you have two meetings:",
            "       10:00 AM Team standup and 2:00 PM Design review.",
            "",
            "[result] Two different MCP servers, discovered automatically, called via standard protocol.",
        ],
        "run_grounded_loop": [
            "[plan] Task: Which month had the highest hot chocolate sales?",
            "[plan] Available tools: filter_rows, get_column_max, get_column_mean, sum_rows",
            "[plan] Tool-based approach would need 12× filter + 12× sum + 1× compare = 25 steps!",
            "",
            "[plan] Using code execution instead:",
            "  import pandas as pd",
            "  df = pd.read_csv('coffee_sales.csv', parse_dates=['date'])",
            "  hc = df[df['coffee_name'] == 'Hot Chocolate']",
            "  monthly = hc.groupby(hc['date'].dt.month)['price'].sum()",
            "  print(f'Best month: {monthly.idxmax()} with ${monthly.max():.2f}')",
            "",
            "[execute] Best month: 12 with $847.50",
            "",
            "[result] Code-based planning: 1 step. Tool-based planning: 25 steps.",
            "[result] Research confirms code execution outperforms tool-based planning across models.",
        ],
        "simulate_multiagent": [
            "[manager] Task: Create a summer marketing campaign for sunglasses.",
            "[manager] Planning with 3 agents: researcher, graphic_designer, writer",
            "",
            "[manager → researcher] Research current sunglasses trends and competitor offerings.",
            "[researcher] Searching web... analyzing competitors...",
            "[researcher → manager] Key trends: oversized frames, sustainable materials, retro aviators.",
            "                        Competitors: RayBan dominates premium; Warby Parker owns D2C.",
            "",
            "[manager → graphic_designer] Create ad imagery based on research: retro + sustainable theme.",
            "[graphic_designer] Generating visuals... creating data charts...",
            "[graphic_designer → manager] 5 ad concepts + 3 data visualizations ready.",
            "",
            "[manager → writer] Write campaign copy using research and visuals.",
            "[writer] Drafting headlines, social copy, and landing page text...",
            "[writer → manager] Campaign copy ready: 'See Tomorrow, Sustainably.'",
            "",
            "[manager] Reviewing all deliverables... campaign package assembled.",
            "[result] Linear communication pattern: researcher → designer → writer → manager review.",
        ],
        "run_error_analysis": [
            "[eval] Running end-to-end eval on research agent (20 test prompts)...",
            "",
            "[trace] Prompt: 'Recent black hole science'",
            "  Step 1 (search):  Terms = 'black hole theories Einstein' — too generic",
            "  Step 2 (select):  Selected astrokidnews.com — elementary school source",
            "  Step 3 (write):   Essay missed Event Horizon Telescope 2024 results",
            "  Diagnosis: search terms too generic → low quality results",
            "",
            "[trace] Prompt: 'Robotics for harvesting fruit'",
            "  Step 1 (search):  Good terms",
            "  Step 2 (select):  Missed leading equipment company RoboPick",
            "  Step 3 (write):   Missing key player",
            "  Diagnosis: source selection missed important domain player",
            "",
            "[error-count] Across 20 prompts:",
            "  Bad search terms:        5%  ██",
            "  Low quality results:     45%  ██████████████████████",
            "  Poor source selection:   10%  █████",
            "  Bad reasoning:           40%  ████████████████████",
            "",
            "[result] Focus effort on the dominant error: low quality search results (45%).",
            "[result] Fix: try a different search engine, add date filters, increase result count.",
        ],
        "simulate_antigravity": [
            "[antigravity] 🎯 User prompt: 'Build a Flask NL2SQL API with schema retrieval, Gemini generation, and EXPLAIN validation.'",
            "",
            "[plan] Creating implementation_plan.md...",
            "[plan] ┌─ Component: Database Layer ─────────────────────────────┐",
            "[plan] │ [NEW] db/schema.py — SQLAlchemy models (Users, Orders)  │",
            "[plan] │ [NEW] db/seed.py   — Sample data for testing           │",
            "[plan] └──────────────────────────────────────────────────────────┘",
            "[plan] ┌─ Component: App Logic ────────────────────────────────────┐",
            "[plan] │ [NEW] app/retriever.py  — RAG schema retriever            │",
            "[plan] │ [NEW] app/generator.py  — Gemini SQL generation           │",
            "[plan] │ [NEW] app/validator.py  — EXPLAIN + safety check          │",
            "[plan] │ [NEW] app/routes.py     — POST /query endpoint            │",
            "[plan] └───────────────────────────────────────────────────────────┘",
            "",
            "[approve] 👤 Human reviews plan → Approved ✓",
            "",
            "[task] Creating task.md...",
            "[task] - [x] db/schema.py — SQLAlchemy models",
            "[task] - [x] app/retriever.py — RAG schema retriever",
            "[task] - [/] app/generator.py — Gemini SQL generation with few-shot prompt",
            "[task] - [ ] app/validator.py — EXPLAIN validation + block destructive queries",
            "[task] - [ ] app/routes.py — POST /query",
            "[task] - [ ] tests/test_all.py",
            "",
            "[act] Writing app/generator.py... injecting schema context... adding few-shot examples...",
            "[observe] pytest tests/ → 4 passed ✓",
            "[reflect] generator.py complete → task.md updated: [/] → [x]",
            "",
            "[act] Writing app/validator.py... adding EXPLAIN check... blocking DROP/DELETE/UPDATE...",
            "[observe] pytest tests/ → 1 FAILED: test_block_update — UPDATE not caught!",
            "[reflect] Bug found → need to check for UPDATE in subqueries too",
            "[act] Fixing validator.py → recursive SQL pattern matching...",
            "[observe] pytest tests/ → 6 passed ✓",
            "",
            "[result] walkthrough.md created — 6 files, 4 components, all tests passing.",
            "[result] The agent used Plan→Act→Observe→Reflect to self-correct the validator bug.",
        ],
        "simulate_codex": [
            "[codex] $ codex 'Build a NL2SQL Flask app following AGENTS.md rules'",
            "",
            "[codex] Reading AGENTS.md...",
            "[codex]   Stack: Python 3.12, Flask, SQLAlchemy, PostgreSQL",
            "[codex]   Rule: Always run pytest after modifying Python files",
            "[codex]   Rule: API routes must return { data, error } format",
            "[codex]   Rule: SQL must use parameterized statements (no f-strings)",
            "",
            "[codex] Planning implementation...",
            "[codex] Step 1: Create db/schema.sql with Users, Orders, Products tables",
            "[codex] Step 2: Create app/retriever.py — load relevant schema via RAG",
            "[codex] Step 3: Create app/generator.py — OpenAI API with few-shot SQL prompt",
            "[codex] Step 4: Create app/validator.py — EXPLAIN + block destructive ops",
            "[codex] Step 5: Create app/routes.py — POST /query endpoint",
            "[codex] Step 6: Write tests for each component",
            "",
            "[codex] Creating db/schema.sql...",
            "[codex] ✓ File written. Running pytest... 0 tests (no tests yet) — OK.",
            "",
            "[codex] Creating app/generator.py...",
            "[codex] ✓ File written. Running pytest...",
            "[codex]   test_generate_select PASSED",
            "[codex]   test_reject_fstring PASSED (AGENTS.md rule enforced!)",
            "",
            "[codex] Creating app/routes.py...",
            "[codex] ✓ Response format: { 'data': [...], 'error': null } — matches AGENTS.md rule.",
            "",
            "[codex] $ codex resume --last",
            "[codex] $ codex 'The validator misses UPDATE in CTEs. Fix it.'",
            "[codex] Reading previous session context... fixing validator.py...",
            "[codex] pytest → 8 passed ✓",
            "",
            "[result] Codex followed AGENTS.md rules throughout: pytest after every edit, correct response format.",
            "[result] Session resume allowed follow-up fixes without re-explaining the project.",
        ],
        "run_agent_loop": [
            "[loop] 🎯 Task: 'Add pagination to the /query endpoint'",
            "",
            "━━━ ITERATION 1 ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
            "[plan] Add page and per_page query params → use LIMIT/OFFSET in SQL",
            "[act]  Editing routes.py — adding page, per_page params...",
            "[act]  Editing generator.py — appending LIMIT {per_page} OFFSET {offset}...",
            "[observe] Running pytest...",
            "[observe] ❌ test_query_basic FAILED — fixture doesn't pass page param",
            "[observe] ❌ test_query_empty FAILED — same issue",
            "[reflect] 2 failures. Root cause: test fixtures need updating first.",
            "",
            "━━━ ITERATION 2 ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
            "[act]  Updating test fixtures — adding page=1, per_page=10 defaults...",
            "[act]  Fixing route handler — default values for missing params...",
            "[observe] Running pytest...",
            "[observe] ✓ test_query_basic PASSED",
            "[observe] ✓ test_query_empty PASSED",
            "[observe] ✓ test_query_paginated PASSED (new test)",
            "[observe] ✓ All 8 tests passed",
            "[reflect] ✅ Task complete.",
            "",
            "[task] task.md updated: '- [x] Add pagination to /query'",
            "[walkthrough] walkthrough.md: 2 files modified, 1 test added, 8/8 passing.",
            "",
            "[result] The loop self-corrected in iteration 2 — caught the fixture dependency.",
            "[result] Zero-shot would have missed this and delivered broken code.",
        ],
        "simulate_memory": [
            "[memory] Demonstrating Smart Zone vs Dumb Zone...",
            "",
            "━━━ BAD: Context Stuffing ━━━━━━━━━━━━━━━━━━━━━━━━━━━",
            "[context] Loading full chat history (47,000 tokens)...",
            "[context] Loading entire codebase (23 files)...",
            "[context] Loading all documentation...",
            "[context] ⚠️ Context window: 89% full",
            "[agent]  'Add a logging middleware'",
            "[agent]  ❌ Agent forgets AGENTS.md rule: 'Use structlog, not print()'",
            "[agent]  ❌ Agent hallucinates function name from 30,000 tokens ago",
            "[agent]  ❌ Agent ignores existing logging pattern in utils.py",
            "",
            "━━━ GOOD: Context Engineering ━━━━━━━━━━━━━━━━━━━━━━━━",
            "[hook] Session start → loading essentials only:",
            "[hook]   ✓ AGENTS.md (28 lines — project rules)",
            "[hook]   ✓ task.md (current progress — 5 lines)",
            "[hook]   ✓ LEARNINGS.md ('structlog required, not stdlib logging')",
            "[hook]   ✓ git diff HEAD~3 (recent changes — 12 lines)",
            "[context] Context window: 8% full — deep in the Smart Zone",
            "",
            "[agent] 'Add a logging middleware'",
            "[agent] ✓ Reads AGENTS.md → uses structlog",
            "[agent] ✓ Reads LEARNINGS.md → follows established pattern",
            "[agent] ✓ Checks git diff → consistent with recent changes",
            "[agent] ✓ Writes middleware + updates LEARNINGS.md with new pattern",
            "",
            "[result] Context engineering: 8% window used, all rules followed.",
            "[result] Context stuffing: 89% window used, 3 violations.",
        ],
        "simulate_openclaw": [
            "[ollama] Running helper: 'ollama launch openclaw'...",
            "[ollama] Checking Node.js runtime... version v22.12.0 found.",
            "[ollama] Node.js package 'openclaw' is not installed globally.",
            "[ollama] Installing openclaw via npm (npm install -g openclaw)...",
            "[npm]    added 142 packages, and audited 143 packages in 3s",
            "[npm]    ✓ openclaw installed successfully.",
            "[ollama] Initializing config template in openclaw.json...",
            "[ollama] Detecting Ollama model service at http://127.0.0.1:11434...",
            "[ollama] Automatically configuring 'ollama' provider with model 'qwen3-coder:14b'...",
            "[ollama] Setting context window: 65,536 tokens.",
            "",
            "━━━ LAUNCHING OPENCLAW GATEWAY TUI ━━━━━━━━━━━━━━━━━━━",
            "[gateway] Starting self-hosted messaging bridge...",
            "[gateway] Active connectors: Discord (offline), Telegram (connected), Web TUI (http://localhost:3000)",
            "[gateway] Local agent server initialized. Waiting for prompt...",
            "",
            "[user → Telegram] Write a python function to compute moving averages of a stream",
            "[agent]   Received prompt from user via Telegram client",
            "[agent]   Tool Call: read_file('src/analytics.py') → returns content",
            "[agent]   Planning loop: code moving average logic using collections.deque",
            "[agent]   Tool Call: write_file('src/analytics.py') → successful",
            "[agent]   Tool Call: run_command('pytest tests/test_analytics.py') → 3 passed",
            "[agent → Telegram] ✓ Completed! I added the moving average logic and verified with tests.",
            "",
            "[result] OpenClaw successfully ran local coding agent using Ollama's qwen3-coder.",
        ],
        "simulate_ollama": [
            "[ollama] Downloading installer from ollama.com...",
            "[ollama] Installing Ollama local model service daemon...",
            "[ollama] Running: 'ollama serve' in background...",
            "[ollama] Local server started and listening on http://127.0.0.1:11434",
            "[ollama] Running: 'ollama pull qwen3'...",
            "[ollama] qwen3:latest  100% │████████████████████████████████│ 4.7 GB/4.7 GB",
            "[ollama] Success: pulled qwen3:latest model.",
            "[ollama] Ready to serve local coding agent client requests.",
            "",
            "━━━ TESTING LOCAL API ENDPOINT ━━━━━━━━━━━━━━━━━━━━━━━",
            "[test] Sending test chat completion to http://127.0.0.1:11434/v1/chat/completions...",
            "[test] Request model: qwen3:latest",
            "[test] Prompt: 'Say Hello World in Go'",
            "[test] Local model response time: 215ms (GPU accelerated)",
            "[test] Response: package main; import \"fmt\"; func main() { fmt.Println(\"Hello World\") }",
            "",
            "[result] Ollama local service initialized and validated successfully.",
        ],
    }
    return actions.get(action, ["[error] Unknown action."])


class DeckHandler(BaseHTTPRequestHandler):
    server_version = "GroundedDeck/1.0"

    def send_json(self, payload: dict[str, Any], status: HTTPStatus = HTTPStatus.OK) -> None:
        encoded = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def do_GET(self) -> None:
        request_path = urlsplit(self.path).path

        if request_path == "/":
            content = TEMPLATE_PATH.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
            return

        if request_path.startswith("/assets/"):
            asset_path = resolve_asset_path(self.path)
            if asset_path is None:
                self.send_error(HTTPStatus.NOT_FOUND)
                return
            content = asset_path.read_bytes()
            content_type = mimetypes.guess_type(asset_path.name)[0] or "application/octet-stream"
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(content)))
            self.send_header("Cache-Control", "public, max-age=3600")
            self.end_headers()
            self.wfile.write(content)
            return

        if request_path == "/api/slides":
            markdown = SLIDES_PATH.read_text(encoding="utf-8")
            self.send_json({"success": True, "slides": parse_slides(markdown)})
            return

        if request_path == "/api/raw-slides":
            self.send_json({"success": True, "markdown": SLIDES_PATH.read_text(encoding="utf-8")})
            return

        if request_path == "/api/notes":
            notes_path = BASE_DIR / "notes.md"
            content = ""
            if notes_path.exists():
                content = notes_path.read_text(encoding="utf-8")
            self.send_json({"success": True, "notesMarkdown": content})
            return

        self.send_error(HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        if length > MAX_SAVE_BYTES:
            self.send_json({"success": False, "error": "Request is too large."}, HTTPStatus.BAD_REQUEST)
            return

        try:
            payload = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            self.send_json({"success": False, "error": "Invalid JSON."}, HTTPStatus.BAD_REQUEST)
            return

        if self.path == "/api/action":
            self.send_json({"success": True, "logs": action_logs(str(payload.get("action", "")))})
            return

        if self.path == "/api/save-slides":
            markdown = payload.get("markdown")
            if not isinstance(markdown, str) or "# Slide:" not in markdown:
                self.send_json(
                    {"success": False, "error": "Markdown must contain at least one '# Slide:' heading."},
                    HTTPStatus.BAD_REQUEST,
                )
                return
            SLIDES_PATH.write_text(markdown, encoding="utf-8")
            compile_static_index()
            self.send_json({"success": True, "slides": parse_slides(markdown)})
            return

        self.send_error(HTTPStatus.NOT_FOUND)

    def log_message(self, format_string: str, *args: Any) -> None:
        print(f"[deck] {format_string % args}")


def compile_static_index() -> None:
    """Compile a self-contained, standalone index.html at the repository root.

    This file is suitable for direct deployment to GitHub Pages (github.io).
    """
    try:
        template = TEMPLATE_PATH.read_text(encoding="utf-8")
        slides_md = SLIDES_PATH.read_text(encoding="utf-8")
        
        # Inject slides_md inside a script tag
        escaped_slides = slides_md.replace("</script>", "<\\/script>")
        embedded_tag = f'<script type="text/markdown" id="slides-data">\n{escaped_slides}\n</script>'
        
        compiled = template.replace("</body>", f"{embedded_tag}\n</body>")
            
        ROOT_INDEX_PATH = ROOT_DIR / "index.html"
        ROOT_INDEX_PATH.write_text(compiled, encoding="utf-8")
        print(f"[build] Standalone github.io index.html compiled successfully at: {ROOT_INDEX_PATH}")
    except Exception as e:
        print(f"[build] Error compiling static index.html: {e}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Serve the grounded Agentic AI Markdown deck.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument(
        "--build-only",
        action="store_true",
        help="Compile the static root index.html and exit without starting the server.",
    )
    args = parser.parse_args()

    # Pre-compile the static index.html at startup
    compile_static_index()
    if args.build_only:
        return

    server = ThreadingHTTPServer((args.host, args.port), DeckHandler)
    print(f"Grounded deck: http://{args.host}:{args.port}")
    print(f"Markdown source: {SLIDES_PATH}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping deck.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
