# `pre-commit-hooks`

The [pre-commit](https://pre-commit.com) hooks that regulad's projects use.

## `ltex-plus`

Checks the prose in a project's documentation and content with
[LTeX+](https://ltex-plus.github.io/ltex-plus/), LanguageTool for markup: Markdown, READMEs included, MDX, LaTeX,
reStructuredText, AsciiDoc, Org and Typst files, by extension. A license file is left alone, vendored copies included,
since its text stays exactly as published. Any finding fails the hook, and `ltex-cli-plus` prints each one with its
rule.

```yaml
repos:
  - repo: https://github.com/regulad/pre-commit-hooks
    rev: <full commit SHA>  # frozen: <release>
    hooks:
      - id: ltex-plus
```

It runs the `ltex-cli-plus` on `PATH`, with the shared settings in `~/.config/ltex-plus/`: `settings.json` and
`initialization-options.json`. [regulad/dotfiles](https://github.com/regulad/dotfiles) installs all three, and its
`docs/language-servers.md` says what the settings hold. Where they aren't installed, as in CI, skip the hook:
`SKIP=ltex-plus`.

`ltex-cli-plus` needs ltex-plus/lsp-cli-plus#72, which sends the repository's root as the workspace folder and the
initialization options, and ltex-plus/ltex-ls-plus#234, which resolves the dictionary's path against it. Prices take two
more: without ltex-plus/ltex-ls-plus#238, a long paragraph with a `$` in it stops the check, and without #237, MDX reads
`$` as the start of TeX math. Until LTeX+ releases them, regulad/dotfiles installs a build that has them.

### A project's own words

A word that LanguageTool doesn't know, and that the project uses as a word rather than as code, goes in
`.vscode/ltex.dictionary.en-US.txt`, one per line, in UTF-8. VS Code's LTeX+ reads that file by itself, and its "Add to
dictionary" writes there; the shared settings point every other client, this hook included, at the same file. Commit it,
and keep the rest of `.vscode/` out of the repository unless the project needs it there:

```gitignore
.vscode/*
!.vscode/ltex.dictionary.en-US.txt
```

To exclude more than licenses, such as vendored code, give the hook its own `exclude`. It replaces the hook's, so keep
the license pattern from [`.pre-commit-hooks.yaml`](.pre-commit-hooks.yaml) in it.

## `codebook`

Checks the spelling of the names code defines with [Codebook](https://github.com/blopker/codebook): the functions,
types, parameters, fields, variables, constants, and modules a program declares, split at `camelCase` and `snake_case`,
where they're defined rather than where they're used. Comments and strings aren't checked; prose is `ltex-plus`'s. It
runs on the programming languages Codebook supports, by extension, and any finding fails it.

```yaml
      - id: codebook
```

It runs the `codebook-lsp` on `PATH` with the global `codebook.toml` that
[regulad/dotfiles](https://github.com/regulad/dotfiles) writes: identifiers only, with LTeX+'s shared dictionary as its
words. Where they aren't installed, as in CI, skip the hook: `SKIP=codebook`.

## `readme-description`

Checks that the first paragraph of `README.md` is the repository's description, `repository.description` in
`.github/settings.yml`, which the [Settings app](https://github.com/repository-settings/app) gives GitHub. Headings,
HTML blocks and comments before the paragraph are skipped. The paragraph is compared as the text a reader sees: its
Markdown gone, but for the text of its links and the alt text of its images, and its line breaks spaces, so that it can
be wrapped as the rest of the README is, and the description folded (`>-`). It runs whenever either file changes, and
prints a difference word by word. It only checks: which of the two is right is yours to say.

```yaml
      - id: readme-description
```

## `ai-usage-disclosure`

Checks that `README.md` discloses LLM use wherever the history shows agents helped build the repository: when its first
commit carries an agent trailer, or more than half of its commits do. An agent trailer is a `Co-authored-by` whose
address is at `anthropic.com`, `openai.com`, `alibabacloud.com`, or `alibaba-inc.com`, or a subdomain of one, as Claude
Code, Codex, and Qwen Code write them, or any `Assisted-by`. Every commit reachable from `HEAD` counts, merges included, and so does the commit
being made, which is why it runs at the `commit-msg` stage.

The disclosure is a sentence that names the harnesses and models that helped, with `<!--AI_USAGE_DISCLOSED-->` right
above it, in a section that suits the README, as here. The hook looks only for the tag, in `README.md` as it's staged,
so the tag never goes in without the sentence. Only an HTML comment counts: the tag in a code block or a code span, as
in this example, doesn't.

```markdown
## LLM usage

<!--AI_USAGE_DISCLOSED-->
Anthropic's Claude Code using the model Claude Opus 5.5 was used to accelerate the iteration of this project.
```

When the tag is missing, it prints the counts and the agent trailers it found. It can't count a shallow clone's history,
and fails there.

```yaml
      - id: ai-usage-disclosure
```

The `commit-msg` stage has to be installed: `default_install_hook_types: [pre-commit, commit-msg]` in the project's
config, or `pre-commit install --hook-type commit-msg`.

## LLM usage

<!--AI_USAGE_DISCLOSED-->
Anthropic's Claude Code using the model Claude Opus 5.5 was used to accelerate the iteration of this project.

## License

This program is free software: you can redistribute it and/or modify it under the terms of the GNU Affero General Public
License as published by the Free Software Foundation, either version 3 of the License, or (at your option) any later
version. See [LICENSE.md](LICENSE.md).
