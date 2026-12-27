#!/usr/bin/env python3
"""Validate bloodbot bundled skills under skills/ (stdlib Python only).

Checks:
1. Every skills/<name>/SKILL.md has valid YAML frontmatter with name == <name>
   and a non-empty description.
2. skills/manifest.json entries exist on disk and all core: true entries are valid.
3. Any file under skills/*/scripts/ starting with a #! shebang has executable
   bits (0755) set.
4. Relative markdown links do not escape their skill directory ('..') or point
   to missing files.
5. No unadapted Hermes strings ('~/.hermes', 'execute_code') appear in skill files.
"""

from __future__ import annotations

import json
import os
import re
import stat
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

FORBIDDEN_STRINGS = ("~/.hermes", "execute_code")
SCHEME_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")


def unquote_yaml_scalar(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == '"' and value[-1] == '"':
        try:
            decoded = json.loads(value)
            if isinstance(decoded, str):
                return decoded
        except json.JSONDecodeError:
            return value[1:-1]
    if len(value) >= 2 and value[0] == "'" and value[-1] == "'":
        return value[1:-1].replace("''", "'")
    return value


def parse_frontmatter(text: str) -> Tuple[Optional[Dict[str, str]], Optional[str]]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, "missing opening '---' YAML frontmatter delimiter on line 1"

    end_idx: Optional[int] = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break

    if end_idx is None:
        return None, "missing closing '---' YAML frontmatter delimiter"

    fields: Dict[str, str] = {}
    for line_no, raw in enumerate(lines[1:end_idx], start=2):
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if ":" not in raw:
            return None, f"invalid YAML frontmatter line {line_no}: {raw!r}"
        key, val = raw.split(":", 1)
        key = key.strip()
        if not key:
            return None, f"empty YAML frontmatter key on line {line_no}"
        fields[key] = unquote_yaml_scalar(val)

    return fields, None


def check_frontmatter(skill_dir: Path, errors: List[str]) -> bool:
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        errors.append(f"{skill_dir}: missing SKILL.md")
        return False

    try:
        content = skill_md.read_text(encoding="utf-8")
    except OSError as exc:
        errors.append(f"{skill_md}: failed to read: {exc}")
        return False

    fields, err = parse_frontmatter(content)
    if err is not None or fields is None:
        errors.append(f"{skill_md}: {err}")
        return False

    name = fields.get("name", "")
    description = fields.get("description", "")
    ok = True

    if name != skill_dir.name:
        errors.append(
            f"{skill_md}: frontmatter name {name!r} does not match directory name {skill_dir.name!r}"
        )
        ok = False

    if not description.strip():
        errors.append(f"{skill_md}: frontmatter description is missing or empty")
        ok = False

    return ok


def check_scripts(skill_dir: Path, errors: List[str]) -> int:
    scripts_dir = skill_dir / "scripts"
    if not scripts_dir.is_dir():
        return 0

    checked = 0
    for path in sorted(scripts_dir.rglob("*")):
        if not path.is_file():
            continue
        try:
            with path.open("rb") as fh:
                head = fh.read(2)
        except OSError as exc:
            errors.append(f"{path}: failed to read script header: {exc}")
            continue

        if head == b"#!":
            checked += 1
            mode = stat.S_IMODE(path.stat().st_mode)
            if (mode & 0o111) != 0o111:
                errors.append(
                    f"{path}: script with shebang is not executable (mode {oct(mode)}, expected 0o755)"
                )
    return checked


def strip_link_target(raw_target: str) -> str:
    target = raw_target.strip()
    if target.startswith("<") and target.endswith(">"):
        target = target[1:-1].strip()
    else:
        # Remove optional markdown link title (e.g. path/to/file.md "Title")
        target = re.split(r"\s+", target, maxsplit=1)[0]
    # Remove fragment and query string
    target = target.split("#", 1)[0].split("?", 1)[0]
    return target


def check_markdown_links(skill_dir: Path, errors: List[str]) -> None:
    resolved_root = skill_dir.resolve()

    for md_path in sorted(skill_dir.rglob("*.md")):
        if not md_path.is_file():
            continue
        try:
            lines = md_path.read_text(encoding="utf-8").splitlines()
        except OSError as exc:
            errors.append(f"{md_path}: failed to read: {exc}")
            continue

        in_fence = False
        for line_no, line in enumerate(lines, start=1):
            stripped = line.lstrip()
            if stripped.startswith("```") or stripped.startswith("~~~"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue

            for match in MD_LINK_RE.finditer(line):
                target = strip_link_target(match.group(1))
                if not target or target.startswith("#"):
                    continue
                if SCHEME_RE.match(target):
                    continue
                if target.startswith("/"):
                    continue

                resolved_target = (md_path.parent / target).resolve()
                try:
                    resolved_target.relative_to(resolved_root)
                except ValueError:
                    errors.append(
                        f"{md_path}:{line_no}: relative markdown link escapes skill directory: {target!r}"
                    )
                    continue

                if not resolved_target.exists():
                    errors.append(
                        f"{md_path}:{line_no}: broken relative markdown link: {target!r}"
                    )


def check_forbidden_strings(skill_dir: Path, errors: List[str]) -> None:
    for path in sorted(skill_dir.rglob("*")):
        if not path.is_file():
            continue
        try:
            raw = path.read_bytes()
        except OSError as exc:
            errors.append(f"{path}: failed to read: {exc}")
            continue

        if b"\x00" in raw:
            continue

        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            continue

        for line_no, line in enumerate(text.splitlines(), start=1):
            for needle in FORBIDDEN_STRINGS:
                if needle in line:
                    errors.append(
                        f"{path}:{line_no}: unadapted Hermes string {needle!r} found"
                    )


def check_manifest(
    skills_root: Path,
    valid_skills: Dict[str, bool],
    errors: List[str],
) -> Tuple[int, int]:
    manifest_path = skills_root / "manifest.json"
    if not manifest_path.is_file():
        errors.append(f"{manifest_path}: missing manifest.json")
        return 0, 0

    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"{manifest_path}: invalid JSON: {exc}")
        return 0, 0

    if not isinstance(data, dict):
        errors.append(f"{manifest_path}: top-level value must be a JSON object")
        return 0, 0

    entries = data.get("skills")
    if not isinstance(entries, list):
        errors.append(f"{manifest_path}: 'skills' must be a list")
        return 0, 0

    seen = set()
    manifest_count = 0
    core_count = 0

    for idx, entry in enumerate(entries):
        if not isinstance(entry, dict):
            errors.append(f"{manifest_path}: skills[{idx}] must be an object")
            continue

        name = entry.get("name")
        if not isinstance(name, str) or not name.strip():
            errors.append(f"{manifest_path}: skills[{idx}].name must be a non-empty string")
            continue

        if name in seen:
            errors.append(f"{manifest_path}: duplicate skill entry {name!r}")
            continue
        seen.add(name)
        manifest_count += 1

        is_core = entry.get("core", False)
        if not isinstance(is_core, bool):
            errors.append(f"{manifest_path}: skills[{idx}].core must be a boolean")
            is_core = False

        skill_dir = skills_root / name
        if not skill_dir.is_dir():
            errors.append(f"{manifest_path}: entry {name!r} directory not found at {skill_dir}")
            continue

        if is_core:
            core_count += 1
            if not valid_skills.get(name, False):
                errors.append(f"{manifest_path}: core skill {name!r} failed SKILL.md validation")

    return manifest_count, core_count


def main(argv: List[str]) -> int:
    repo_root = Path(__file__).resolve().parent.parent
    skills_root = Path(argv[1]).resolve() if len(argv) > 1 else repo_root / "skills"

    if not skills_root.is_dir():
        print(f"error: skills directory not found: {skills_root}", file=sys.stderr)
        return 1

    errors: List[str] = []
    valid_skills: Dict[str, bool] = {}
    scripts_checked = 0

    skill_dirs = sorted(
        p for p in skills_root.iterdir() if p.is_dir() and not p.name.startswith(".")
    )

    for skill_dir in skill_dirs:
        ok = check_frontmatter(skill_dir, errors)
        valid_skills[skill_dir.name] = ok
        scripts_checked += check_scripts(skill_dir, errors)
        check_markdown_links(skill_dir, errors)
        check_forbidden_strings(skill_dir, errors)

    manifest_count, core_count = check_manifest(skills_root, valid_skills, errors)

    if errors:
        print(f"check_skills: {len(errors)} error(s) found:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(
        f"check_skills: OK ({len(skill_dirs)} skills, {manifest_count} manifest entries, "
        f"{core_count} core, {scripts_checked} scripts checked)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
