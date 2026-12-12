# Agent notes for `regulad/pre-commit-hooks`

This repository holds regulad's [pre-commit](https://pre-commit.com) hooks, which other projects add by their IDs.
[README.md](README.md) says what each does and how a project uses it.

## Layout

- `.pre-commit-hooks.yaml` defines the hooks; pre-commit requires it at the repository's root.
- A hook that needs code is Python, a module of its own in `src/regulad_pre_commit_hooks/`, run by a console script in
  `pyproject.toml`'s `[project.scripts]`, which the hook's `entry` names. In each Python hook's environment, pre-commit
  installs the package. It keeps no dependency it can do without: `markdown-it-py` and `PyYAML`, for
  `readme-description`, parse what the standard library can't.
- `pyproject.toml` builds with `uv_build`, which finds the package at `src/` by its normalized name.

## The `ltex-plus` hook

- It runs the `ltex-cli-plus` that `regulad/dotfiles` installs, with the settings that dotfiles writes to
  `~/.config/ltex-plus/`. A shared settings file in the home directory is why it's Python and not `language: system`:
  pre-commit starts an entry without a shell, so `~` in `entry` or `args` stays as it is.
- The settings and LTeX+'s behavior belong to dotfiles (`docs/language-servers.md` there). This repository only runs
  them.
- The file selection lives in `.pre-commit-hooks.yaml`, not in the module: a project narrows or widens it with `files`,
  `types_or` or `exclude` in its own config.

## The `codebook` hook

- It runs the `codebook-lsp` that `regulad/dotfiles` installs, which reads the global `codebook.toml` dotfiles writes.
  The module checks that file is there first: without it, Codebook checks comments and strings too.
- Its file selection is the programming languages Codebook supports, by extension, as the Claude Code plugin for
  Codebook in dotfiles has them.

## The `readme-description` hook

- It checks that `README.md`'s first top-level paragraph is `repository.description` in `.github/settings.yml`, from
  which the Settings app sets the repository's description on GitHub. It reads that file, not GitHub's API, so it runs
  offline and in CI, and checks what a commit will set.
- No hook was found that does this (2026-12-10): `git-a-grip`'s hooks keep other parts of a README in sync.
- The README is parsed by `markdown-it-py`, as CommonMark with its `table` and `strikethrough` rules, from GFM. Its
  `gfm-like` preset also turns on `linkify`, which needs `linkify-it-py` (`Linkify enabled but not installed`, 4.3.0).
  The paragraph is compared as plain text, since GitHub shows a description as it's written, without Markdown.
- It only checks, and fixes neither file: either could be the one that's wrong.

## The `ai-usage-disclosure` hook

- It carries out the README disclosure of LLM use that the `regulad-llm-usage` skill in `regulad/skills` sets out. The
  rule, and the sentence it asks for, are the skill's; the hook checks only for the tag.
- It runs at the `commit-msg` stage, set in `.pre-commit-hooks.yaml`, so that the commit being made counts: pre-commit
  passes the message file as its only argument, and `git interpret-trailers --parse` reads its trailers as git will.
  A hook's own `stages` outlasts a project's `default_stages` (`_hook` in pre-commit 4.7.0's `repository.py`).
- It reads the history with one `git log`, `%P` and `%(trailers:key=Co-authored-by,key=Assisted-by,unfold)` per
  commit, and `README.md` from the index with `git show :README.md`.
- It parses the README with `markdown-it-py`, as CommonMark, and counts the tag only in an HTML block or inline HTML. A
  plain search found it in this README's own example, in a fenced code block, and passed a repository that discloses
  nothing (0.4.0).
- It fails on a shallow clone, whose history it can't count, rather than pass by mistake.

## Testing a hook

- `pre-commit try-repo <this checkout> <id> --files <files>`, run from a project's root, runs a hook as that project
  would, uncommitted changes included. Try it on a project with real content too, such as `regulad/landing`'s `content/`
  or `regulad/doppelganger`'s pages.
- `try-repo` adds only tracked changes, so stage a new module first. It fails when the project and this checkout are on
  different Windows drives (`path is on mount 'D:', start on mount 'E:'`, 4.7.0).
- A `commit-msg` hook takes `--hook-stage commit-msg --commit-msg-filename <file>`, with the file inside the project.

## Versioning

- Semantic Versioning, in `pyproject.toml`: the hooks' IDs, their file selection and what they accept are the interface
  projects depend on. A release is a tag, `v<version>`, which `pre-commit autoupdate --freeze` and Dependabot read.

## Commits

- Conventional commits: `<type>(<scope>): <summary>`. The scope is a hook's ID, such as `ltex-plus`, or the area
  changed: `pre-commit`, `dependabot`, `settings`, `agents` for this file, or `readme`.
