#!/usr/bin/env python3
"""Validate Bloodbot's prebuilt plugins/ catalog and manifests."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGINS_DIR = ROOT / "plugins"
MANIFEST_PATH = PLUGINS_DIR / "manifest.json"

NAME_RE = re.compile(r"^[A-Za-z0-9_-]+$")
VALID_TRANSPORTS = {"stdio", "http", "sse"}
REQUIRED_MCP_FIELDS = {"name", "transport", "url", "command", "headers", "disabled"}
ALLOWED_PLUGIN_FIELDS = {
    "name",
    "version",
    "description",
    "skills",
    "commands",
    "instructions",
    "mcp",
}


def is_valid_name(value: str) -> bool:
    return bool(NAME_RE.match(value)) and "__" not in value


def is_safe_rel_path(rel: str) -> bool:
    if not rel or rel.startswith("/") or "\\" in rel or "\x00" in rel:
        return False
    return all(seg != ".." for seg in rel.split("/"))


def parse_frontmatter(text: str) -> dict[str, str] | None:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return None
    data: dict[str, str] = {}
    for line in lines[1:end_idx]:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if ":" not in stripped:
            continue
        key, raw_val = stripped.split(":", 1)
        val = raw_val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in {'"', "'"}:
            val = val[1:-1]
        data[key.strip()] = val
    return data


def validate_mcp_file(path: Path, plugin_name: str, errors: list[str]) -> bool:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"{path}: invalid JSON: {exc}")
        return False

    if not isinstance(data, list):
        errors.append(f"{path}: expected JSON array of McpServer objects")
        return False

    for idx, entry in enumerate(data):
        ctx = f"{path}[{idx}]"
        if not isinstance(entry, dict):
            errors.append(f"{ctx}: expected object")
            continue
        missing = REQUIRED_MCP_FIELDS - entry.keys()
        extra = entry.keys() - REQUIRED_MCP_FIELDS
        if missing:
            errors.append(f"{ctx}: missing required McpServer fields: {sorted(missing)}")
        if extra:
            errors.append(f"{ctx}: unexpected McpServer fields: {sorted(extra)}")

        srv_name = entry.get("name")
        if not isinstance(srv_name, str) or not is_valid_name(srv_name):
            errors.append(f"{ctx}: invalid server name {srv_name!r} (must match [A-Za-z0-9_-] without '__')")

        transport = entry.get("transport")
        if not isinstance(transport, str) or transport not in VALID_TRANSPORTS:
            errors.append(f"{ctx}: invalid transport {transport!r} (expected one of {sorted(VALID_TRANSPORTS)})")

        url = entry.get("url")
        command = entry.get("command")
        headers = entry.get("headers")
        disabled = entry.get("disabled")

        if not isinstance(url, str):
            errors.append(f"{ctx}: url must be a string")
        if not isinstance(command, list) or not all(isinstance(arg, str) for arg in command):
            errors.append(f"{ctx}: command must be an array of strings")
        if not isinstance(headers, list) or not all(isinstance(h, str) for h in headers):
            errors.append(f"{ctx}: headers must be an array of strings")
        if not isinstance(disabled, bool):
            errors.append(f"{ctx}: disabled must be a boolean")

        if transport == "stdio":
            if not isinstance(command, list) or len(command) == 0 or not command[0]:
                errors.append(f"{ctx}: stdio server for '{plugin_name}' must specify a non-empty command")
        elif transport in {"http", "sse"}:
            if not isinstance(url, str) or not (url.startswith("http://") or url.startswith("https://")):
                errors.append(f"{ctx}: {transport} server for '{plugin_name}' must specify an http(s) url")

    return True


def main() -> int:
    errors: list[str] = []

    if not MANIFEST_PATH.is_file():
        print(f"check_plugins: FAIL: missing {MANIFEST_PATH}", file=sys.stderr)
        return 1

    try:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"check_plugins: FAIL: invalid JSON in {MANIFEST_PATH}: {exc}", file=sys.stderr)
        return 1

    if not isinstance(manifest, dict):
        print(f"check_plugins: FAIL: {MANIFEST_PATH} must be a JSON object", file=sys.stderr)
        return 1

    entries = manifest.get("plugins")
    if not isinstance(entries, list) or not entries:
        print(f"check_plugins: FAIL: {MANIFEST_PATH} must contain a non-empty 'plugins' array", file=sys.stderr)
        return 1

    seen_names: set[str] = set()
    plugin_count = 0
    mcp_count = 0

    for idx, entry in enumerate(entries):
        ctx = f"{MANIFEST_PATH}:plugins[{idx}]"
        if not isinstance(entry, dict):
            errors.append(f"{ctx}: entry must be an object")
            continue

        name = entry.get("name")
        if not isinstance(name, str) or not is_valid_name(name):
            errors.append(f"{ctx}: invalid plugin name {name!r}")
            continue
        if name in seen_names:
            errors.append(f"{ctx}: duplicate plugin name {name!r}")
            continue
        seen_names.add(name)

        pdir = PLUGINS_DIR / name
        plugin_json = pdir / "plugin.json"
        if not plugin_json.is_file():
            errors.append(f"{ctx}: missing {plugin_json}")
            continue

        try:
            pdata = json.loads(plugin_json.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"{plugin_json}: invalid JSON: {exc}")
            continue

        if not isinstance(pdata, dict):
            errors.append(f"{plugin_json}: expected JSON object")
            continue

        unknown_fields = set(pdata.keys()) - ALLOWED_PLUGIN_FIELDS
        if unknown_fields:
            errors.append(f"{plugin_json}: unknown PluginManifest fields: {sorted(unknown_fields)}")

        pname = pdata.get("name", name)
        if not isinstance(pname, str) or pname != name or not is_valid_name(pname):
            errors.append(f"{plugin_json}: name {pname!r} does not match catalog entry {name!r}")

        for rel_field in ("skills", "commands", "instructions", "mcp"):
            val = pdata.get(rel_field, "")
            if val != "":
                if not isinstance(val, str) or not is_safe_rel_path(val):
                    errors.append(f"{plugin_json}: unsafe or invalid path for '{rel_field}': {val!r}")

        plugin_count += 1

        # Validate declared mcp.json (if present)
        mcp_rel = pdata.get("mcp", "")
        if isinstance(mcp_rel, str) and mcp_rel and is_safe_rel_path(mcp_rel):
            mcp_path = pdir / mcp_rel
            if not mcp_path.is_file():
                errors.append(f"{plugin_json}: declared mcp file missing: {mcp_path}")
            else:
                if validate_mcp_file(mcp_path, name, errors):
                    mcp_count += 1

        # Validate skills/*/SKILL.md frontmatter
        skills_rel = pdata.get("skills", "")
        if isinstance(skills_rel, str) and skills_rel and is_safe_rel_path(skills_rel):
            skills_dir = pdir / skills_rel
            if not skills_dir.is_dir():
                errors.append(f"{plugin_json}: declared skills directory missing: {skills_dir}")
            else:
                skill_mds = sorted(skills_dir.glob("*/SKILL.md"))
                if not skill_mds:
                    errors.append(f"{skills_dir}: no skills/*/SKILL.md files found")
                for skill_md in skill_mds:
                    try:
                        fm = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
                    except OSError as exc:
                        errors.append(f"{skill_md}: cannot read file: {exc}")
                        continue
                    if fm is None:
                        errors.append(f"{skill_md}: missing or malformed YAML frontmatter")
                        continue
                    if not fm.get("name"):
                        errors.append(f"{skill_md}: frontmatter missing non-empty 'name:'")
                    if not fm.get("description"):
                        errors.append(f"{skill_md}: frontmatter missing non-empty 'description:'")

    if errors:
        for err in errors:
            print(f"check_plugins: ERROR: {err}", file=sys.stderr)
        return 1

    print(
        f"check_plugins: OK ({plugin_count} plugins, {len(entries)} manifest entries, {mcp_count} mcp.json validated)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
