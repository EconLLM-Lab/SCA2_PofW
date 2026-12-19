#!/usr/bin/env python3
"""Validate local links, anchors and skill frontmatter for the SCA2 researcher docs.

Standard library only. No network, no build, no model or data access.

Usage:
    python3 docs/validate_docs.py [ROOT] [--json]

ROOT defaults to the repository root (parent of the directory holding this
script). Checks:
  - Markdown local file links and #anchor targets in the curated docs.
  - HTML local href/src targets and element ids in docs/index.html.
  - YAML frontmatter of skills/*/SKILL.md (name, description length, fences)
    and the local links and anchors in the curated skill body.

External URLs (http, https, mailto) are not fetched and are counted, not
checked. Exit 0 when every check passes, 1 when something is broken.
"""
from __future__ import annotations

import html.parser
import json
import re
import sys
from pathlib import Path

# Curated documentation set. Paths are relative to ROOT.
MD_FILES = [
    "README.md",
    "DATA.md",
    "CONTRIBUTING.md",
    "REPLICATE_WITH_AN_AGENT.md",
    "THIRD_PARTY_NOTICES.md",
    "docs/README.md",
    "docs/tutorial-harbor.md",
    "docs/tutorial-paper-replication.md",
]
HTML_FILES = ["docs/index.html"]
SKILL_FILES = ["skills/sca2-research/SKILL.md"]

