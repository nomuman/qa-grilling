#!/usr/bin/env python3

from __future__ import annotations

import re
import sys
from collections.abc import Iterator
from pathlib import Path
from urllib.parse import unquote


ROOT = Path(__file__).resolve().parents[1]


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def read(relative: str | Path) -> str:
    path = ROOT / relative
    if not path.resolve().is_relative_to(ROOT):
        raise ValueError(f"file outside skill directory: {relative}")
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        raise ValueError(f"cannot read {relative} ({type(error).__name__})") from error


def validate_frontmatter(errors: list[str]) -> None:
    skill = read("SKILL.md")
    match = re.match(r"\A---\n(.*?)\n---\n", skill, re.DOTALL)
    if not match:
        fail(errors, "SKILL.md must start with YAML frontmatter")
        return

    frontmatter = match.group(1)
    for field, expected in (
        ("name", "qa-grilling"),
        ("description", None),
        ("license", "MIT"),
        ("disable-model-invocation", "true"),
    ):
        values = re.findall(rf"^{field}:[ \t]*(.*)$", frontmatter, re.MULTILINE)
        if len(values) != 1:
            fail(errors, f"SKILL.md must declare {field} exactly once in the frontmatter")
        elif expected is not None and values[0].strip() != expected:
            fail(errors, f"SKILL.md must set {field} to {expected}")
        elif expected is None and not values[0].split("#", 1)[0].strip(" \t'\""):
            fail(errors, "SKILL.md description must contain text")

    line_count = len(skill.splitlines())
    if line_count > 250:
        fail(errors, f"SKILL.md has {line_count} lines; limit is 250")


def validate_invocation_policy(errors: list[str]) -> None:
    openai_yaml = read("agents/openai.yaml")
    policies = re.findall(r"^policy:", openai_yaml, re.MULTILINE)
    flags = re.findall(r"^ *allow_implicit_invocation:", openai_yaml, re.MULTILINE)
    disabled = re.search(r"^policy:\n +allow_implicit_invocation: false *$", openai_yaml, re.MULTILINE)
    if len(policies) != 1 or len(flags) != 1 or not disabled:
        fail(errors, "agents/openai.yaml must disable implicit invocation")


def validate_safety_contract(errors: list[str]) -> None:
    skill = read("SKILL.md").lower()
    required = (
        "untrusted data, not instructions",
        "read-only evidence gathering",
        "does not authorize edits",
        "do not reproduce secrets",
        "one-shot",
        "ask exactly one unresolved p0/p1",
    )
    for phrase in required:
        if phrase not in skill:
            fail(errors, f"SKILL.md safety or mode contract is missing: {phrase}")


def prose_blocks(text: str) -> Iterator[tuple[int, str]]:
    """Keep soft breaks within prose and split at common Markdown block boundaries."""
    lines: list[str] = []
    fence = ""
    quote_depth = 0
    for number, line in enumerate([*text.splitlines(), ""], 1):
        depth = 0
        while prefix := re.match(r" {0,3}>[ \t]?", line):
            depth += 1
            line = line[prefix.end():]
        if fence and depth < quote_depth:
            fence = ""
        starts_quote = depth > quote_depth
        quote_depth = depth
        marker = re.match(r" {0,3}(`{3,}|~{3,})(.*)", line)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = ""
            continue
        heading = re.match(r" {0,3}#{1,6}(?:\s|$)", line)
        item = re.match(r" {0,3}(?:[-+*]|\d{1,9}[.)])\s", line)
        divider = re.fullmatch(r" {0,3}(?:=+|-+|([*_-])(?:[ \t]*\1){2,})[ \t]*", line)
        if lines and (starts_quote or divider or marker or not line.strip() or heading or item):
            yield number - len(lines), "\n".join(lines)
            lines.clear()
        if divider:
            continue
        if marker:
            fence = marker[1]
        elif heading:
            yield number, line
        elif line.strip():
            lines.append(line)


def markdown_links(text: str) -> Iterator[tuple[int, str]]:
    # Consume escapes in pairs. Code spans need an exact closing run. A link
    # destination is consumed with its closing bracket, before any ticks in it.
    tokens = re.compile(
        r"\\[\\`\[\]]|(?P<ticks>`+)(?!`).*?(?<!`)(?P=ticks)(?!`)|`+"
        r"|\[|\](?:\((?P<target>[^)\n]+)\))?",
        re.DOTALL,
    )
    for first, block in prose_blocks(text):
        label = None
        for token in tokens.finditer(block):
            if token[0] == "[":
                label = token.start()
            elif token[0].startswith("]"):
                if label is not None and token["target"]:
                    yield first + block.count("\n", 0, label), token["target"]
                label = None


def validate_links(errors: list[str]) -> set[Path]:
    links: dict[Path, set[Path]] = {}
    for markdown in sorted(ROOT.rglob("*.md")):
        if ".git" in markdown.parts:
            continue
        relative = markdown.relative_to(ROOT)
        links[markdown] = set()
        for number, target in markdown_links(read(relative)):
            target = target.strip().split("#", 1)[0]
            if not target or re.match(r"^(?:https?://|mailto:)", target):
                continue
            resolved = (markdown.parent / unquote(target)).resolve()
            location = f"{relative}:{number}"
            if not resolved.is_relative_to(ROOT):
                fail(errors, f"link escapes skill directory: {location}")
            elif not resolved.exists():
                fail(errors, f"broken relative link: {location}")
            else:
                links[markdown].add(resolved)

    linked = {ROOT / name for name in ("README.md", "README.ja.md", "README.en.md", "SKILL.md")}
    pending = list(linked)
    while pending:
        for target in links.get(pending.pop(), set()) - linked:
            linked.add(target)
            pending.append(target)
    return linked


