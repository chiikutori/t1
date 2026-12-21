#!/usr/bin/env python3
"""Dependency-free structural checks for the xiaoshuo1 novel repository."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANONICAL_DIRS = {
    "story/characters": "CHAR",
    "story/locations": "LOC",
    "story/events": "EVT",
    "story/organizations": "ORG",
    "story/relationships": "REL",
    "story/arcs": "ARC",
    "story/threads": "THR",
    "story/chapters": "CH",
    "research/sources": "SRC",
}
ID_RE = re.compile(r"^id:\s*([A-Z]{2,6}-\d{3,})\s*$", re.MULTILINE)
STATUS_RE = re.compile(r"^status:\s*([A-Z][A-Z0-9_]*)\s*$", re.MULTILINE)
REF_RE = re.compile(
    r"\b(?:CHAR|LOC|EVT|ORG|REL|ARC|THR|CH|SRC)-\d{3,}\b"
)
VALID_STATUSES = {
    "PROPOSED", "CONFIRMED", "DRAFT", "OPEN", "SUPERSEDED", "REJECTED",
    "NOT_STARTED", "DISCUSSION", "PLANNED", "IN_PROGRESS",
    "AWAITING_REVIEW", "CHANGES_REQUESTED", "MERGED", "COMPLETE",
    "ON_HOLD", "REVIEW",
}
REFERENCE_ROOTS = ("story", "research", "planning")


def front_matter(text: str) -> str | None:
    match = re.match(r"\A---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|$)", text, re.DOTALL)
    return match.group(1) if match else None


def validate(root: Path = ROOT) -> int:
    errors: list[str] = []
    registry: dict[str, Path] = {}
    file_contents: dict[Path, str] = {}

    required_files = [
        "README.md", "START_HERE.md", "AGENTS.md",
        "ops/PROJECT_STATUS.md", "ops/ACTIVE_WORK.md", "ops/SESSION_LOG.md", "ops/NOVEL_PROFILE.md",
        "story/README.md", "planning/CHAPTER_TRACKER.md",
        "research/sources/README.md", ".github/workflows/validate-novel.yml",
        "scripts/generate_readme.py", "docs/workflows/creative-development-guide.md",
        "docs/workflows/multi-novel-usage.md",
    ]
    for name in required_files:
        if not (root / name).is_file():
            errors.append(f"Missing required file: {name}")

    # Check references in canonical records AND planning/timeline/bible documents.
    # Examples in docs/templates are intentionally excluded from reference validation.
    for relative_root in REFERENCE_ROOTS:
        directory = root / relative_root
        if not directory.is_dir():
            errors.append(f"Missing reference directory: {relative_root}")
            continue
        for path in sorted(directory.rglob("*.md")):
            try:
                file_contents[path] = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                errors.append(f"Not valid UTF-8: {path.relative_to(root)}")

    for relative_dir, prefix in CANONICAL_DIRS.items():
        directory = root / relative_dir
        if not directory.is_dir():
            errors.append(f"Missing directory: {relative_dir}")
            continue

        for path in sorted(directory.rglob("*.md")):
            if path.name == "README.md":
                continue
            content = file_contents.get(path)
            if content is None:
                # A read/encoding failure has already been reported above.
                continue

            metadata = front_matter(content)
            if metadata is None:
                errors.append(f"Missing or malformed YAML front matter: {path.relative_to(root)}")
                continue

            id_match = ID_RE.search(metadata)
            if not id_match:
                errors.append(f"Missing stable ID: {path.relative_to(root)}")
                continue

            entity_id = id_match.group(1)
            if not entity_id.startswith(prefix + "-"):
                errors.append(
                    f"Expected {prefix}- ID in {path.relative_to(root)}, got {entity_id}"
                )

            status_match = STATUS_RE.search(metadata)
            if not status_match:
                errors.append(f"Missing or invalid status: {path.relative_to(root)}")
            elif status_match.group(1) not in VALID_STATUSES:
                errors.append(
                    f"Unknown status {status_match.group(1)} in {path.relative_to(root)}"
                )

            if entity_id in registry:
                errors.append(
                    f"Duplicate ID {entity_id}: {registry[entity_id]} and {path.relative_to(root)}"
                )
            else:
                registry[entity_id] = path

            if prefix == "CH":
                for heading in ("章節簡介", "正文"):
                    count = len(re.findall(
                        rf"^##[ \t]+{re.escape(heading)}[ \t]*$",
                        content,
                        re.MULTILINE,
                    ))
                    if count != 1:
                        errors.append(
                            f"Chapter {entity_id} must contain exactly one '## {heading}' section "
                            f"(found {count}): {path.relative_to(root)}"
                        )

    # Validate all story/research ID references in story/, research/, and planning/.
    for path, content in sorted(file_contents.items(), key=lambda item: str(item[0])):
        for entity_id in sorted(set(REF_RE.findall(content))):
            if entity_id not in registry:
                errors.append(
                    f"Unresolved story/research ID {entity_id} in {path.relative_to(root)}"
                )

    if errors:
        print("Novel workspace validation failed:")
        for error in errors:
            print(f" - {error}")
        return 1

    print(
        "Novel workspace validation passed: required files exist, "
        f"{len(registry)} canonical story/research IDs registered, "
        "chapter sections are valid, and all references in story/research/planning resolve."
    )
    return 0


if __name__ == "__main__":
    sys.exit(validate())