MD_LINK = re.compile(r"!?\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
MD_IMAGE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
MD_INLINE = re.compile(r"\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
SCHEME = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
FENCE = re.compile(r"^\s*(```|~~~)")


def slug(text: str) -> str:
    """GitHub-style heading anchor: lowercase, drop punctuation, spaces to '-'."""
    text = re.sub(r"[`*_]", "", text).strip().lower()
    text = re.sub(r"[^\w\s-]", "", text)
    return re.sub(r"\s+", "-", text)


def markdown_headings(text: str) -> set[str]:
    out, in_fence = set(), False
    for line in text.splitlines():
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = HEADING.match(line)
        if m:
            out.add(slug(m.group(2)))
    return out


class HtmlIndex(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: set[str] = set()
        self.links: list[tuple[str, str]] = []  # (attr, value)

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if "id" in d:
            self.ids.add(d["id"])
        if tag in ("a", "link") and "href" in d:
            self.links.append(("href", d["href"]))
        if tag in ("img", "script", "source") and "src" in d:
            self.links.append(("src", d["src"]))


def strip_fences(text: str) -> str:
    out, in_fence = [], False
    for line in text.splitlines():
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        if not in_fence:
            out.append(line)
    return "\n".join(out)


def md_targets(text: str) -> list[str]:
    """Targets of Markdown images, then links, with fenced code ignored.

    Images are removed before links are matched so the outer target of a
    linked badge like [![alt](img.svg)](index.html) is still seen.
    """
    body = strip_fences(text)
    targets = []
    for m in MD_IMAGE.finditer(body):
        targets.append(m.group(2))
    body = MD_IMAGE.sub("", body)
    for m in MD_INLINE.finditer(body):
        targets.append(m.group(2))
    return targets


def check_markdown(root: Path, rel: str, errors: list[str], stats: dict) -> None:
    path = root / rel
    if not path.is_file():
        errors.append(f"{rel}: file listed for validation is missing")
        return
    text = path.read_text(encoding="utf-8")
    own_anchors = markdown_headings(text)
    for target in md_targets(text):
        if SCHEME.match(target):
            stats["external"] += 1
            continue
        file_part, _, anchor = target.partition("#")
        if file_part:
            resolved = (path.parent / file_part).resolve()
            stats["local"] += 1
            if not resolved.is_file():
                errors.append(f"{rel}: broken link '{target}' -> {resolved}")
                continue
        else:
            resolved = path
            stats["anchors"] += 1
            if anchor and anchor not in own_anchors:
                errors.append(f"{rel}: missing anchor '{target}'")
            continue
        if anchor:
            if resolved.suffix.lower() in (".md", ".markdown"):
                if anchor not in markdown_headings(resolved.read_text(encoding="utf-8")):
                    errors.append(f"{rel}: missing anchor '{target}'")
            elif resolved.suffix.lower() in (".html", ".htm"):
                idx = HtmlIndex()
                idx.feed(resolved.read_text(encoding="utf-8"))
                if anchor not in idx.ids:
                    errors.append(f"{rel}: missing anchor '{target}'")


def check_html(root: Path, rel: str, errors: list[str], stats: dict) -> None:
    path = root / rel
    if not path.is_file():
        errors.append(f"{rel}: file listed for validation is missing")
        return
    idx = HtmlIndex()
    idx.feed(path.read_text(encoding="utf-8"))
    for attr, value in idx.links:
        if SCHEME.match(value):
            stats["external"] += 1
            continue
        file_part, _, anchor = value.partition("#")
        target = (path.parent / file_part).resolve() if file_part else path
        if file_part:
            stats["local"] += 1
            if not target.is_file():
                errors.append(f"{rel}: broken {attr} '{value}' -> {target}")
                continue
        if anchor:
            stats["anchors"] += 1
            if target.suffix.lower() in (".html", ".htm"):
                target_idx = HtmlIndex()
                target_idx.feed(target.read_text(encoding="utf-8"))
                ids = target_idx.ids
            else:
                ids = {slug(h) for h in markdown_headings(target.read_text(encoding="utf-8"))}
            if anchor not in ids:
                errors.append(f"{rel}: missing anchor in {attr} '{value}'")


def check_skill(root: Path, rel: str, errors: list[str]) -> dict:
    path = root / rel
    info: dict = {"path": rel, "ok": False}
    if not path.is_file():
        errors.append(f"{rel}: skill file is missing")
        return info
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        errors.append(f"{rel}: frontmatter does not start with '---'")
        return info
    try:
        end = next(i for i, line in enumerate(lines[1:], 1) if line.strip() == "---")
    except StopIteration:
        errors.append(f"{rel}: frontmatter is not closed with '---'")
        return info
    fields: dict[str, str] = {}
    for line in lines[1:end]:
        if ":" in line and not line.startswith((" ", "\t", "-")):
            key, _, value = line.partition(":")
            fields[key.strip()] = value.strip().strip("\"'")
    name = fields.get("name", "")
    desc = fields.get("description", "")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", name):
        errors.append(f"{rel}: frontmatter name '{name}' is not a lowercase hyphenated slug")
    if not desc:
        errors.append(f"{rel}: frontmatter description is missing")
    elif len(desc) > 60:
        errors.append(f"{rel}: frontmatter description is {len(desc)} chars (max 60)")
    info.update({"name": name, "description_chars": len(desc),
                 "ok": not any(e.startswith(rel + ":") for e in errors)})
    return info


def main(argv: list[str]) -> int:
    as_json = "--json" in argv
    args = [a for a in argv if a != "--json"]
    root = Path(args[0]).resolve() if args else Path(__file__).resolve().parent.parent
    errors: list[str] = []
    stats = {"local": 0, "anchors": 0, "external": 0}
    skills = []
    for rel in MD_FILES:
        check_markdown(root, rel, errors, stats)
    for rel in HTML_FILES:
        check_html(root, rel, errors, stats)
    for rel in SKILL_FILES:
        skills.append(check_skill(root, rel, errors))
        if (root / rel).is_file():
            before = stats["local"]
            check_markdown(root, rel, errors, stats)
            skills[-1]["local_targets_checked"] = stats["local"] - before
    result = {
        "root": str(root),
        "markdown_files": len(MD_FILES),
        "html_files": len(HTML_FILES),
        "skill_files": len(SKILL_FILES),
        "local_targets_checked": stats["local"],
        "anchors_checked": stats["anchors"],
        "external_urls_not_fetched": stats["external"],
        "skills": skills,
        "errors": errors,
        "ok": not errors,
    }
    if as_json:
        print(json.dumps(result, indent=2))
    else:
        print(f"root: {root}")
        for s in skills:
            state = "ok" if s.get("ok") else "FAILED"
            print(f"skill: {s['path']} name={s.get('name', '')!r} "
                  f"description_chars={s.get('description_chars', 0)} {state}")
        print(f"local targets: {stats['local']}  anchors: {stats['anchors']}  "
              f"external (not fetched): {stats['external']}")
        for e in errors:
            print(f"ERROR: {e}")
        print("docs ok" if not errors else f"{len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