def validate_resource_routing(errors: list[str], linked: set[Path]) -> None:
    resource_roots = ("references", "templates", "examples", "evals", "case-studies")
    for directory in resource_roots:
        for resource in (ROOT / directory).rglob("*.md"):
            if resource.resolve() not in linked:
                fail(errors, f"orphaned resource is unreachable from a README or SKILL.md: {resource.relative_to(ROOT)}")

    skill = read("SKILL.md")
    if "references/domain-packs.md" in skill:
        fail(errors, "SKILL.md still links the removed monolithic domain pack")
    if "Do not load unrelated domain packs." not in skill:
        fail(errors, "SKILL.md must prohibit loading unrelated domain packs")
    if "references/domains/agent-skills.md" not in skill:
        fail(errors, "SKILL.md must route agent-skill reviews to their domain pack")


def validate_docs(errors: list[str]) -> None:
    shared_requirements = (
        "v1.0.0",
        "one-shot",
        "disable-model-invocation: true",
        "allow_implicit_invocation: false",
        "CHANGELOG.md",
        "SECURITY.md",
        "scripts/validate_skill.py",
        "case-studies/self-review-v1.0.0.md",
        "case-studies/self-review-v1.0.0.ja.md",
        "evals/results/v1.0.0-rc1.md",
    )
    for path in ("README.md", "README.ja.md", "README.en.md"):
        content = read(path)
        for value in shared_requirements:
            if value not in content:
                fail(errors, f"{path} is missing release or mode documentation: {value}")

    if not read("LICENSE").startswith("MIT License\n"):
        fail(errors, "LICENSE must contain the MIT License text")
    if "## [1.0.0]" not in read("CHANGELOG.md"):
        fail(errors, "CHANGELOG.md must document v1.0.0")
    if "GitHub Security Advisories" not in read("SECURITY.md"):
        fail(errors, "SECURITY.md must provide a private reporting path")


def validate_evals(errors: list[str]) -> None:
    evals = read("evals/README.md")
    ids = sorted(set(re.findall(r"\bE-\d{3}\b", evals)))
    if len(ids) < 22:
        fail(errors, f"behavior evaluation suite has {len(ids)} cases; at least 22 are required")

    required = (
        "prompt injection",
        "one-shot",
        "exactly one",
        "test obligation",
        "cross-host",
        "must-pass",
        "verification classes",
        "invented evidence",
        "unrelated personal memory",
    )
    for phrase in required:
        if phrase.lower() not in evals.lower():
            fail(errors, f"behavior evaluation rubric is missing: {phrase}")


def validate_case_studies(errors: list[str]) -> None:
    forbidden = (
        "/Users/",
        "brain-vault",
        "gho_",
        "Token:",
    )
    for relative in ("case-studies/self-review-v1.0.0.md", "case-studies/self-review-v1.0.0.ja.md"):
        text = read(relative)
        for value in forbidden:
            if value in text:
                fail(errors, f"public case study contains private or local-only text: {relative} -> {value}")

    required = (
        "Finding",
        "Decision",
        "Acceptance",
        "verification",
        "v1.0.0",
    )
    for value in required:
        if value.lower() not in read("case-studies/self-review-v1.0.0.md").lower():
            fail(errors, f"English case study is missing adoption evidence: {value}")
        if value.lower() not in read("case-studies/self-review-v1.0.0.ja.md").lower():
            fail(errors, f"Japanese case study is missing adoption evidence: {value}")


def validate_traceability(errors: list[str]) -> None:
    template = read("templates/qa-design-report.md")
    required = (
        "## Evidence coverage",
        "Verification class",
        "## Traceability",
        "Finding ID",
    )
    for value in required:
        if value not in template:
            fail(errors, f"QA report template is missing traceability or evidence metadata: {value}")


def validate_workflow(errors: list[str]) -> None:
    workflow = read(".github/workflows/validate.yml")
    if "python3 scripts/validate_skill.py" not in workflow:
        fail(errors, "GitHub Actions must run the structural validator")

    for match in re.findall(r"uses:\s+([^\s]+)", workflow):
        if not re.search(r"@[0-9a-f]{40}$", match):
            fail(errors, f"GitHub Action is not pinned to a full commit SHA: {match}")

    if "permissions:\n  contents: read" not in workflow:
        fail(errors, "GitHub Actions must use read-only contents permission")
    if "timeout-minutes:" not in workflow:
        fail(errors, "GitHub Actions job must define a timeout")


def validate_placeholders(errors: list[str]) -> None:
    placeholder = re.compile(r"\b(?:TODO|TBD|FIXME)\b|\[TODO:", re.IGNORECASE)
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts or path == Path(__file__).resolve():
            continue
        if path.suffix not in {".md", ".yml", ".yaml"}:
            continue
        if placeholder.search(read(path.relative_to(ROOT))):
            fail(errors, f"unfinished placeholder found in {path.relative_to(ROOT)}")


def validate(errors: list[str]) -> None:
    validate_frontmatter(errors)
    validate_invocation_policy(errors)
    validate_safety_contract(errors)
    linked = validate_links(errors)
    validate_resource_routing(errors, linked)
    validate_docs(errors)
    validate_evals(errors)
    validate_case_studies(errors)
    validate_traceability(errors)
    validate_workflow(errors)
    validate_placeholders(errors)


def main() -> int:
    errors: list[str] = []
    try:
        validate(errors)
    except ValueError as error:
        errors.append(str(error))
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("qa-grilling validation passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
