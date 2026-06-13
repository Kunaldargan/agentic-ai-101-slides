# Slide: Agentic AI 101
## category: Introduction
## subtitle: What is agentic AI and why does it matter now?
## source: DeepLearning.AI Agentic AI Course; IIT Delhi COL772 — NLP and Agents
## takeaway: Agentic AI is an LLM-based workflow that executes multiple steps — observing, deciding, and acting — to complete a task.

**LLM (Non Agentic zero-shot):** ask the model to write an essay in one pass, start to finish, without backspace. Typical Next Token prediction task based on the prompt provided as 'context.'

**Agentic workflow:** outline → research → draft → reflect → revise → done.

```mermaid
flowchart LR
 subgraph Agentic ["Agentic Loop"]
        direction LR
        P2["Prompt"] --> Plan["Plan"] --> Act["Act"] --> Reflect["Reflect"] --> O2["Output"]
        Reflect -.-> Plan
    end
  subgraph ZeroShot ["Zero-Shot"]
        direction LR
        P1["Prompt"] --> LLM1["LLM"] --> O1["Output"]
    end
   
```

An agentic AI workflow is a process where an LLM-based application executes **multiple steps** to complete a task. Each step can involve reasoning, calling tools, or reflecting on intermediate results.

![DeepLearning.AI comparison of non-agentic and agentic workflows](assets/reference-slides/agentic-workflow-m1-p03.png "Exact reference slide: DeepLearning.AI Agentic AI learner slides, Module 1, page 3.")

**Why now?**
- Large Language Models have crossed a threshold of capability
- No longer just models — they are **components in larger systems**
- Explosion of agentic frameworks, papers, companies, and products
- A chaotic, exciting, poorly understood landscape

**Key benefits of agentic workflows:**
- Much better performance than single-shot generation
- Faster than humans because of parallelization
- Modular: can add or update tools, swap out models

---

# Slide: What Is an Agent?
## category: Introduction
## subtitle: The LLM is the reasoning engine; the agent is the complete system around it
## source: DeepLearning.AI M1 — Agentic AI Workflows and Building Blocks, pp. 4, 7, 25; DeepLearning.AI M3 — Tool Use and MCP, pp. 3-4, 21
## takeaway: An agent is a goal-directed loop that combines an LLM with context, tools, control flow, and feedback. MCP connects tools to the system; it is not the agent by itself.

**An LLM alone generates a response. An agent uses the LLM to decide what to do next.**

```mermaid
flowchart LR
    User(["Goal"]) --> Agent

    subgraph Agent["Agent"]
        direction TB
        Context["Context + Memory"] --> LLM["LLM<br/>decides next action"]
        LLM --> Loop["Observe → Act → Reflect"]
        Loop -.-> LLM
    end

    Agent --> MCP["MCP<br/>tool interface"]
    MCP --> Tools["Tools + APIs"]
    MCP --> Data["Retrieval + Data"]
    MCP --> Code["Code Execution"]

    Tools & Data & Code --> Feedback["Results + Feedback"]
    Feedback --> Agent
    Agent --> Result(["Result"])

    classDef core fill:#312e81,stroke:#a5b4fc,color:#fff,stroke-width:2px;
    classDef interface fill:#064e3b,stroke:#6ee7b7,color:#fff,stroke-width:2px;
    classDef capability fill:#172033,stroke:#64748b,color:#e2e8f0;
    classDef terminal fill:#172033,stroke:#818cf8,color:#fff,stroke-width:2px;
    class Agent,LLM,Loop core;
    class MCP interface;
    class Context,Tools,Data,Code,Feedback capability;
    class User,Result terminal;
```

**Put together, an agent has:**
- **A goal and instructions** — what outcome to pursue and what boundaries to follow
- **An LLM** — interprets the current state, reasons, plans, and chooses the next action
- **Context, memory, and retrieval** — supplies relevant state beyond a single stateless call
- **Tools** — APIs, web search, databases, code execution, and other AI models that let the system act
- **MCP or another tool interface** — standardizes how tools are discovered and invoked
- **A control and feedback loop** — observes results, errors, or human review and adapts the next step

> **Useful shorthand:** `Agent = LLM + context + tools + control loop + feedback`

**Not every tool-using LLM is equally agentic.** In Andrew Ng's framing, agenticness is a spectrum: less-autonomous systems follow predetermined steps, while more-autonomous systems decide which tools and steps to use.

