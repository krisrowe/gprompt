# gprompt

Send prompts to the Gemini API with local file context. Lightweight CLI — stdlib + `google-genai`, nothing else.

## Install

```bash
pip install .
# or for development:
pip install -e .
```

## Prerequisites

Set your API key:

```bash
export GEMINI_API_KEY=your-key-here
```

The tool uses Google's `google-genai` SDK, which checks `GOOGLE_API_KEY` first, then `GEMINI_API_KEY`. Either works.

## Usage

```bash
# Simple prompt
gprompt "What is the capital of France?"

# Prompt with a file as context
gprompt "Summarize this" README.md

# Prompt with multiple files
gprompt "Find bugs in these files" src/gprompt/cli.py src/gprompt/client.py

# Prompt with a directory (recursive)
gprompt "Explain this codebase" src/

# Read prompt from stdin
echo "Explain this code" | gprompt - main.py

# Exclude patterns
gprompt "Review this" src/ -e "*.pyc" -e "test_*"

# Use a specific model
gprompt -m gemini-2.5-pro "Analyze this" report.txt

# Show stats (latency, sizes)
gprompt -s "Summarize" doc.md
```

## Options

| Flag | Description |
|------|-------------|
| `-m`, `--model` | Gemini model (default: `gemini-2.5-pro`) |
| `-e`, `--exclude` | Glob pattern to exclude (repeatable) |
| `--max-size` | Max file size in KB (default: 100) |
| `--on-limit` | `skip`, `warn`, or `fail` when file exceeds max-size |
| `-s`, `--stats` | Print execution stats to stderr |

## Models

Default: `gemini-2.5-pro`

Known models as of March 2026 (this list changes frequently):

| Model | Notes |
|-------|-------|
| `gemini-3.1-pro-preview` | Latest, most capable |
| `gemini-3-flash-preview` | Fast, frontier-class |
| `gemini-3.1-flash-lite-preview` | Fastest, most economical |
| `gemini-2.5-pro` | Advanced reasoning (stable, **default**) |
| `gemini-2.5-flash` | Best price-performance (stable) |
| `gemini-2.5-flash-lite` | Budget-friendly (stable) |

Any valid model ID works with `--model` — you're not limited to this list. See the [Gemini model docs](https://ai.google.dev/gemini-api/docs/models) for the current list.

## How it works

Files and directories are read locally, formatted as text, and embedded in the prompt sent to the Gemini API. Binary files are automatically skipped. Common directories (`.git`, `__pycache__`, `.venv`, `node_modules`) are excluded by default.

## Design philosophy

gprompt makes **one network request** per invocation — the `generateContent` call to `generativelanguage.googleapis.com`. No OAuth flows, no telemetry, no update checks, no plugin fetching, no token refresh.

The only runtime dependency beyond stdlib is `google-genai`. No CLI frameworks, no config libraries, no template engines. If stdlib can do the job, we use stdlib.

This is intentional. See [CONTRIBUTING.md](CONTRIBUTING.md) for details.

## Python version

Requires Python 3.10+ (matching `google-genai` requirement). There is intentionally no higher minimum — 3.10 is sufficient and maximizes portability.

## Appendix: Installing in restricted environments

On machines where `pip` cannot reach `pypi.org`:

**1. Build a wheels folder** (on a machine with internet access):

```bash
git clone https://github.com/krisrowe/gprompt.git
cd gprompt
pip download . -d ./wheels
```

**2. Transfer** the `wheels/` folder to the restricted machine (USB, approved file transfer, etc.).

**3. Install offline**:

```bash
pip install --no-index --find-links ./wheels gprompt
```

**Runtime network access** — once installed, gprompt contacts only `generativelanguage.googleapis.com` (HTTPS/443). No other endpoints. No telemetry, no update checks, no auth redirects.

## License

MIT
