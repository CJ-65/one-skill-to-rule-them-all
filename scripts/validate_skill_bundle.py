#!/usr/bin/env python3
"""
Validate the task-observer skill bundle's structural integrity.

This repo ships a single Claude Agent Skill: SKILL.md plus reference files
that are loaded on demand from references/. Nothing currently checks, on a
pull request, that the two stay in sync — a renamed or deleted reference
file would only surface at runtime, when the skill tries to load it. This
script catches that class of mistake before merge. It has no third-party
dependencies so it can run in CI (or locally) with a bare python3.

Checks:
  1. SKILL.md exists and has YAML frontmatter with `name:` and `description:`.
  2. Every references/*.md file mentioned in SKILL.md's body actually exists.
  3. Every file that actually exists in references/ is mentioned somewhere
     in SKILL.md (an unreferenced file is dead weight nobody will load).
  4. Every relative (non-URL) markdown link in SKILL.md, README.md,
     USER-GUIDE.md, and references/*.md resolves to a real file.

Usage:
    python3 scripts/validate_skill_bundle.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_FILE = REPO_ROOT / "SKILL.md"
REFERENCES_DIR = REPO_ROOT / "references"

REFERENCE_MENTION_RE = re.compile(r"references/[A-Za-z0-9_-]+\.md")
MARKDOWN_LINK_RE = re.compile(r"\]\(([^)]+)\)")


def check_frontmatter(skill_text: str, errors: list[str]) -> None:
    """SKILL.md must open with a YAML frontmatter block naming and describing the skill."""
    match = re.match(r"^---\n(.*?)\n---\n", skill_text, re.DOTALL)
    if not match:
        errors.append("SKILL.md must start with a '---' delimited YAML frontmatter block.")
        return

    frontmatter = match.group(1)
    for required_key in ("name", "description"):
        if not re.search(rf"^{required_key}:", frontmatter, re.MULTILINE):
            errors.append(f"SKILL.md frontmatter is missing a top-level '{required_key}:' key.")


def check_reference_files_exist(skill_text: str, errors: list[str]) -> None:
    """Every references/*.md path SKILL.md mentions must exist on disk."""
    mentioned = {Path(m) for m in REFERENCE_MENTION_RE.findall(skill_text)}
    for rel_path in sorted(mentioned):
        full_path = REPO_ROOT / rel_path
        if not full_path.is_file():
            errors.append(f"SKILL.md mentions '{rel_path}' but that file does not exist.")


def check_no_orphaned_references(skill_text: str, errors: list[str]) -> None:
    """Every file in references/ must be mentioned in SKILL.md, or it will never load."""
    if not REFERENCES_DIR.is_dir():
        errors.append(f"Expected a references/ directory at {REFERENCES_DIR}, but it's missing.")
        return

    mentioned_names = {Path(m).name for m in REFERENCE_MENTION_RE.findall(skill_text)}
    for ref_file in sorted(REFERENCES_DIR.glob("*.md")):
        if ref_file.name not in mentioned_names:
            errors.append(
                f"references/{ref_file.name} exists but is never mentioned in SKILL.md "
                "(it will never be loaded)."
            )


def check_relative_links_resolve(errors: list[str]) -> None:
    """Any relative (non-URL) markdown link in the doc set must point at a real file."""
    doc_files = [SKILL_FILE, REPO_ROOT / "README.md", REPO_ROOT / "USER-GUIDE.md"]
    if REFERENCES_DIR.is_dir():
        doc_files.extend(sorted(REFERENCES_DIR.glob("*.md")))

    for doc_file in doc_files:
        if not doc_file.is_file():
            continue
        text = doc_file.read_text(encoding="utf-8")
        for target in MARKDOWN_LINK_RE.findall(text):
            target = target.split(" ", 1)[0].strip()  # strip optional "title" suffix
            if not target or target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            resolved = (doc_file.parent / target).resolve()
            if not resolved.is_file():
                rel_doc = doc_file.relative_to(REPO_ROOT)
                errors.append(f"{rel_doc} links to '{target}', which does not exist.")


def main() -> int:
    errors: list[str] = []

    if not SKILL_FILE.is_file():
        print(f"ERROR: {SKILL_FILE} does not exist.")
        return 1

    skill_text = SKILL_FILE.read_text(encoding="utf-8")

    check_frontmatter(skill_text, errors)
    check_reference_files_exist(skill_text, errors)
    check_no_orphaned_references(skill_text, errors)
    check_relative_links_resolve(errors)

    if errors:
        print(f"Skill bundle validation FAILED ({len(errors)} issue(s)):\n")
        for error in errors:
            print(f"  - {error}")
        return 1

    print("Skill bundle validation passed: frontmatter, references, and links are all consistent.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
