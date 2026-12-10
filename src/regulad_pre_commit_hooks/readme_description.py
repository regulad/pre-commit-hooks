"""The readme-description hook: README.md's lead paragraph is the repository's
description.

The description is repository.description in .github/settings.yml, which the
Settings app (https://github.com/repository-settings/app) gives GitHub. The
lead paragraph is README.md's first top-level paragraph, so headings, HTML
blocks and comments before it are skipped. It's parsed as GitHub reads a
README, CommonMark with GFM's tables and strikethrough, and compared as the
text a reader sees: without its markup, the text of its links and the alt text
of its images kept, and every run of whitespace one space, so that its line
breaks and a YAML folded scalar's agree.

It only checks, and exits with 1 on a difference, which it prints word by word.
Which of the two is right is for whoever reads it to say.
"""

from __future__ import annotations

import difflib
import sys
from pathlib import Path

import yaml
from markdown_it import MarkdownIt
from markdown_it.token import Token

# Relative to the repository's root, where pre-commit runs a hook, and named in
# messages as git names them, whatever the platform.
README = "README.md"
SETTINGS = ".github/settings.yml"


def plain_text(inline: Token) -> str:
    """The text a reader sees of an inline token, whitespace collapsed."""
    parts = []
    for child in inline.children or []:
        if child.type in ("text", "code_inline", "image"):
            # An image's content is its alt text.
            parts.append(child.content)
        elif child.type in ("softbreak", "hardbreak"):
            parts.append(" ")
    return " ".join("".join(parts).split())


def lead_paragraph(markdown: str) -> tuple[int, str] | None:
    """The 1-based line and text of a document's first top-level paragraph."""
    tokens = MarkdownIt("commonmark").enable(["table", "strikethrough"]).parse(markdown)
    for i, token in enumerate(tokens):
        if token.type == "paragraph_open" and token.level == 0:
            line = token.map[0] + 1 if token.map else 1
            return line, plain_text(tokens[i + 1])
    return None


def description(settings: str) -> str | None:
    """repository.description from the Settings app's configuration."""
    config = yaml.safe_load(settings)
    repository = config.get("repository") if isinstance(config, dict) else None
    value = repository.get("description") if isinstance(repository, dict) else None
    return " ".join(value.split()) if isinstance(value, str) else None


def main(argv: list[str] | None = None) -> int:
    for path in (README, SETTINGS):
        if not Path(path).is_file():
            print(f"error: {path} not found.", file=sys.stderr)
            return 1
    paragraph = lead_paragraph(Path(README).read_text(encoding="utf-8"))
    if paragraph is None:
        print(f"error: {README} has no paragraph.", file=sys.stderr)
        return 1
    expected = description(Path(SETTINGS).read_text(encoding="utf-8"))
    if expected is None:
        print(f"error: {SETTINGS} has no repository.description.", file=sys.stderr)
        return 1
    line, text = paragraph
    if text == expected:
        return 0
    print(f"{README}:{line}: its first paragraph isn't repository.description in {SETTINGS}:")
    diff = difflib.unified_diff(
        text.split(),
        expected.split(),
        fromfile=f"{README}:{line}",
        tofile=SETTINGS,
        lineterm="",
    )
    for word in diff:
        print(word)
    return 1


if __name__ == "__main__":
    sys.exit(main())
