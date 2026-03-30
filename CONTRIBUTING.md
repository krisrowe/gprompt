# Contributing to gprompt

## Design philosophy

gprompt exists to be the simplest possible way to send a prompt to Google's Gemini API with local file context. It makes exactly **one network request** per invocation — the `generateContent` call to the Gemini API. No auth flows, no telemetry, no update checks, no plugin fetching, no token refresh dances.

**Local dependencies**: stdlib + `google-genai`. That's it. No CLI frameworks (argparse is stdlib), no config libraries, no template engines. If stdlib can do the job, use stdlib.

**Network dependencies**: The only remote endpoint touched is `generativelanguage.googleapis.com` (the Gemini API). The API key is read from the environment by the SDK itself. There are no OAuth flows, no browser-based login, no credential stores.

This minimalism is intentional and load-bearing — don't erode it.

## Periodic maintenance

### Model defaults and known models list

The default model and known models list need periodic updates as Google releases new models.

**Places to update:**

| What | File | Location |
|------|------|----------|
| Default model | `src/gprompt/client.py` | `DEFAULT_MODEL` constant |
| Known models list | `src/gprompt/client.py` | `KNOWN_MODELS` list |
| Models table | `README.md` | "Models" section |
| Default in options table | `README.md` | "Options" section, `--model` row |

**Constraints we deliberately do NOT have:**
- No model validation against a local list — the SDK/API validates server-side. `KNOWN_MODELS` is for help text only.
- No model alias system — pass exact model IDs. Aliases add complexity and go stale.
- No config file for model defaults — environment is enough. If you want a different default, alias it in your shell.

**When to update:**
- When Google promotes a new stable model (e.g., a 3.x model exits preview)
- When a model is deprecated or removed
- Reference: https://ai.google.dev/gemini-api/docs/models

### Python version

`requires-python = ">=3.10"` matches `google-genai`'s own requirement. Don't raise this without reason — lower floors mean wider portability.
