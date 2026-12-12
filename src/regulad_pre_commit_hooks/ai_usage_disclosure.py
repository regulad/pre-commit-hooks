"""The ai-usage-disclosure hook: a repository that LLM agents helped build says
so in README.md.

A repository qualifies when its first commit carries an agent trailer, or when
more than half of its commits do. An agent trailer is a Co-authored-by whose
email address is at one of AGENT_DOMAINS or a subdomain of one, or an
Assisted-by of any kind. Every commit reachable from HEAD counts, merges
included, and so does the commit being made: at the commit-msg stage,
pre-commit passes the hook its message file.

README.md discloses it with TAG, an HTML comment right above the sentence that
says which agents helped. The hook only looks for the tag; the sentence is the
author's to write. It reads README.md from the index, which is what the commit
will hold, and parses it as CommonMark, so that only an HTML comment counts:
the tag in a code block or a code span, as in an example, doesn't.

It exits with 1 when the repository qualifies and the tag is missing, and when
the history is shallow, since then it can't count.
"""

from __future__ import annotations

import re
import subprocess
import sys
from collections import Counter
from email.utils import parseaddr

from markdown_it import MarkdownIt

# Relative to the repository's root, where pre-commit runs a hook.
README = "README.md"
TAG = "<!--AI_USAGE_DISCLOSED-->"
TAG_PATTERN = re.compile(r"<!--\s*AI_USAGE_DISCLOSED\s*-->")
# The domains of the addresses agents' harnesses put in their Co-authored-by
# trailers: Claude Code's noreply@anthropic.com, Codex's noreply@openai.com
# (codex@openai.com in older commits), and Qwen Code's
# qwen-coder@alibabacloud.com and noreply@alibaba-inc.com.
AGENT_DOMAINS = ("anthropic.com", "openai.com", "alibabacloud.com", "alibaba-inc.com")
# Separates a commit's parents from its trailers in the log's format.
FIELD = "\x1f"


def git(*args: str) -> str | None:
    """A git command's output, or None if it fails."""
    result = subprocess.run(["git", *args], check=False, capture_output=True)
    if result.returncode != 0:
        return None
    return result.stdout.decode("utf-8", errors="replace")


def tagged(markdown: str) -> bool:
    """Whether a document holds the tag as an HTML comment, block or inline."""
    for token in MarkdownIt("commonmark").parse(markdown):
        if token.type == "html_block" and TAG_PATTERN.search(token.content):
            return True
        for child in token.children or []:
            if child.type == "html_inline" and TAG_PATTERN.search(child.content):
                return True
    return False


def agent_trailer(line: str) -> str | None:
    """The value of a trailer line if it's an agent's, else None."""
    key, colon, value = line.partition(":")
    if not colon:
        return None
    key = key.strip().lower()
    value = value.strip()
    if key == "assisted-by":
        return value
    if key == "co-authored-by":
        domain = parseaddr(value)[1].rpartition("@")[2].lower()
        if any(domain == agent or domain.endswith("." + agent) for agent in AGENT_DOMAINS):
            return value
    return None


def agents(trailers: str) -> set[str]:
    """The agent trailers' values among a commit's trailer lines."""
    return {value for line in trailers.splitlines() if (value := agent_trailer(line)) is not None}


def history() -> list[tuple[bool, set[str]]]:
    """Each commit reachable from HEAD, newest first: whether it's a root
    commit, and its agent trailers' values. Empty on an unborn branch."""
    if git("rev-parse", "--verify", "--quiet", "HEAD") is None:
        return []
    log = git("log", "-z", f"--format=%P{FIELD}%(trailers:key=Co-authored-by,key=Assisted-by,unfold)", "HEAD")
    commits = []
    for record in (log or "").split("\0"):
        parents, field, trailers = record.partition(FIELD)
        if field:
            commits.append((not parents.strip(), agents(trailers)))
    return commits


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    readme = git("show", f":{README}")
    if readme is not None and tagged(readme):
        return 0
    if git("rev-parse", "--is-shallow-repository") == "true\n":
        print(
            "error: the history is shallow, so the commits can't be counted. "
            "Fetch all of it with `git fetch --unshallow`.",
            file=sys.stderr,
        )
        return 1
    commits = history()
    if args:
        # The commit being made, whose message pre-commit passes at the
        # commit-msg stage. It's a root commit when there's no history yet.
        trailers = git("interpret-trailers", "--parse", args[0]) or ""
        commits.insert(0, (not commits, agents(trailers)))
    roots = [found for root, found in commits if root]
    # The first commit is the oldest root, the last in the log's order.
    first = bool(roots) and bool(roots[-1])
    assisted = sum(1 for _, found in commits if found)
    if not first and assisted * 2 <= len(commits):
        return 0
    reason = f"agent trailers mark {assisted} of its {len(commits)} commits"
    if first:
        reason += ", the first commit among them"
    where = f"{README} has no {TAG}" if readme is not None else f"there is no {README}"
    print(f"{where}, but LLM agents helped build this repository: {reason}. Their trailers name:")
    names = Counter(value for _, found in commits for value in found)
    for value, count in names.most_common():
        print(f"  {value}: {count} commit{'s' if count != 1 else ''}")
    print(f"Say so in {README}, with {TAG} right above the sentence.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