---

# Slide: The Building Blocks — LLM Calls, RAG, Memory
## category: Building Blocks
## subtitle: The atomic unit and the infrastructure that surrounds it
## source: IIT Delhi COL772 — Building Blocks (LLM Call, RAG, Memory), PDF pp. 4-10; DeepLearning.AI M1 — Building Blocks
## takeaway: Everything builds from the LLM call. Memory, retrieval, and evaluation turn a stateless call into a persistent, context-aware system.

**The LLM Call** — the atomic unit. Everything builds from this.
- Input a prompt, get text back (possibly code, or even another prompt)
- **Stateless** — no internal state persists between calls
- **Non-deterministic** — same input, different output (a feature, not a bug)
- One line of Python separates you from a frontier model

**RAG / Retrieval** — augmenting the LLM with retrieved context
- LLMs have frozen knowledge (training cutoff)
- Retrieve relevant documents → inject into prompt → generate answer
- Spectrum from classical (BM25) to learned dense retrievers (ColBERTv2)

**Memory** — what turns a stateless call into a system that remembers
- **Working memory:** the current context window
- **Episodic memory:** history of prior interactions
- **Semantic memory:** long-term knowledge accumulated over time
- MemGPT manages memory across tiers; the LLM decides what to write, retrieve, and forget
- Mem0 and Zep extract and persist entity relationships over time

---

# Slide: Pipeline vs Agent
## category: Architecture
## subtitle: Fixed sequence versus environment-responsive policy
## source: IIT Delhi COL772 — Pipeline vs Agent, PDF pp. 26-29; DeepLearning.AI M1 — Degrees of Agenticness
## takeaway: A pipeline has a program (fixed steps). An agent has a policy (state → action). The environment is not an obstacle — it is the input for the next decision.

**Pipeline — environment-blind**
- Fixed sequence of steps regardless of what the environment returns
- Example: RAG — retrieve, inject, generate. Always in that order.
- If the environment does not react as expected, the pipeline does not notice

**Agent — environment-responsive**
- What it does next is determined by what the environment returned
- Example: a coding agent reads a failing test, identifies the assertion, formulates a fix, applies it, runs the tests again
- The next action is not predetermined — it is a function of the observed state

**The key distinction:**
- Pipeline has a **program** — a fixed sequence of instructions
- Agent has a **policy** — a mapping from what it observes to what it does next: `π: state → action`

**Degrees of agenticness** (Andrew Ng):
- **Less autonomous:** all steps predetermined, all tool use hard-coded
- **Semi-autonomous:** agent can make some decisions, choose among predefined tools
- **Highly autonomous:** agent makes many decisions, can create new tools on the fly

[button: compare_policy | label="Compare program vs policy"]

---

# Slide: Design Pattern — Reflection
## category: Design Patterns
## subtitle: Self-critique and external feedback to iteratively improve outputs
## source: DeepLearning.AI M2 — Reflection Design Pattern; IIT Delhi COL772 — ReAct and Self-Improvement, PDF pp. 30-31 and pp. 39-41
## takeaway: Reflection consistently outperforms direct generation. External feedback (compilers, tests, search) amplifies the improvement further.

**The pattern:** generate → critique → revise → repeat

**Reflection to improve code:**
1. LLM writes first draft (`code V1`)
2. Same or different LLM checks for bugs, style, efficiency
3. Produces improved `code V2`

**Reflection with external feedback:**
1. LLM writes code → execute code → get errors
2. `SyntaxError: unterminated string literal (detected at line 1)`
3. LLM reflects on the error output and writes an improved second draft

**Why not just direct generation?**
- Reflection consistently outperforms zero-shot across sentiment, dialogue, code, math, and more
- Using a **different LLM** (e.g., a reasoning model) as critic can improve results further
- A rubric-based grading approach gives more consistent evaluation than open comparison

**Tips for writing reflection prompts:**
- Clearly indicate the reflection action
- Specify the criteria to check
- Example: "Review the domain names. Check if each is easy to pronounce. Consider negative meanings in other languages."

