#!/usr/bin/env python3
"""Minimal deterministic checks for ai-development-playbook routing."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import date
import json
from pathlib import Path
import re
import sys
from typing import Any
from urllib.parse import unquote

MIN_PYTHON = (3, 11)
IGNORED_DIRS = {".git", ".venv", "venv", "__pycache__"}
MARKDOWN_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
CODE_SPAN_RE = re.compile(r"`([^`\n]+)`")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})(.*)$")
WINDOWS_DRIVE_RE = re.compile(r"^[A-Za-z]:[\\/]")
URL_SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
HTML_ANCHOR_RE = re.compile(r"<(?:a|[^>]+)\b(?:id|name)=[\"']([^\"']+)[\"']", re.IGNORECASE)
HTML_HREF_RE = re.compile(r"\bhref=[\"']([^\"']+)[\"']", re.IGNORECASE)
SAME_REPOSITORY_GITHUB_ROOT = "https://github.com/masini1491/ai-development-playbook"
CHAT_INIT_ROUTER_HEADING = "最低必要路由"
MACHINE_INDEX_NAME = "PLAYBOOK_INDEX.json"
MACHINE_INDEX_SCHEMA_VERSION = 1
MACHINE_INDEX_AUTHORITY = "routing-only"
CHATGPT_CUSTOM_INSTRUCTIONS_NAME = "CHATGPT_CUSTOM_INSTRUCTIONS.txt"
CHATGPT_CUSTOM_INSTRUCTIONS_MAX_CHARS = 1500
CROSS_AGENT_ADAPTERS = {
    "CLAUDE.md": "Claude Code",
    "GEMINI.md": "Gemini CLI",
    "ANTIGRAVITY.md": "Antigravity",
    ".github/copilot-instructions.md": "GitHub Copilot",
}
CROSS_AGENT_REQUIRED_POINTERS = ("`CHAT_INIT.md`", "`AGENTS.md`", "`PLAYBOOK_INDEX.json`")
CROSS_AGENT_REQUIRED_PHRASES = (
    "not a Playbook authority",
    "does not create a second current-state policy source",
    "compatibility handoff only, never as parallel authority",
    "does not grant repository write, runtime execution, credential, deployment, external-service, or completion authority",
    "current canonical governance wins",
)
CROSS_AGENT_MAX_LINES = 32
CROSS_AGENT_MACHINE_INDEX_POINTERS = {
    "claude_code_bootstrap": "CLAUDE.md",
    "gemini_cli_bootstrap": "GEMINI.md",
    "antigravity_bootstrap": "ANTIGRAVITY.md",
    "github_copilot_bootstrap": ".github/copilot-instructions.md",
}


@dataclass(frozen=True, order=True)
class Diagnostic:
    path: str
    line: int
    code: str
    message: str


def _relative_display(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def _markdown_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for path in root.rglob("*.md"):
        if any(part in IGNORED_DIRS for part in path.relative_to(root).parts):
            continue
        if path.is_file():
            files.append(path)
    return sorted(files, key=lambda p: p.relative_to(root).as_posix())


def _strip_link_destination(raw: str) -> str:
    target = raw.strip()
    if target.startswith("<") and target.endswith(">"):
        target = target[1:-1].strip()
    elif " " in target:
        target = target.split(None, 1)[0]
    return unquote(target)


def _is_external_or_nonfile(target: str) -> bool:
    if not target:
        return True
    if WINDOWS_DRIVE_RE.match(target):
        return False
    if target.startswith("//"):
        return True
    return bool(URL_SCHEME_RE.match(target))


def _resolve_target(source: Path, root: Path, target: str) -> tuple[Path, str | None]:
    path_part, sep, fragment = target.partition("#")
    if not path_part:
        return source, fragment if sep else None
    if path_part.startswith("/"):
        resolved = root / path_part.lstrip("/")
    else:
        resolved = source.parent / path_part
    return resolved.resolve(), fragment if sep else None


def _outside_fence_lines(text: str):
    open_fence: tuple[str, int] | None = None
    for line_no, line in enumerate(text.splitlines(), start=1):
        fence_match = FENCE_RE.match(line)
        if fence_match:
            marker = fence_match.group(1)
            char = marker[0]
            if open_fence is None:
                open_fence = (char, len(marker))
            elif char == open_fence[0] and len(marker) >= open_fence[1]:
                open_fence = None
            continue
        if open_fence is None:
            yield line_no, line


def _github_slug_base(heading: str) -> str:
    heading = re.sub(r"!?\[([^\]]+)\]\([^)]+\)", r"\1", heading)
    heading = re.sub(r"<[^>]+>", "", heading)
    heading = heading.replace("`", "").lower().strip()
    slug_chars: list[str] = []
    for char in heading:
        if char.isspace():
            slug_chars.append("-")
        elif char.isalnum() or char in {"-", "_"}:
            slug_chars.append(char)
    return "".join(slug_chars)


def _markdown_anchor_ids(text: str) -> set[str]:
    anchors = {match.group(1) for match in HTML_ANCHOR_RE.finditer(text)}
    counts: dict[str, int] = {}
    for _line_no, line in _outside_fence_lines(text):
        heading_match = HEADING_RE.match(line)
        if not heading_match:
            continue
        base = _github_slug_base(heading_match.group(2).strip())
        if not base:
            continue
        count = counts.get(base, 0)
        slug = base if count == 0 else f"{base}-{count}"
        counts[base] = count + 1
        anchors.add(slug)
    return anchors


def _check_local_links(path: Path, root: Path, text: str) -> list[Diagnostic]:
    diagnostics: list[Diagnostic] = []
    anchor_cache: dict[Path, set[str]] = {}
    for line_no, line in _outside_fence_lines(text):
        for match in MARKDOWN_LINK_RE.finditer(line):
            target = _strip_link_destination(match.group(1))
            if _is_external_or_nonfile(target):
                continue
            resolved, fragment = _resolve_target(path, root, target)
            try:
                resolved.relative_to(root.resolve())
            except ValueError:
                diagnostics.append(Diagnostic(_relative_display(path, root), line_no, "LOCAL_TARGET", f"Local target escapes repository root: {target}"))
                continue
            if not resolved.exists():
                diagnostics.append(Diagnostic(_relative_display(path, root), line_no, "LOCAL_TARGET", f"Missing local target: {target}"))
                continue
            if fragment and resolved.is_file() and resolved.suffix.lower() == ".md":
                anchors = anchor_cache.get(resolved)
                if anchors is None:
                    anchors = _markdown_anchor_ids(resolved.read_text(encoding="utf-8"))
                    anchor_cache[resolved] = anchors
                if fragment not in anchors:
                    diagnostics.append(Diagnostic(_relative_display(path, root), line_no, "LOCAL_ANCHOR", f"Missing Markdown heading anchor: {target}"))
    return diagnostics


def _same_repository_root_fragment(target: str) -> str | None:
    decoded = unquote(target.strip())
    for prefix in (SAME_REPOSITORY_GITHUB_ROOT, SAME_REPOSITORY_GITHUB_ROOT + "/"):
        marker = prefix + "#"
        if decoded.startswith(marker):
            fragment = decoded[len(marker):]
            return fragment or None
    return None


def _check_same_repository_absolute_anchors(root: Path) -> list[Diagnostic]:
    readme = root / "README.md"
    if not readme.is_file():
        return []
    anchors = _markdown_anchor_ids(readme.read_text(encoding="utf-8"))
    diagnostics: list[Diagnostic] = []
    candidates = [*_markdown_files(root)]
    candidates.extend(sorted(root.rglob("*.html"), key=lambda p: p.relative_to(root).as_posix()))
    for path in candidates:
        text = path.read_text(encoding="utf-8")
        for line_no, line in _outside_fence_lines(text):
            raw_targets = [match.group(1) for match in MARKDOWN_LINK_RE.finditer(line)]
            raw_targets.extend(match.group(1) for match in HTML_HREF_RE.finditer(line))
            for raw_target in raw_targets:
                target = _strip_link_destination(raw_target)
                fragment = _same_repository_root_fragment(target)
                if fragment and fragment != "readme" and fragment not in anchors:
                    diagnostics.append(Diagnostic(_relative_display(path, root), line_no, "SAME_REPO_ANCHOR", f"Missing README heading anchor in same-repository GitHub URL: {target}"))
    return diagnostics


def _heading_aliases(heading: str) -> set[str]:
    aliases = {heading}
    for separator in ("（", " (", "／"):
        if separator in heading:
            aliases.add(heading.split(separator, 1)[0].rstrip())
    return aliases


def _heading_map(lines: list[str]) -> dict[str, list[int]]:
    headings: dict[str, list[int]] = {}
    in_fence: tuple[str, int] | None = None
    for line_no, line in enumerate(lines, start=1):
        fence_match = FENCE_RE.match(line)
        if fence_match:
            marker = fence_match.group(1)
            char = marker[0]
            if in_fence is None:
                in_fence = (char, len(marker))
            elif char == in_fence[0] and len(marker) >= in_fence[1]:
                in_fence = None
            continue
        if in_fence is not None:
            continue
        heading_match = HEADING_RE.match(line)
        if heading_match:
            heading = heading_match.group(2).strip()
            for alias in _heading_aliases(heading):
                headings.setdefault(alias, []).append(line_no)
    return headings


def _section_ranges(lines: list[str], heading_name: str) -> list[tuple[int, int]]:
    ranges: list[tuple[int, int]] = []
    for index, line in enumerate(lines):
        match = HEADING_RE.match(line)
        if not match or match.group(2).strip() != heading_name:
            continue
        level = len(match.group(1))
        end = len(lines)
        for next_index in range(index + 1, len(lines)):
            next_match = HEADING_RE.match(lines[next_index])
            if next_match and len(next_match.group(1)) <= level:
                end = next_index
                break
        ranges.append((index + 1, end))
    return ranges


def _check_section_router(path: Path, root: Path, text: str) -> list[Diagnostic]:
    lines = text.splitlines()
    local_headings = _heading_map(lines)
    owner_heading_cache: dict[Path, dict[str, list[int]]] = {}
    diagnostics: list[Diagnostic] = []
    for start, end in _section_ranges(lines, "Section Router"):
        for index in range(start, end):
            line = lines[index]
            if "→" not in line:
                continue
            for clause in re.split(r"[；;]", line):
                active_headings = local_headings
                for target in CODE_SPAN_RE.findall(clause):
                    target = target.strip()
                    if target.lower().endswith(".md"):
                        if any(ch in target for ch in "*?[]"):
                            continue
                        resolved = (root / target).resolve()
                        if not resolved.exists():
                            diagnostics.append(Diagnostic(_relative_display(path, root), index + 1, "ROUTER_OWNER", f"Missing canonical owner target: {target}"))
                            active_headings = {}
                            continue
                        owner_headings = owner_heading_cache.get(resolved)
                        if owner_headings is None:
                            owner_headings = _heading_map(resolved.read_text(encoding="utf-8").splitlines())
                            owner_heading_cache[resolved] = owner_headings
                        active_headings = owner_headings
                        continue
                    if target not in active_headings:
                        diagnostics.append(Diagnostic(_relative_display(path, root), index + 1, "ROUTER_SECTION", f"Missing heading target: {target}"))
    return diagnostics


def _check_chat_init_router(path: Path, root: Path, text: str) -> list[Diagnostic]:
    if path.name != "CHAT_INIT.md":
        return []
    lines = text.splitlines()
    diagnostics: list[Diagnostic] = []
    for start, end in _section_ranges(lines, CHAT_INIT_ROUTER_HEADING):
        for index in range(start, end):
            line = lines[index]
            if "→" not in line:
                continue
            for target in CODE_SPAN_RE.findall(line):
                target = target.strip()
                if not target.lower().endswith(".md"):
                    continue
                if any(ch in target for ch in "*?[]"):
                    continue
                resolved = (root / target).resolve()
                if not resolved.exists():
                    diagnostics.append(Diagnostic(_relative_display(path, root), index + 1, "ROUTER_OWNER", f"Missing canonical owner target: {target}"))
                    continue
                if "→ Section Router" in line:
                    owner_lines = resolved.read_text(encoding="utf-8").splitlines()
                    if not _section_ranges(owner_lines, "Section Router"):
                        diagnostics.append(Diagnostic(_relative_display(path, root), index + 1, "ROUTER_SECTION", f"Declared Section Router missing from owner: {target}"))
    return diagnostics


def _check_explicit_section_pointers(path: Path, root: Path, text: str) -> list[Diagnostic]:
    """Check explicit owner → section lists only in declared routing surfaces."""
    relative = _relative_display(path, root)
    if relative == "CHAT_INIT.md":
        section_names = (CHAT_INIT_ROUTER_HEADING, "Repository Read Acquisition / Recovery Gate")
    elif relative == "CAPABILITY_INDEX.md":
        section_names = ("Capability pointers",)
    else:
        return []

    lines = text.splitlines()
    ranges = [r for name in section_names for r in _section_ranges(lines, name)]
    main_ranges = _section_ranges(lines, CHAT_INIT_ROUTER_HEADING) if relative == "CHAT_INIT.md" else []
    owner_cache: dict[Path, set[str]] = {}
    diagnostics: list[Diagnostic] = []
    pointer_re = re.compile(r"`([^`\n]+\.md)`\s*→\s*(`[^`\n]+`(?:\s*[、／]\s*`[^`\n]+`)*)")
    for line_no, line in _outside_fence_lines(text):
        if not any(start < line_no <= end for start, end in ranges):
            continue
        if relative == "CAPABILITY_INDEX.md":
            cells = line.split("|")
            if not line.startswith("|") or len(cells) < 4:
                continue
            line = cells[2]  # Only the canonical owner / implementation pointer column.
        elif not line.lstrip().startswith(("- ", "→")):
            continue
        for match in pointer_re.finditer(line):
            owner, targets = match.groups()
            resolved = _machine_index_target(root, owner)
            if resolved is None or not resolved.is_file():
                # The existing CHAT_INIT minimum-router check owns missing-file diagnostics.
                if not any(start < line_no <= end for start, end in main_ranges):
                    diagnostics.append(Diagnostic(relative, line_no, "ROUTER_OWNER", f"Missing canonical owner target: {owner}"))
                continue
            if resolved not in owner_cache:
                owner_text = resolved.read_text(encoding="utf-8")
                headings = set(_heading_map(owner_text.splitlines()))
                if owner == "DEBUG_VALIDATION.md":
                    # Its inline scenario labels are explicit BEH IDs, not Markdown headings.
                    for _, owner_line in _outside_fence_lines(owner_text):
                        scenario = re.fullmatch(r"\*\*(BEH-\d{3})\s+—\s+.+\*\*", owner_line)
                        if scenario:
                            headings.add(scenario.group(1))
                owner_cache[resolved] = headings
            for target in CODE_SPAN_RE.findall(targets):
                # A following artifact path is a separate pointer, not a section name.
                if re.fullmatch(r"[\w./-]+\.(?:md|json|py|txt)", target):
                    continue
                if target not in owner_cache[resolved]:
                    diagnostics.append(Diagnostic(relative, line_no, "ROUTER_SECTION", f"Missing heading target: {owner} → {target}"))
    return diagnostics


def _chat_init_routed_markdown_owners(root: Path) -> set[str] | None:
    path = root / "CHAT_INIT.md"
    if not path.exists():
        return None
    lines = path.read_text(encoding="utf-8").splitlines()
    ranges = _section_ranges(lines, CHAT_INIT_ROUTER_HEADING)
    if not ranges:
        return None
    owners: set[str] = set()
    for start, end in ranges:
        for index in range(start, end):
            line = lines[index]
            if "→" not in line:
                continue
            for target in CODE_SPAN_RE.findall(line):
                target = target.strip()
                if not target.lower().endswith(".md") or any(ch in target for ch in "*?[]"):
                    continue
                owners.add(Path(target).as_posix())
    return owners


def _check_fences(path: Path, root: Path, text: str) -> list[Diagnostic]:
    open_fence: tuple[str, int, int] | None = None
    for line_no, line in enumerate(text.splitlines(), start=1):
        match = FENCE_RE.match(line)
        if not match:
            continue
        marker = match.group(1)
        char = marker[0]
        length = len(marker)
        if open_fence is None:
            open_fence = (char, length, line_no)
        elif char == open_fence[0] and length >= open_fence[1]:
            open_fence = None
    if open_fence is None:
        return []
    return [Diagnostic(_relative_display(path, root), open_fence[2], "FENCE_UNCLOSED", f"Unclosed Markdown fence opened with {open_fence[0] * open_fence[1]}")]


def _check_chatgpt_custom_instructions(root: Path) -> list[Diagnostic]:
    path = root / CHATGPT_CUSTOM_INSTRUCTIONS_NAME
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8")
    diagnostics: list[Diagnostic] = []
    if not text.strip():
        diagnostics.append(Diagnostic(CHATGPT_CUSTOM_INSTRUCTIONS_NAME, 1, "CHATGPT_CUSTOM_INSTRUCTIONS", "ChatGPT Custom Instructions artifact must not be empty"))
    if len(text) > CHATGPT_CUSTOM_INSTRUCTIONS_MAX_CHARS:
        diagnostics.append(Diagnostic(CHATGPT_CUSTOM_INSTRUCTIONS_NAME, 1, "CHATGPT_CUSTOM_INSTRUCTIONS", f"ChatGPT Custom Instructions artifact exceeds {CHATGPT_CUSTOM_INSTRUCTIONS_MAX_CHARS} characters: {len(text)}"))
    if "```" in text or "~~~" in text:
        diagnostics.append(Diagnostic(CHATGPT_CUSTOM_INSTRUCTIONS_NAME, 1, "CHATGPT_CUSTOM_INSTRUCTIONS", "ChatGPT Custom Instructions artifact must be copy-ready plain text without Markdown fences"))
    return diagnostics


def _check_codex_host_instructions(root: Path, *, required: bool) -> list[Diagnostic]:
    name = "CODEX_DESKTOP_INSTRUCTIONS.txt"
    path = root / name
    if not path.exists() and not required:
        return []
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return [Diagnostic(name, 1, "CODEX_HOST_INSTRUCTIONS", "Expected a readable UTF-8 Codex host instruction file")]
    if not text.strip() or "```" in text or "~~~" in text:
        return [Diagnostic(name, 1, "CODEX_HOST_INSTRUCTIONS", "Expected nonempty copy-ready plain text without Markdown fences")]
    return []


def _reject_non_json_constant(value: str) -> Any:
    raise ValueError(f"Non-JSON constant: {value}")


def _check_model_freshness_canary(root: Path, *, required: bool) -> list[Diagnostic]:
    name = "MODEL_FRESHNESS_CANARY.json"
    path = root / name
    if not path.exists() and not required:
        return []

    def error(message: str, line: int = 1) -> list[Diagnostic]:
        return [Diagnostic(name, line, "MODEL_FRESHNESS_CANARY", message)]

    try:
        data = json.loads(path.read_text(encoding="utf-8"), parse_constant=_reject_non_json_constant)
    except json.JSONDecodeError as exc:
        return error("Invalid JSON", exc.lineno)
    except (OSError, UnicodeError, ValueError, RecursionError):
        return error("Expected a readable UTF-8 JSON canary")
    if not isinstance(data, dict):
        return error("Expected a JSON object")
    version = data.get("schema_version")
    if type(version) is not int or version != 1:
        return error("schema_version must be integer 1")
    if data.get("authority") != "freshness-canary-only":
        return error("authority must be freshness-canary-only")
    as_of = data.get("as_of")
    try:
        if not isinstance(as_of, str) or date.fromisoformat(as_of).isoformat() != as_of:
            return error("as_of must be a calendar date in YYYY-MM-DD form")
    except ValueError:
        return error("as_of must be a calendar date in YYYY-MM-DD form")

    classes = data.get("anti_stale_classes")
    if not isinstance(classes, dict) or not classes:
        return error("anti_stale_classes must be a nonempty object")
    for entry in classes.values():
        if not isinstance(entry, dict):
            return error("Each anti_stale_classes entry must be an object")
        exact = entry.get("last_confirmed_exact")
        if not isinstance(exact, str) or not exact.strip():
            return error("Each anti_stale_classes entry needs a nonempty last_confirmed_exact string")
    return []


def _check_cross_agent_adapters(root: Path) -> list[Diagnostic]:
    if not (root / "AGENTS.md").is_file():
        return []

    diagnostics: list[Diagnostic] = []
    texts: dict[str, str] = {}
    for relative, host in CROSS_AGENT_ADAPTERS.items():
        path = root / relative
        if not path.is_file():
            diagnostics.append(Diagnostic(relative, 1, "CROSS_AGENT_ADAPTER", f"Missing cross-agent bootstrap adapter: {relative}"))
            continue

        text = path.read_text(encoding="utf-8")
        texts[relative] = text
        if host not in text:
            diagnostics.append(Diagnostic(relative, 1, "CROSS_AGENT_ADAPTER", f"Host identity missing: {host}"))
        for pointer in CROSS_AGENT_REQUIRED_POINTERS:
            if pointer not in text:
                diagnostics.append(Diagnostic(relative, 1, "CROSS_AGENT_ADAPTER", f"Canonical bootstrap pointer missing: {pointer}"))
        for phrase in CROSS_AGENT_REQUIRED_PHRASES:
            if phrase not in text:
                diagnostics.append(Diagnostic(relative, 1, "CROSS_AGENT_ADAPTER", f"Authority boundary missing phrase: {phrase!r}"))
        if "```" in text or "~~~" in text:
            diagnostics.append(Diagnostic(relative, 1, "CROSS_AGENT_ADAPTER", "Thin cross-agent adapters must not contain fenced policy/code blocks"))
        if len(text.splitlines()) > CROSS_AGENT_MAX_LINES:
            diagnostics.append(Diagnostic(relative, 1, "CROSS_AGENT_ADAPTER", f"Adapter exceeds thin-shim limit of {CROSS_AGENT_MAX_LINES} lines"))

    if len(texts) == len(CROSS_AGENT_ADAPTERS):
        normalized_shared = []
        shared_marker = "## Bootstrap"
        for relative, host in CROSS_AGENT_ADAPTERS.items():
            text = texts[relative]
            marker_index = text.find(shared_marker)
            if marker_index < 0:
                diagnostics.append(Diagnostic(relative, 1, "CROSS_AGENT_ADAPTER", f"Missing shared adapter section: {shared_marker}"))
                continue
            normalized_shared.append(text[marker_index:].replace(host, "<HOST>"))
        if len(normalized_shared) == len(CROSS_AGENT_ADAPTERS) and len(set(normalized_shared)) != 1:
            diagnostics.append(Diagnostic("CLAUDE.md", 1, "CROSS_AGENT_ADAPTER", "Cross-agent adapters drift: shared bootstrap/authority bodies must remain identical except for host identity"))

    return diagnostics


def _machine_index_target(root: Path, relative: Any) -> Path | None:
    if not isinstance(relative, str) or not relative.strip():
        return None
    resolved = (root / relative).resolve()
    try:
        resolved.relative_to(root.resolve())
    except ValueError:
        return None
    return resolved


def _check_machine_index(root: Path) -> list[Diagnostic]:
    path = root / MACHINE_INDEX_NAME
    if not path.exists():
        return []
    diagnostics: list[Diagnostic] = []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        return [Diagnostic(MACHINE_INDEX_NAME, 1, "MANIFEST_FORMAT", f"Invalid machine routing manifest: {exc}")]
    if not isinstance(data, dict):
        return [Diagnostic(MACHINE_INDEX_NAME, 1, "MANIFEST_FORMAT", "Machine routing manifest must be a JSON object")]
    if data.get("schema_version") != MACHINE_INDEX_SCHEMA_VERSION:
        diagnostics.append(Diagnostic(MACHINE_INDEX_NAME, 1, "MANIFEST_FORMAT", f"schema_version must be {MACHINE_INDEX_SCHEMA_VERSION}"))
    if data.get("authority") != MACHINE_INDEX_AUTHORITY:
        diagnostics.append(Diagnostic(MACHINE_INDEX_NAME, 1, "MANIFEST_FORMAT", f"authority must be {MACHINE_INDEX_AUTHORITY}"))

    referenced_paths: list[tuple[str, Any]] = []
    bootstrap = data.get("bootstrap")
    if not isinstance(bootstrap, dict):
        diagnostics.append(Diagnostic(MACHINE_INDEX_NAME, 1, "MANIFEST_FORMAT", "bootstrap must be an object"))
    else:
        referenced_paths.append(("bootstrap.path", bootstrap.get("path")))

    capabilities = data.get("capabilities")
    seen_ids: set[str] = set()
    manifest_owners: set[str] = set()
    if not isinstance(capabilities, list) or not capabilities:
        diagnostics.append(Diagnostic(MACHINE_INDEX_NAME, 1, "MANIFEST_FORMAT", "capabilities must be a non-empty list"))
    else:
        for index, item in enumerate(capabilities):
            if not isinstance(item, dict):
                diagnostics.append(Diagnostic(MACHINE_INDEX_NAME, 1, "MANIFEST_FORMAT", f"capabilities[{index}] must be an object"))
                continue
            capability_id = item.get("id")
            owner = item.get("owner")
            if not isinstance(capability_id, str) or not capability_id.strip():
                diagnostics.append(Diagnostic(MACHINE_INDEX_NAME, 1, "MANIFEST_FORMAT", f"capabilities[{index}].id must be a non-empty string"))
            elif capability_id in seen_ids:
                diagnostics.append(Diagnostic(MACHINE_INDEX_NAME, 1, "MANIFEST_DUPLICATE", f"Duplicate capability id: {capability_id}"))
            else:
                seen_ids.add(capability_id)
            referenced_paths.append((f"capabilities[{index}].owner", owner))
            if isinstance(owner, str) and owner.strip() and owner.lower().endswith(".md"):
                manifest_owners.add(Path(owner).as_posix())
            section = item.get("section")
            owner_path = _machine_index_target(root, owner)
            if section is not None:
                if not isinstance(section, str) or not section.strip():
                    diagnostics.append(Diagnostic(MACHINE_INDEX_NAME, 1, "MANIFEST_FORMAT", f"capabilities[{index}].section must be a non-empty string when provided"))
                elif owner_path is not None and owner_path.exists() and owner_path.suffix.lower() == ".md":
                    headings = _heading_map(owner_path.read_text(encoding="utf-8").splitlines())
                    if section not in headings:
                        diagnostics.append(Diagnostic(MACHINE_INDEX_NAME, 1, "MANIFEST_SECTION", f"Missing owner section for {capability_id}: {owner} → {section}"))

    for group_name in ("implementations", "adapters"):
        group = data.get(group_name)
        if group is not None:
            if not isinstance(group, dict):
                diagnostics.append(Diagnostic(MACHINE_INDEX_NAME, 1, "MANIFEST_FORMAT", f"{group_name} must be an object"))
            else:
                if group_name == "adapters" and any((root / relative).is_file() for relative in CROSS_AGENT_ADAPTERS):
                    for key, expected_relative in CROSS_AGENT_MACHINE_INDEX_POINTERS.items():
                        actual_relative = group.get(key)
                        if actual_relative != expected_relative:
                            diagnostics.append(Diagnostic(
                                MACHINE_INDEX_NAME,
                                1,
                                "MANIFEST_ADAPTER",
                                f"adapters.{key} must point to {expected_relative}; found {actual_relative!r}",
                            ))
                for key, relative in group.items():
                    referenced_paths.append((f"{group_name}.{key}", relative))

    regression = data.get("behavioral_regression")
    if regression is not None:
        if not isinstance(regression, dict):
            diagnostics.append(Diagnostic(MACHINE_INDEX_NAME, 1, "MANIFEST_FORMAT", "behavioral_regression must be an object"))
        else:
            for key in ("matrix", "runner"):
                referenced_paths.append((f"behavioral_regression.{key}", regression.get(key)))

    for field, relative in referenced_paths:
        target = _machine_index_target(root, relative)
        if target is None:
            diagnostics.append(Diagnostic(MACHINE_INDEX_NAME, 1, "MANIFEST_TARGET", f"{field} must be a repository-relative path"))
        elif not target.exists():
            diagnostics.append(Diagnostic(MACHINE_INDEX_NAME, 1, "MANIFEST_TARGET", f"Missing machine routing target for {field}: {relative}"))

    routed_owners = _chat_init_routed_markdown_owners(root)
    if routed_owners is not None:
        bootstrap_path = bootstrap.get("path") if isinstance(bootstrap, dict) else None
        bootstrap_owner = {Path(bootstrap_path).as_posix()} if isinstance(bootstrap_path, str) and bootstrap_path.lower().endswith(".md") else set()
        for owner in sorted(routed_owners - manifest_owners):
            diagnostics.append(Diagnostic(MACHINE_INDEX_NAME, 1, "ROUTING_CLOSURE", f"CHAT_INIT routed owner missing from machine manifest capabilities: {owner}"))
        for owner in sorted(manifest_owners - routed_owners - bootstrap_owner):
            diagnostics.append(Diagnostic(MACHINE_INDEX_NAME, 1, "ROUTING_CLOSURE", f"Machine manifest capability owner is not reachable from CHAT_INIT routing: {owner}"))
    return diagnostics


def check_repository(root: Path, *, require_maintenance_artifacts: bool = False) -> list[Diagnostic]:
    root = root.resolve()
    diagnostics: list[Diagnostic] = []
    for path in _markdown_files(root):
        text = path.read_text(encoding="utf-8")
        diagnostics.extend(_check_local_links(path, root, text))
        diagnostics.extend(_check_section_router(path, root, text))
        diagnostics.extend(_check_chat_init_router(path, root, text))
        diagnostics.extend(_check_explicit_section_pointers(path, root, text))
        diagnostics.extend(_check_fences(path, root, text))
    diagnostics.extend(_check_same_repository_absolute_anchors(root))
    diagnostics.extend(_check_chatgpt_custom_instructions(root))
    diagnostics.extend(_check_codex_host_instructions(root, required=require_maintenance_artifacts))
    diagnostics.extend(_check_model_freshness_canary(root, required=require_maintenance_artifacts))
    diagnostics.extend(_check_cross_agent_adapters(root))
    diagnostics.extend(_check_machine_index(root))
    return sorted(diagnostics)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run minimal deterministic routing checks for the playbook.")
    parser.add_argument("root", nargs="?", type=Path, default=Path(__file__).resolve().parents[1], help="Repository root. Defaults to the parent of tools/.")
    return parser


def main(argv: list[str] | None = None) -> int:
    if sys.version_info < MIN_PYTHON:
        required = ".".join(str(part) for part in MIN_PYTHON)
        actual = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
        print(f"ERROR TOOLCHAIN Python {required}+ required; found {actual}", file=sys.stderr)
        return 2
    args = _build_parser().parse_args(argv)
    root = args.root.resolve()
    if not root.is_dir():
        print(f"ERROR RUNTIME Repository root is not a directory: {root}", file=sys.stderr)
        return 2
    try:
        diagnostics = check_repository(
            root, require_maintenance_artifacts=root == Path(__file__).resolve().parents[1]
        )
    except (OSError, UnicodeError) as exc:
        print(f"ERROR RUNTIME {exc}", file=sys.stderr)
        return 2
    if diagnostics:
        for item in diagnostics:
            print(f"ERROR {item.code} {item.path}:{item.line}")
            print(item.message)
        print(f"FAIL: {len(diagnostics)} error(s)")
        return 1
    print("PASS: playbook deterministic checks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
