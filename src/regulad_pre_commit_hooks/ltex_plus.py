"""The ltex-plus hook: ltex-cli-plus on the files pre-commit passes.

It runs the ltex-cli-plus on PATH with the shared settings and initialization
options that regulad/dotfiles writes to ~/.config/ltex-plus/. pre-commit starts
an entry without a shell, so nothing in .pre-commit-hooks.yaml can name a file
in the home directory; this module does it instead.

The initialization options set ltex.externalFiles.managedByEditor to false,
which has the server read external setting files itself
(ltex-plus/ltex-ls-plus#192). The settings' ":.vscode/ltex.dictionary.en-US.txt"
entry then reaches the project's own dictionary: the server resolves it
against the workspace folder (ltex-plus/ltex-ls-plus#234), which ltex-cli-plus
sends as its working directory (ltex-plus/lsp-cli-plus#72), the repository's
root that pre-commit runs hooks from.

ltex-cli-plus exits with 3 when it finds anything, and so does the hook.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

SETTINGS_DIRECTORY = Path.home() / ".config" / "ltex-plus"
CLIENT_CONFIGURATION = SETTINGS_DIRECTORY / "settings.json"
INITIALIZATION_OPTIONS = SETTINGS_DIRECTORY / "initialization-options.json"


def main(argv: list[str] | None = None) -> int:
    files = sys.argv[1:] if argv is None else argv
    if not files:
        return 0
    cli = shutil.which("ltex-cli-plus")
    if cli is None:
        print(
            "error: ltex-cli-plus isn't on PATH. regulad/dotfiles installs it; "
            "where it can't be, as in CI, skip this hook with SKIP=ltex-plus.",
            file=sys.stderr,
        )
        return 1
    missing = [str(path) for path in (CLIENT_CONFIGURATION, INITIALIZATION_OPTIONS) if not path.is_file()]
    if missing:
        print(f"error: {' and '.join(missing)} not found; regulad/dotfiles writes them.", file=sys.stderr)
        return 1
    return subprocess.call(
        [
            cli,
            f"--client-configuration={CLIENT_CONFIGURATION}",
            f"--initialization-options={INITIALIZATION_OPTIONS}",
            *files,
        ]
    )


if __name__ == "__main__":
    sys.exit(main())