```chart
{
  "type": "bar",
  "title": "Reflection improves performance across representative tasks",
  "labels": ["Sentiment reversal", "Dialogue response", "Code optimization", "Code readability", "Math reasoning"],
  "datasets": [
    {"label": "Direct generation", "data": [28, 54, 28, 45, 58], "color": "#64748b"},
    {"label": "With reflection", "data": [42, 72, 40, 65, 78], "color": "#818cf8"}
  ],
  "xAxisLabel": "Task",
  "yAxisLabel": "Performance (%)"
}
```

> Approximate values transcribed from the chart in DeepLearning.AI Module 2, page 10; use the source slide for the authoritative visual.

[button: run_reflection | label="Run a coder-critic reflection loop"]

---

# Slide: Design Pattern — Tool Use
## category: Design Patterns
## subtitle: Functions the system can call to act on the world
## source: DeepLearning.AI M3 — Tool Use; IIT Delhi COL772 — Tools and Tool Use, PDF pp. 16-17
## takeaway: Tools extend the LLM beyond text generation. MCP standardizes how tools are described, discovered, and called — like USB for AI.

**What is a tool?**
- A function the system can call: takes inputs, returns outputs
- **Deterministic** — same arguments, same result every time. No prompt, no learnable parameters.
- Examples: calculator, Python interpreter, database query, web search

**Tool use** — an LLM calling a tool and processing its output:
- The LLM generates a **structured tool call** (not just text)
- The system executes the tool and returns the result
- The LLM processes the tool output to formulate its response

**How tools are defined (JSON Schema):**

```python
def get_current_time(timezone):
    """Returns current time for the given time zone"""
    return datetime.now(ZoneInfo(timezone)).strftime("%H:%M:%S")

# The function signature and docstring are automatically
# converted to a JSON schema for the LLM
response = client.chat.completions.create(
    model="openai:gpt-4o",
    messages=messages,
    tools=[get_current_time],
    max_turns=5
)
```

**Code execution as a tool:** instead of building many small tools, let the LLM write and execute code directly — more flexible and performant.

**MCP (Model Context Protocol):** Anthropic's open standard for tool discovery and invocation. Instead of m×n custom integrations, you get m+n standardized connections — analogous to USB.

![DeepLearning.AI Model Context Protocol integration comparison](assets/reference-slides/tool-use-mcp-m3-p21.png "Exact reference slide: DeepLearning.AI Agentic AI learner slides, Module 3, page 21.")

[button: simulate_mcp | label="Simulate an MCP tool call"]

---

# Slide: Design Pattern — Planning
## category: Design Patterns
## subtitle: Reasoning about what to do before doing it
## source: DeepLearning.AI M5 — Planning Workflows; IIT Delhi COL772 — Planning (CoT, ToT, ReAct), PDF pp. 18-20
## takeaway: Planning lets an agent decompose a task into steps, choose tools, and adapt. Code-based planning outperforms tool-based planning.

**A spectrum of planning depth:**
- **Chain of Thought (CoT):** think step by step before answering — remarkably effective with no extra infrastructure
- **Tree of Thoughts (ToT):** explore multiple reasoning paths, backtrack if needed
- **ReAct:** interleave reasoning and acting in a loop: Thought → Action → Observation → Thought

**Planning with tools:**
1. System prompt describes available tools
2. LLM generates a step-by-step plan (optionally as structured JSON)
3. Each step is executed, and the output feeds into the next step

**Example — customer service agent:**
- User: "Do you have any round sunglasses in stock under $100?"
- Plan: (1) `get_item_descriptions("round sunglasses")` → (2) `check_inventory(results)` → (3) `get_item_price(in_stock_results)`

**Planning with code execution** — instead of many specialized tools, let the LLM write Python to query a dataframe:

```python
# LLM-generated plan as executable code
df = pd.read_csv("transactions.csv")
hot_choc = df[df["coffee_name"] == "Hot Chocolate"]
monthly = hot_choc.groupby(hot_choc["date"].dt.month)["price"].sum()
print(monthly.idxmax())
```

Research shows code-based planning consistently outperforms tool-based planning across models.

[button: run_grounded_loop | label="Run a ReAct planning loop"]

---

# Slide: Design Pattern — Multi-Agent Collaboration
## category: Design Patterns
## subtitle: Multiple specialized systems working together
## source: DeepLearning.AI M5 — Multi-Agent Workflows; IIT Delhi COL772 — Multi-Agent and Coordination Frameworks, PDF pp. 21-25
## takeaway: Multi-agent systems can parallelize, specialize, and cross-check — but coordination is the hard part.

