"""The codebook hook: Codebook's lint on the files pre-commit passes.

It runs the codebook-lsp on PATH, which reads its global configuration from
%APPDATA%\\codebook on Windows and $XDG_CONFIG_HOME/codebook or
~/.config/codebook elsewhere. regulad/dotfiles writes that file: only the
names code defines are checked (include_tags = ["identifier"]), with LTeX+'s
shared dictionary as its words. Without it, Codebook would check comments and
strings too, so the hook refuses to run.

codebook-lsp lint exits with 1 when it finds anything, and so does the hook.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path


def global_config() -> Path:
    """The path Codebook reads its global configuration from."""
    if sys.platform == "win32":
        return Path(os.environ["APPDATA"]) / "codebook" / "codebook.toml"
    xdg = os.environ.get("XDG_CONFIG_HOME")
    base = Path(xdg) if xdg else Path.home() / ".config"
    return base / "codebook" / "codebook.toml"


def main(argv: list[str] | None = None) -> int:
    files = sys.argv[1:] if argv is None else argv
    if not files:
        return 0
    cli = shutil.which("codebook-lsp")
    if cli is None:
        print(
            "error: codebook-lsp isn't on PATH. regulad/dotfiles installs it; "
            "where it can't be, as in CI, skip this hook with SKIP=codebook.",
            file=sys.stderr,
        )
        return 1
    config = global_config()
    if not config.is_file():
        print(f"error: {config} not found; regulad/dotfiles writes it.", file=sys.stderr)
        return 1
    return subprocess.call([cli, "lint", *files])


if __name__ == "__main__":
    sys.exit(main())
