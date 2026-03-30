"""Read local files and directories into prompt context."""

import os
import fnmatch
import sys
from pathlib import Path


def is_binary(path):
    """Detect binary files using the null-byte heuristic (first 8KB)."""
    try:
        with open(path, "rb") as f:
            return b"\x00" in f.read(8192)
    except Exception:
        return True


def _is_excluded(rel_path, patterns):
    """Check if a relative path matches any exclusion pattern."""
    rel_str = str(rel_path)
    name = rel_path.name
    for pat in patterns:
        if fnmatch.fnmatch(rel_str, pat) or fnmatch.fnmatch(name, pat):
            return True
    return False


def read_file(path, max_size_kb, exclude_patterns, base, on_limit):
    """Read a single file, returning formatted content or None."""
    try:
        rel = path.relative_to(base)
    except ValueError:
        rel = path

    if _is_excluded(rel, exclude_patterns):
        return None

    if not path.is_file():
        return None

    if is_binary(path):
        return None

    try:
        size_kb = path.stat().st_size / 1024
    except OSError:
        return None

    if size_kb > max_size_kb:
        msg = f"{rel}: {size_kb:.1f}KB exceeds {max_size_kb}KB limit, skipping"
        if on_limit == "fail":
            print(f"Error: {msg}", file=sys.stderr)
            raise SystemExit(1)
        print(f"Warning: {msg}", file=sys.stderr)
        return None

    try:
        content = path.read_text(encoding="utf-8")
        return f"--- File: {rel} ---\n{content}\n"
    except Exception as e:
        print(f"Warning: could not read {rel}: {e}", file=sys.stderr)
        return None


def build_context(paths, exclude_patterns, max_size_kb=100, on_limit="warn"):
    """Collect content from files and directories into prompt context chunks."""
    base = Path.cwd()
    chunks = []

    # Default exclusions for directories that are almost never wanted
    dir_skips = {".git", "__pycache__", ".venv", "node_modules", ".tox"}

    for entry in paths:
        p = Path(entry).resolve()
        if p.is_file():
            chunk = read_file(p, max_size_kb, exclude_patterns, base, on_limit)
            if chunk:
                chunks.append(chunk)
        elif p.is_dir():
            for root, dirs, files in os.walk(p):
                root_path = Path(root)

                # Skip common junk directories
                dirs[:] = [
                    d for d in dirs
                    if d not in dir_skips and not _is_excluded(
                        root_path / d, exclude_patterns
                    )
                ]

                for fname in sorted(files):
                    fpath = root_path / fname
                    chunk = read_file(
                        fpath, max_size_kb, exclude_patterns, base, on_limit
                    )
                    if chunk:
                        chunks.append(chunk)
        else:
            print(f"Warning: {entry} not found, skipping", file=sys.stderr)

    return chunks