**Why multi-agent?** Some tasks require more than one role:

| Task | Team |
|------|------|
| Marketing campaign | Researcher, Graphic Designer, Writer |
| Research article | Researcher, Statistician, Writer, Editor |
| Legal case | Associate, Paralegal, Investigator |

**Coordination frameworks:**

- **Centralized / Hierarchical:**
  - **crewAI:** LLM-driven orchestration. High flexibility, higher unpredictability.
  - **LangGraph:** Graph-driven orchestration. High reliability, but the control flow is fixed.

- **Conversational / Peer-to-Peer:**
  - **AutoGen (Microsoft):** Agents "talk" their way to a solution through structured conversation. Emergent behavior arises from the interaction itself.

**Communication patterns:**
- **Linear:** researcher → designer → writer (simple, predictable)
- **Hierarchical:** manager delegates to sub-teams (scales, but complex)
- **All-to-all:** every agent can communicate with every other (emergent, hard to debug)

**Multiagent Debate** improves factuality — Biographies: 66→74%, MMLU: 64→71%, Chess: 29→45%.

```chart
{
  "type": "bar",
  "title": "Single-agent versus multi-agent debate",
  "labels": ["Biographies", "MMLU", "Chess move"],
  "datasets": [
    {"label": "Single agent", "data": [66.0, 63.9, 29.3], "color": "#64748b"},
    {"label": "Multi-agent", "data": [73.8, 71.1, 45.2], "color": "#10b981"}
  ],
  "xAxisLabel": "Task",
  "yAxisLabel": "Performance (%)"
}
```

![DeepLearning.AI multiagent debate results](assets/reference-slides/multiagent-debate-m1-p38.png "Exact reference slide: DeepLearning.AI Agentic AI learner slides, Module 1, page 38.")

**A question worth sitting with:** Is a multi-agent system strictly more powerful than a single agent? In what ways yes? In what ways no? At what cost?

[button: simulate_multiagent | label="Simulate a multi-agent coordination"]

<div class="interactive-agent-coordination"></div>

---

# Slide: Evaluating Agentic Systems
## category: Evaluation & Error Analysis
## subtitle: You cannot trust, debug, deploy, or improve a system you cannot evaluate
## source: DeepLearning.AI M4 — Evaluations and Error Analysis; IIT Delhi COL772 — Evaluation, PDF pp. 11-15
## takeaway: Drive development with evals: build → analyze traces → improve components. Prefer grounded, objective checks wherever possible.

**Two axes of evaluation:**

| | Per-example ground truth | No per-example ground truth |
|---|---|---|
| **Code-based (objective)** | Check extracted date matches gold answer | Check word count ≤ limit |
| **LLM-as-judge (subjective)** | Count gold-standard talking points present | Grade chart with a rubric |

**End-to-end vs component-level evals:**
- End-to-end evals measure final output quality but are expensive and noisy
- Component-level evals isolate specific steps (e.g., evaluate just the web search quality)
- Component evals provide clearer signal and faster iteration

**Error analysis with traces:**

![DeepLearning.AI example of inspecting a research-agent trace](assets/reference-slides/evaluation-traces-m4-p15.png "Exact reference slide: DeepLearning.AI Agentic AI learner slides, Module 4, page 15.")
1. Run the workflow on a test set
2. Examine traces to identify which component failed
3. Count error types: "Bad search terms 5% | Low quality results 45% | Poor source selection 10%"
4. Focus effort on the dominant error category

**Development process summary (Andrew Ng):**
1. **Build** the end-to-end system
2. **Analyze** outputs, examine traces, build evals, compute metrics
3. **Improve** individual components based on error analysis

**Improving LLM component performance:**
- Add more explicit instructions or few-shot examples
- Try a different model (use evals to pick the best)
- Split the step into smaller sub-tasks
- Fine-tune on internal data

[button: run_error_analysis | label="Run a trace error analysis"]

<div class="interactive-textgrad-visualizer"></div>

---

# Slide: Local Model Infrastructure — Ollama
## category: Model Infrastructure
## subtitle: Running private, local LLMs for autonomous coding agents
## source: ollama.com documentation; local agent guidelines
## takeaway: Ollama provides a single-command local server for running models like Qwen3-Coder locally, enabling private and fast developer agent loops.
## part: 1

