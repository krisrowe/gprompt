"""CLI entry point for gprompt."""

import argparse
import sys

from gprompt.client import send_prompt, DEFAULT_MODEL, KNOWN_MODELS
from gprompt.context import build_context


def main():
    parser = argparse.ArgumentParser(
        prog="gprompt",
        description="Send prompts to the Gemini API with local file context.",
    )
    parser.add_argument(
        "prompt",
        help="The prompt to send. Use '-' to read from stdin.",
    )
    parser.add_argument(
        "paths",
        nargs="*",
        help="Files or directories to include as context.",
    )
    parser.add_argument(
        "-e", "--exclude",
        action="append",
        default=[],
        help="Glob pattern to exclude (can be repeated).",
    )
    parser.add_argument(
        "--max-size",
        type=int,
        default=100,
        help="Max file size in KB (default: 100).",
    )
    parser.add_argument(
        "--on-limit",
        choices=["skip", "warn", "fail"],
        default="warn",
        help="Behavior when a file exceeds max-size (default: warn).",
    )
    models_list = ", ".join(KNOWN_MODELS)
    parser.add_argument(
        "-m", "--model",
        default=None,
        help=(
            f"Gemini model to use (default: {DEFAULT_MODEL}). "
            f"Known models: {models_list}. "
            "Any valid model ID works; this list changes frequently. "
            "See https://ai.google.dev/gemini-api/docs/models"
        ),
    )
    parser.add_argument(
        "-s", "--stats",
        action="store_true",
        help="Print execution stats to stderr.",
    )

    args = parser.parse_args()

    # Read prompt
    prompt = sys.stdin.read() if args.prompt == "-" else args.prompt

    # Build context from files/dirs
    context_chunks = build_context(
        args.paths,
        args.exclude,
        max_size_kb=args.max_size,
        on_limit=args.on_limit,
    )

    # Assemble final prompt
    if context_chunks:
        full_prompt = (
            f"Context:\n\n{''.join(context_chunks)}\n\nPrompt: {prompt}"
        )
    else:
        full_prompt = prompt

    # Send to Gemini
    result = send_prompt(full_prompt, model=args.model)

    if args.stats:
        print(f"--- Stats ---", file=sys.stderr)
        print(f"Model: {result['model']}", file=sys.stderr)
        print(f"Latency: {result['latency']:.2f}s", file=sys.stderr)
        print(f"Prompt size: {len(full_prompt)} chars", file=sys.stderr)
        print(f"Response size: {len(result['text'])} chars", file=sys.stderr)
        if context_chunks:
            print(f"Context files: {len(context_chunks)}", file=sys.stderr)
        print(f"-------------", file=sys.stderr)

    print(result["text"])


if __name__ == "__main__":
    main()
