# Agent notes for `regulad/pre-commit-hooks`

This repository holds regulad's [pre-commit](https://pre-commit.com) hooks, which other projects add by their IDs.
[README.md](README.md) says what each does and how a project uses it.

## Layout

- `.pre-commit-hooks.yaml` defines the hooks; pre-commit requires it at the repository's root.
- A hook that needs code is Python, a module of its own in `src/regulad_pre_commit_hooks/`, run by a console script in
  `pyproject.toml`'s `[project.scripts]`, which the hook's `entry` names. In each Python hook's environment, pre-commit
  installs the package. It has no dependencies, and keeps none it can do without.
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

## Testing a hook

- `pre-commit try-repo <this checkout> <id> --files <files>`, run from a project's root, runs a hook as that project
  would, uncommitted changes included. Try it on a project with real content too, such as `regulad/landing`'s `content/`
  or `regulad/doppelganger`'s pages.

## Versioning

- Semantic Versioning, in `pyproject.toml`: the hooks' IDs, their file selection and what they accept are the interface
  projects depend on. A release is a tag, `v<version>`, which `pre-commit autoupdate --freeze` and Dependabot read.

## Commits

- Conventional commits: `<type>(<scope>): <summary>`. The scope is a hook's ID, such as `ltex-plus`, or the area
  changed: `pre-commit`, `dependabot`, `settings`, `agents` for this file, or `readme`.