**What is Ollama?** A lightweight, open-source framework for running large language models locally on macOS, Linux, and Windows.

**Installation & Setup:**

1. **Download and run Ollama:** Get the package from [ollama.com](https://ollama.com) and run the installer.
2. **Pull a coding model:** Download a model designed for coding tasks:
   ```bash
   ollama pull qwen3
   ```
3. **Start the local service:** Launch the background daemon:
   ```bash
   ollama serve
   ```

## part: 2

**Integrating with Coding Agents:**

Ollama hosts a local API endpoint compatible with standard OpenAI SDKs and agent frameworks:

`http://127.0.0.1:11434/v1`

**Optimal Model Configurations for Agents:**

| Configuration | Recommended Setting | Purpose |
|---------------|---------------------|---------|
| **Context Length** | `65536` (64k tokens) | Ensures the agent can fit relevant codebase files and trace history. |
| **Tool Calling** | Enabled in model | Critical for letting agents run commands and modify files. |
| **GPU Acceleration** | Enabled (CUDA / Metal) | Reduces inference latency to keep agent loops responsive. |

[button: simulate_ollama | label="Simulate Ollama local server start"]

---

# Slide: Coding Agent — Google Antigravity
## category: Coding Agents
## subtitle: Agent-first development: Skills, Artifacts, and the Plan→Execute loop
## source: antigravity.google documentation; Google DeepMind Blog — Antigravity 2.0; agentskills.io
## takeaway: Antigravity treats agents as system-level primitives — not plugins. You define SKILL.md files, the agent creates implementation_plan.md, task.md, and walkthrough.md artifacts to execute autonomously.
## part: 1

**What is Antigravity?** A desktop IDE by Google DeepMind that makes AI agents the primary developer, not just an assistant.

**The Artifact System** — the agent produces tangible deliverables at every stage:

| Artifact | Purpose | When created |
|----------|---------|-------------|
| `implementation_plan.md` | Detailed design document with proposed changes | Before coding — requires human approval |
| `task.md` | Living TODO checklist with `[ ]`, `[/]`, `[x]` markers | After plan approval — updated as work progresses |
| `walkthrough.md` | Summary of what changed, what was tested, validation results | After work is complete |
| `SKILL.md` | Reusable agent instructions with YAML frontmatter | Created once, loaded on-demand via progressive disclosure |

**SKILL.md — Teaching the agent reusable expertise:**

```yaml
---
name: sql-validator
description: Validate generated SQL against the project schema
when_to_use: When the user asks to generate or review SQL queries
---
# Steps
1. Load the schema from `db/schema.sql`
2. Parse the generated SQL and check all table/column references
3. Run `EXPLAIN` to verify query plan validity
4. Flag any destructive operations (DROP, DELETE, UPDATE)
```

**Key principle:** Progressive disclosure — agents load only the skill name and description initially. The full instructions are loaded into context only when the task matches.

## part: 2

**Building a Natural Language to SQL App with Antigravity:**

**Step 1 — Define the project with a prompt:**

> "Build a Flask API that converts natural language questions into SQL queries for a PostgreSQL database. The app should: (1) accept user questions via POST /query, (2) retrieve the relevant schema via RAG, (3) generate SQL using Gemini, (4) validate the SQL with EXPLAIN before executing, (5) return results as JSON. Use SQLAlchemy. Never allow destructive operations."

**Step 2 — Antigravity creates an `implementation_plan.md`:**

The agent researches your codebase, proposes file-by-file changes grouped by component, and asks for approval before writing code.

**Step 3 — After approval, the agent creates `task.md`:**

```markdown
- [x] Create db/schema.py — SQLAlchemy models for Users, Orders, Products
- [x] Create app/retriever.py — RAG to fetch relevant table schemas
- [/] Create app/generator.py — Gemini-based SQL generation with few-shot prompt
- [ ] Create app/validator.py — EXPLAIN-based SQL validation + safety check
- [ ] Create app/routes.py — POST /query endpoint
- [ ] Write tests for each component
```

**Step 4 — The agent executes, updates task.md, and produces `walkthrough.md`:**

The walkthrough embeds screenshots, diffs, and test results — a complete audit trail of what the agent did.

**Why this matters:** You never need to repeat project context. The agent reads its own artifacts, remembers the plan, and picks up where it left off.

[button: simulate_antigravity | label="Simulate Antigravity building NL2SQL"]

---

# Slide: Coding Agent — OpenAI Codex CLI
## category: Coding Agents
## subtitle: Terminal-native agent: AGENTS.md, sandboxed execution, and approval workflows
## source: openai.com/codex documentation; sulat.com — Codex CLI best practices; agents.md specification
## takeaway: Codex CLI runs in your terminal with granular permission controls. AGENTS.md is your project's "README for machines" — concise, declarative rules that the agent follows every session.
## part: 1

**What is Codex CLI?** An open-source, terminal-native coding agent by OpenAI. It reads, writes, and executes code directly in your local environment.

**Setup in 60 seconds:**

```bash
npm install -g @openai/codex    # Install globally
codex auth login                 # Authenticate with your OpenAI account
cd my-project
codex "explain the codebase"     # Start with a read-only command
```

**AGENTS.md — your project's constitution:**

```markdown
# AGENTS.md
## Stack
- Python 3.12, Flask, SQLAlchemy, PostgreSQL
- Use `uv` for package management (NOT pip)

## Rules
- Always run `pytest` after modifying Python files
- API routes must return `{ "data": ..., "error": ... }` format
- Never modify migration files without asking
- SQL queries must use parameterized statements (no f-strings)

## Build & Test
- Install: `uv sync`
- Test: `pytest tests/ -v`
- Lint: `ruff check .`
```

**Permission model — fine-grained control:**

| Mode | Flag | What it allows |
|------|------|---------------|
| **Suggest** | `--ask-for-approval always` | Agent proposes, you approve every action |
| **Auto-edit** | `--ask-for-approval on-request` | Agent edits files freely, asks before shell commands |
| **Full auto** | `--ask-for-approval never` | Agent runs autonomously (use with caution) |

**Sandboxing:** Codex runs commands in an isolated sandbox by default. Use `--sandbox workspace-write` to allow writes only within your project directory.

## part: 2

**Building a Natural Language to SQL App with Codex CLI:**

**Step 1 — Create the AGENTS.md constitution:**

Place this in your project root to establish rules the agent will follow in every session.

**Step 2 — Prompt Codex to scaffold:**

```bash
codex "Create a natural language to SQL application with these components:
1. A Flask API with POST /query endpoint
2. A schema retriever that loads table definitions from schema.sql
3. A SQL generator using the OpenAI API with few-shot prompting
4. A validator that runs EXPLAIN and blocks destructive queries
5. Tests for each component using pytest

Follow the rules in AGENTS.md. Generate an implementation plan first."
```

**Step 3 — Codex plans, then executes:**

Codex creates files one by one, running `pytest` after each modification (because AGENTS.md says so). If a test fails, it reads the error, reflects, and fixes — the Plan→Act→Observe→Reflect loop in action.

**Step 4 — Resume a previous session:**

```bash
codex resume --last    # Pick up where you left off
codex "The validator is not catching UPDATE statements. Fix it."
```

**Layered AGENTS.md** — place scoped rules in subdirectories:

```
project/
├── AGENTS.md                  # Global rules
├── app/
│   └── AGENTS.md              # "All routes must validate input with Pydantic"
├── tests/
│   └── AGENTS.md              # "Use pytest fixtures, never mock the database"
└── db/
    └── AGENTS.override.md     # Overrides parent AGENTS.md for this folder
```

[button: simulate_codex | label="Simulate Codex CLI building NL2SQL"]

---

# Slide: Coding Agent — OpenClaw Gateway
## category: Coding Agents
## subtitle: Running a self-hosted messaging gateway to local agents via Ollama
## source: openclaw.ai documentation; ollama.com integrations
## takeaway: OpenClaw connects messaging platforms (WhatsApp, Telegram, Discord) to local agentic loops. Running `ollama launch openclaw` sets up a local coding assistant powered by Ollama models.
## part: 1

**What is OpenClaw?** An open-source, agentic gateway that connects popular messaging platforms (WhatsApp, Telegram, Discord, iMessage) to your local file system and shell.

**Key benefits of the gateway pattern:**
- **Ubiquitous Access:** Interact with your local coding agent from any device via chat.
- **Sandboxed or Direct Control:** Configure file access and command execution boundaries.
- **Modular Providers:** Connects to local models via Ollama or cloud models via API.

**Quickstart with Ollama:**

If you have Ollama and Node.js (v22/v24) installed, you can launch OpenClaw using a single command:

```bash
ollama launch openclaw
```

**What this does automatically:**
1. Installs OpenClaw via npm if it is not already installed.
2. Configures the provider setup and enables search.
3. Launches the OpenClaw Terminal User Interface (TUI).

## part: 2

**Configuring and Optimizing OpenClaw locally:**

To adjust model settings, API credentials, or permissions before launching, run:

```bash
ollama launch openclaw --config
```

Or target a specific local model directly:

```bash
ollama launch openclaw --model qwen3-coder:14b
```

**Essential Setup Checklist for Local Agents:**

| Parameter | Recommended Setting | Rationale |
|-----------|---------------------|-----------|
| **Local Model** | `qwen3-coder:14b` (or larger) | Coding tasks require strong tool-calling and code logic capabilities. |
| **Context Window** | `65536` (64k tokens) | Essential to hold code context, files, and trace history. |
| **Node.js** | v22 LTS / v24 | Required host runtime for executing OpenClaw. |
| **Security Gates** | Read/write constraints in config | Limit tool execution to specific workspace directories. |

[button: simulate_openclaw | label="Simulate OpenClaw + Ollama setup"]

---

# Slide: The Coding Agent Workflow — Plan → Act → Observe → Reflect
## category: Coding Agents
## subtitle: The universal loop that powers Antigravity, Codex, and Claude Code
## source: HuggingFace smolagents documentation; dev.to — Agentic Design Patterns; Antigravity planning mode docs
## takeaway: Every modern coding agent follows the same core loop: Plan the approach, Act by writing code or calling tools, Observe the results, Reflect on whether the task is complete. The artifacts (plan, task, walkthrough) are checkpoints in this loop.
## part: 1

**The universal agentic coding loop:**

```mermaid
flowchart TD
    Start(["🎯 User Request"]) --> Plan["📋 PLAN<br/>Break down task<br/>Create implementation_plan.md"]
    Plan --> Approve{"👤 Human Approval?"}
    Approve -- "Rejected" --> Plan
    Approve -- "Approved" --> Task["📝 Create task.md"]
    Task --> Act["⚡ ACT<br/>Write code, run commands<br/>Update task.md: [ ] → [/]"]
    Act --> Observe["👁️ OBSERVE<br/>Read output, check tests<br/>Analyze errors"]
    Observe --> Reflect{"🤔 REFLECT<br/>Task complete?"}
    Reflect -- "No — errors found" --> Act
    Reflect -- "No — plan wrong" --> Plan
    Reflect -- "Yes ✓" --> Walk["📄 Create walkthrough.md<br/>Summarize changes + results"]
    Walk --> Done(["✅ Done"])
```

**How this maps to real agent behavior:**

| Phase | Antigravity | Codex CLI | What happens |
|-------|------------|-----------|-------------|
| **Plan** | Creates `implementation_plan.md` artifact | Generates step-by-step plan in chat | Agent researches codebase, proposes approach |
| **Approve** | Explicit artifact approval required | `--ask-for-approval` flag controls this | Human reviews before code is written |
| **Act** | Writes code, runs terminal commands | Edits files, executes in sandbox | Agent implements one task at a time |
| **Observe** | Reads test output, lint errors, build logs | Reads stdout/stderr from sandbox | Agent collects feedback from environment |
| **Reflect** | Updates `task.md` markers: `[/]` → `[x]` | Evaluates if tests pass | Agent decides: retry, replan, or finish |

## part: 2

**Why the loop matters — a concrete example:**

**Task:** "Add pagination to the /query endpoint"

**Iteration 1:**
- **Plan:** Add `page` and `per_page` query params, use `LIMIT` and `OFFSET` in SQL
- **Act:** Edit `routes.py` to accept params, modify SQL generator
- **Observe:** `pytest` → 2 tests fail — existing tests don't pass page params
- **Reflect:** Need to update test fixtures first

**Iteration 2:**
- **Act:** Update test fixtures with pagination params, fix route handler
- **Observe:** `pytest` → all 8 tests pass ✓
- **Reflect:** Task complete → update `task.md`, create walkthrough

**Without the loop** (zero-shot): Agent writes all code at once, misses the test fixture dependency, delivers broken code.

**The artifacts as loop checkpoints:**

```
implementation_plan.md   ← Created during PLAN phase
         ↓
    task.md              ← Created after APPROVE, updated during ACT
         ↓
   walkthrough.md        ← Created during final REFLECT
```

**Key insight from the community:** "Treat each agent session like a fresh junior developer joining your team. The artifacts are their onboarding documents — they read the plan, check the task list, and know exactly where to pick up."

[button: run_agent_loop | label="Run a Plan→Act→Observe→Reflect loop"]

<div class="interactive-react-visualizer"></div>

---

# Slide: Memory & Context Engineering — Keeping Agents Sharp
## category: Coding Agents
## subtitle: The "Smart Zone" vs "Dumb Zone" and how to architect persistent memory
## source: Reddit r/ClaudeAI and r/ChatGPTCoding community; Anthropic documentation; Antigravity Knowledge Items system
## takeaway: Context is not a prompt — it is an architecture. Successful agent users treat the context window like RAM, externalize state to files, and use session hooks to re-hydrate agents with only what they need.
## part: 1

**The #1 mistake:** Stuffing the entire project history into the prompt.

**The Smart Zone / Dumb Zone model:**

```mermaid
flowchart LR
    subgraph Context Window
        direction TB
        A["🟢 SMART ZONE<br/>System prompt + current task<br/>High attention, sharp reasoning"] --> B["🟡 MIDDLE<br/>Accumulated history<br/>'Lost in the middle' effect"]
        B --> C["🟢 SMART ZONE<br/>Latest user message<br/>High attention"]
    end
    D["❌ DUMB ZONE<br/>Token bloat → hallucinations<br/>Rule violations, drift"] -.- B
```

**What goes wrong in the Dumb Zone:**
- Agent "forgets" rules from AGENTS.md buried 50,000 tokens ago
- Starts hallucinating function names from earlier context
- Becomes sycophantic — agrees with wrong assumptions instead of checking
- Silently violates constraints it was given at the start

**The fix — treat context like RAM:**

| Strategy | How | Tool |
|----------|-----|------|
| **Compaction** | Summarize past exchanges into "decisions made" + "next steps" | Rolling session summaries |
| **Externalize state** | Store project state in files, not in the chat | `AGENTS.md`, `task.md`, `LEARNINGS.md` |
| **Just-in-time loading** | Load docs only when the task needs them | SKILL.md progressive disclosure |
| **Fresh sessions** | Start new sessions frequently with injected context | Session start hooks |

## part: 2

**Building a memory hierarchy for your coding agent:**

**Tier 1 — Working Memory (context window):**
- Current task description and constraints
- The specific files being edited right now
- Recent test output or error messages
- Keep this **small and focused** — the Smart Zone

**Tier 2 — Session Memory (artifacts):**
- `task.md` — what's done, what's next
- `implementation_plan.md` — the approved approach
- `NOTES.md` — agent writes ongoing progress here to avoid memory loss

**Tier 3 — Long-term Memory (persistent files):**
- `AGENTS.md` / `CLAUDE.md` — project constitution, always loaded
- `LEARNINGS.md` — "We tried X, it failed because Y, use Z instead"
- `ARCHITECTURE.md` — system-level context for large codebases
- Knowledge Items — curated, versioned knowledge with metadata and references

**The Meta-Tip (from Reddit r/ChatGPTCoding):**

> "If the agent makes a mistake, don't just fix the code — update your AGENTS.md with a rule to prevent it. Better yet, tell the agent: 'Update AGENTS.md with a rule to prevent this error in the future.' Your agent config evolves like your codebase."

**Session start hook pattern:**

```python
# Pseudocode for re-hydrating an agent at session start
context = load_file("AGENTS.md")           # Always loaded
context += load_file("task.md")            # Current progress
context += load_file("LEARNINGS.md")       # Past mistakes
context += get_recent_git_diff(n=3)        # What changed recently
# Do NOT load: full chat history, entire codebase, all docs
```

**The checklist for 2026:**
- Treat every session as stateless — re-hydrate from files, not chat history
- Write a `LEARNINGS.md` entry before ending each session
- Keep `AGENTS.md` under 200 lines — concise rules, not essays
- Use the "Plan-Execute-Clear" pattern: plan → execute → clear context → start fresh

[button: simulate_memory | label="Simulate context engineering strategies"]

<div class="interactive-memory-visualizer"></div>
