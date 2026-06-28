# 🔍 PyLens

> Zoom into any Python concept — step-by-step reasoning, streamed in real time.

`pylens` is a CLI tool that takes a Python concept and generates a structured, deep explanation using few-shot + chain-of-thought prompting against the Gemini API. Built as Week 1 weekend project of an Applied AI Engineer learning path.

---

## ✨ Features

- **Structured output** — every concept explained in the same consistent format
- **Step-by-step reasoning** — "How it works" section always shows chain-of-thought, not just a definition
- **Streaming** — output appears token by token, not all at once
- **Two modes** — pass a concept directly as an argument, or enter interactive mode
- **Token usage** — shows input / thinking / output token breakdown after every response
- **Prompt templates** — system prompt and few-shot examples live in `.j2` files, fully decoupled from code

---

## 📦 Stack

| Tool | Purpose |
|---|---|
| `google-genai` | Gemini API SDK |
| `jinja2` | Prompt template rendering |
| `typer` | CLI interface |
| `python-dotenv` | API key management |
| `uv` | Package management |

---

## 🚀 Setup

**1. Clone and install dependencies**

```bash
git clone https://github.com/Harry-s10/pylens
cd pylens
uv sync
```

**2. Get a Gemini API key**

Go to [Google AI Studio](https://aistudio.google.com) → Get API key (free tier available).

**3. Set up your `.env` file**

```bash
cp .env.example .env
# Add your key inside .env
```

`.env`:
```
GEMINI_API_KEY=your-key-here
```

---

## 🧑‍💻 Usage

**Mode 1 — Direct argument:**

```bash
uv run python main.py decorators
uv run python main.py "GIL"
uv run python main.py "metaclasses"
```

**Mode 2 — Interactive loop:**

```bash
uv run python main.py
```

```
🔍 PyLens — Python Concept Explorer
Type a Python concept to explore it. Type 'exit' to quit.

Concept: generators
...
Concept: exit
👋🏻 Goodbye!
```

**Help:**

```bash
uv run python main.py --help
```

---

## 📄 Output Format

Every concept is explained in this exact structure:

```
🔍 pylens: decorators
─────────────────────────────────────────────
Concept: Decorators
─────────────────────────────────────
What it is:      [1-2 sentence definition]
How it works:
  Step 1: ...
  Step 2: ...
  Step 3: ...
When to use it:
  - ...
When NOT to use:
  - ...
Code example:
[minimal working Python code]
Remember:        [one memorable one-liner]
─────────────────────────────────────
Tokens  ·  input: 926  thinking: 440  output: 653  total: 2019
```

---

## 🗂️ Project Structure

```
PyLens/
    ├── prompts/
    │   ├── few_shot.j2     # few-shot CoT examples + concept injection
    │   └── system.j2       # system prompt + format guardrail
    ├── .env.example            
    ├── .gitignore
    ├── .python-version
    ├── main.py             # CLI + streaming logic
    ├── pyproject.toml
    ├── README.md
    └── uv.lock
```

---

## 🧠 How It Works — AI Engineering Concepts Applied

This project is a practical demonstration of Week 1 core concepts:

**Few-shot prompting** — two complete examples (`generators`, `context managers`) are baked into `few_shot.j2`. The model pattern-matches against these to produce consistent output format and reasoning depth, rather than guessing what "explain this" means.

**Chain-of-thought prompting** — the few-shot examples explicitly show step-by-step reasoning in the "How it works" section. The model mirrors this reasoning style on every new concept.

**System prompt as guardrail** — `system.j2` enforces the exact output format. Without it, the model would produce valid but inconsistent explanations across concepts.

**Temperature = 0.2** — low temperature for consistent, structured output. High temperature would produce more creative but less reliably formatted responses.

**Thinking budget = 512** — allows the model to internally reason through complex concepts (e.g. GIL, metaclasses) without unlimited compute. Simple concepts use fewer thinking tokens naturally.

**Streaming** — `generate_content_stream` streams tokens as they're generated. The `last_chunk` pattern captures token usage after generation completes.

**Prompt/code separation** — prompts live in `.j2` files, loaded via Jinja2. Changing prompt wording never requires touching application code.

---

## 🔧 Customising Prompts

All prompt logic lives in `prompts/` — no Python knowledge needed to edit them.

**To change the output format:** edit `prompts/system.j2`

**To change the few-shot examples:** edit `prompts/few_shot.j2` — replace the two examples with concepts of your choice. Keep the `{{ concept }}` variable at the end.

**To add conditional sections** (e.g. include a "Common mistakes" section only for advanced concepts):

```jinja
{% if advanced %}
Common mistakes:
  - ...
{% endif %}

{{ concept }}
```

Then pass `advanced=True` from `pylens.py`:
```python
return render_prompt("few_shot.j2", concept=concept, advanced=True)
```

---

## 📊 Token Cost Estimate

Based on observed usage with `gemini-2.5-flash`:

| Component | Tokens |
|---|---|
| System prompt | ~120 |
| Few-shot examples | ~800 |
| User concept (input) | ~5–10 |
| Model response (output) | ~500–800 |
| Thinking (complex concepts) | ~200–500 |
| **Typical total per call** | **~1,600–2,200** |

At Gemini's free tier limits (1,500 requests/day) — well within budget for learning and development.