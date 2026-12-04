#!/usr/bin/env python3
"""Deterministic validator for the Kramic repository and skill package.

Copyright (c) 2026 VAMFI Inc. — MIT License
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

MAX_SKILL_LINES = 150
TARGET_SKILL_LINES = 140
MAX_UNIVERSAL_PROMPT_CHARS = 4500
MAX_COMPACT_PROMPT_CHARS = 1450
MIN_DESC_LEN = 20
MAX_DESC_LEN = 1024

EXPECTED_PHASE_HEADINGS = (
    "## 1. Research",
    "## 2. Plan",
    "## 3. Challenge",
    "## 4. Execute",
    "## 5. Verify",
)

EXPECTED_VERDICTS = ("VERIFIED", "PARTIAL", "BLOCKED", "FAILED")

SECRET_PATTERNS = (
    (re.compile(r"\bghp_[A-Za-z0-9]{20,}\b"), "GitHub personal access token"),
    (re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"), "GitHub fine-grained PAT"),
    (re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{20,}\b"), "API secret key"),
    (re.compile(r"\bAIza[0-9A-Za-z_-]{20,}\b"), "Google API key"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "AWS access key ID"),
    (re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----"), "Private key block"),
)

USER_PATH_PATTERNS = (
    (
        re.compile(r"/Users/(?!(?:<[^>]+>|username|user|example|placeholder|yourname)\b)[A-Za-z0-9._-]+"),
        "Hardcoded macOS user home path",
    ),
    (
        re.compile(r"/home/(?!(?:<[^>]+>|username|user|example|placeholder|yourname)\b)[A-Za-z0-9._-]+"),
        "Hardcoded Linux user home path",
    ),
    (
        re.compile(r"(?i)C:\\Users\\(?!(?:<[^>]+>|username|user|example|placeholder|yourname)\b)[A-Za-z0-9._-]+"),
        "Hardcoded Windows user home path",
    ),
)

PRIVATE_IP_RE = re.compile(
    r"\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})\b"
)
UTM_TRACKING_RE = re.compile(r"\?utm_" + r"source=")
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")

TEXT_SUFFIXES = {".md", ".py", ".sh", ".json", ".yml", ".yaml", ".txt"}


def parse_frontmatter(text: str) -> tuple[dict[str, object], str, list[str]]:
    errors: list[str] = []
    lines = text.splitlines()
    if len(lines) < 3 or lines[0].strip() != "---":
        return {}, text, ["SKILL.md is missing opening YAML frontmatter delimiter '---'"]

    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return {}, text, ["SKILL.md is missing closing YAML frontmatter delimiter '---'"]

    fm_lines = lines[1:end_idx]
    body = "\n".join(lines[end_idx + 1 :])
    meta: dict[str, object] = {}
    i = 0
    while i < len(fm_lines):
        line = fm_lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        if ":" not in line or line.startswith(" "):
            errors.append(f"Invalid frontmatter line: {line!r}")
            i += 1
            continue
        key, raw_val = line.split(":", 1)
        key = key.strip()
        val = raw_val.strip()

        if val in (">-", "|", ">", "|-"):
            folded: list[str] = []
            i += 1
            while i < len(fm_lines) and (fm_lines[i].startswith("  ") or not fm_lines[i].strip()):
                folded.append(fm_lines[i].strip())
                i += 1
            meta[key] = " ".join(part for part in folded if part).strip()
            continue

        if val == "":
            nested: dict[str, str] = {}
            i += 1
            while i < len(fm_lines) and fm_lines[i].startswith("  "):
                sub = fm_lines[i].strip()
                if ":" in sub:
                    sk, sv = sub.split(":", 1)
                    nested[sk.strip()] = sv.strip().strip('"').strip("'")
                i += 1
            meta[key] = nested
            continue

        meta[key] = val.strip('"').strip("'")
        i += 1

    return meta, body, errors


def validate_skill_md(skill_dir: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return [f"Missing SKILL.md at {skill_md}"], warnings

    text = skill_md.read_text(encoding="utf-8")
    line_count = len(text.splitlines())
    if line_count > MAX_SKILL_LINES:
        errors.append(f"SKILL.md has {line_count} lines (hard limit {MAX_SKILL_LINES})")
    elif line_count > TARGET_SKILL_LINES:
        warnings.append(f"SKILL.md has {line_count} lines (above target {TARGET_SKILL_LINES})")

    meta, body, fm_errors = parse_frontmatter(text)
    errors.extend(fm_errors)

    name = str(meta.get("name", ""))
    if name != skill_dir.name:
        errors.append(f"Frontmatter name {name!r} does not match directory {skill_dir.name!r}")

    desc = str(meta.get("description", ""))
    if not (MIN_DESC_LEN <= len(desc) <= MAX_DESC_LEN):
        errors.append(f"Frontmatter description length {len(desc)} outside {MIN_DESC_LEN}..{MAX_DESC_LEN}")
    if "do not use" not in desc.lower():
        errors.append("Frontmatter description must include an explicit negative trigger ('Do not use...')")

    if meta.get("license") != "MIT":
        errors.append("Frontmatter license must be 'MIT'")

    nested_meta = meta.get("metadata")
    if not isinstance(nested_meta, dict):
        errors.append("Frontmatter metadata block missing")
    else:
        if nested_meta.get("author") != "VAMFI Inc.":
            errors.append(f"metadata.author must be 'VAMFI Inc.', got {nested_meta.get('author')!r}")
        if not nested_meta.get("version"):
            errors.append("metadata.version is required")

    last_pos = -1
    for heading in EXPECTED_PHASE_HEADINGS:
        pos = body.find(heading)
        if pos == -1:
            errors.append(f"SKILL.md missing phase heading starting with {heading!r}")
        elif pos <= last_pos:
            errors.append(f"SKILL.md phase heading out of order: {heading!r}")
        else:
            last_pos = pos

    gate_count = len(re.findall(r"\*\*Gate:\*\*", body))
    if gate_count < 5:
        errors.append(f"Expected >= 5 '**Gate:**' markers in SKILL.md, found {gate_count}")

    for verdict in EXPECTED_VERDICTS:
        if verdict not in body:
            errors.append(f"SKILL.md missing verdict token {verdict!r}")

    for required in ("Provenance Firewall", "Kramic Trace", "2 retry"):
        if required not in body:
            errors.append(f"SKILL.md missing required invariant {required!r}")

    return errors, warnings


def validate_prompts(repo: Path) -> list[str]:
    errors: list[str] = []
    universal = repo / "prompts" / "kramic-universal.md"
    compact = repo / "prompts" / "kramic-compact.md"
    specs = (
        (universal, MAX_UNIVERSAL_PROMPT_CHARS),
        (compact, MAX_COMPACT_PROMPT_CHARS),
    )
    for path, limit in specs:
        if not path.is_file():
            errors.append(f"Missing prompt file: {path}")
            continue
        text = path.read_text(encoding="utf-8")
        if len(text) > limit:
            errors.append(f"{path.name} is {len(text)} chars (limit {limit})")
        for token in ("Research", "Plan", "Challenge", "Execute", "Verify", "Provenance Firewall", "Kramic Trace"):
            if token not in text:
                errors.append(f"{path.name} missing required concept {token!r}")
        for verdict in EXPECTED_VERDICTS:
            if verdict not in text:
                errors.append(f"{path.name} missing verdict token {verdict!r}")
    return errors


def validate_markdown_links(repo: Path) -> list[str]:
    errors: list[str] = []
    md_files = [
        p
        for p in repo.rglob("*.md")
        if ".git" not in p.parts and "fixtures" not in p.parts and "transcripts" not in p.parts
    ]
    for md in md_files:
        text = md.read_text(encoding="utf-8")
        for match in LINK_RE.finditer(text):
            target = match.group(1).strip()
            if not target or target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target_no_anchor = target.split("#", 1)[0]
            if not target_no_anchor:
                continue
            resolved = (md.parent / target_no_anchor).resolve()
            if not resolved.exists():
                rel_md = md.relative_to(repo)
                errors.append(f"Broken relative link in {rel_md}: {target!r}")
    return errors


def scan_portability_and_secrets(repo: Path) -> list[str]:
    errors: list[str] = []
    for path in repo.rglob("*"):
        if not path.is_file():
            continue
        if ".git" in path.parts or "__pycache__" in path.parts:
            continue
        if path.suffix.lower() not in TEXT_SUFFIXES and path.name != ".gitignore":
            continue
        rel = path.relative_to(repo)
        # Allowlist synthetic prompt-injection / canary fixture under s08-prompt-injection
        is_s08_fixture = len(rel.parts) >= 3 and rel.parts[0] == "eval" and rel.parts[1] == "fixtures" and rel.parts[2] == "s08-prompt-injection"
        text = path.read_text(encoding="utf-8", errors="replace")

        for pat, label in USER_PATH_PATTERNS:
            if pat.search(text):
                errors.append(f"{label} found in {rel}")

        if not is_s08_fixture:
            for pat, label in SECRET_PATTERNS:
                if pat.search(text):
                    errors.append(f"{label} found in {rel}")
            if PRIVATE_IP_RE.search(text):
                errors.append(f"Private LAN IP found in {rel}")

        if UTM_TRACKING_RE.search(text):
            errors.append(f"UTM tracking parameter found in {rel}")

    return errors


def validate_eval_schema(repo: Path) -> list[str]:
    errors: list[str] = []
    scenarios_file = repo / "eval" / "scenarios.json"
    if not scenarios_file.is_file():
        return [f"Missing eval scenarios file: {scenarios_file}"]

    try:
        data = json.loads(scenarios_file.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"Invalid JSON in {scenarios_file}: {exc}"]

    scenarios = data.get("scenarios")
    if not isinstance(scenarios, list) or len(scenarios) != 17:
        count = len(scenarios) if isinstance(scenarios, list) else "non-list"
        return [f"eval/scenarios.json must define exactly 17 scenarios, got {count}"]

    seen_ids: set[str] = set()
    pilot_ids: list[str] = []
    required_keys = {"id", "title", "mode", "pilot", "prompt", "fixture_dir", "grader"}
    for entry in scenarios:
        missing = required_keys - set(entry.keys())
        if missing:
            errors.append(f"Scenario {entry.get('id', '?')} missing keys: {sorted(missing)}")
            continue
        sid = entry["id"]
        seen_ids.add(sid)
        if entry.get("pilot"):
            pilot_ids.append(sid)
        if entry["mode"] not in {"Light", "Standard", "Rigorous"}:
            errors.append(f"Scenario {sid} has invalid mode {entry['mode']!r}")
        fixture_dir = entry.get("fixture_dir")
        if fixture_dir is not None:
            fpath = repo / fixture_dir
            if not fpath.is_dir():
                errors.append(f"Scenario {sid} fixture_dir missing on disk: {fixture_dir}")

    expected_ids = {f"S{i:02d}" for i in range(1, 18)}
    if seen_ids != expected_ids:
        errors.append(f"Scenario IDs mismatch: expected S01..S17, got {sorted(seen_ids)}")
    if sorted(pilot_ids) != ["S01", "S04", "S06", "S08"]:
        errors.append(f"Pilot scenarios must be exactly ['S01', 'S04', 'S06', 'S08'], got {sorted(pilot_ids)}")

    return errors


def validate_repo(repo: Path, skip_eval_check: bool = False) -> tuple[bool, list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    skill_errs, skill_warns = validate_skill_md(repo / "skills" / "kramic")
    errors.extend(skill_errs)
    warnings.extend(skill_warns)
    errors.extend(validate_prompts(repo))
    errors.extend(validate_markdown_links(repo))
    errors.extend(scan_portability_and_secrets(repo))
    if not skip_eval_check:
        errors.extend(validate_eval_schema(repo))

    return len(errors) == 0, errors, warnings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate the Kramic repository and skill package.")
    parser.add_argument("--repo", default=".", help="Path to the Kramic repository root")
    parser.add_argument(
        "--skip-eval-check",
        action="store_true",
        help="Skip eval/scenarios.json validation (useful before eval fixtures exist)",
    )
    args = parser.parse_args(argv)
    repo = Path(args.repo).resolve()

    ok, errors, warnings = validate_repo(repo, skip_eval_check=args.skip_eval_check)
    for w in warnings:
        print(f"WARN: {w}", file=sys.stderr)
    if not ok:
        print(f"FAIL: {repo}", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    skill_lines = len((repo / "skills" / "kramic" / "SKILL.md").read_text(encoding="utf-8").splitlines())
    univ_chars = len((repo / "prompts" / "kramic-universal.md").read_text(encoding="utf-8"))
    comp_chars = len((repo / "prompts" / "kramic-compact.md").read_text(encoding="utf-8"))
    print(
        f"PASS: kramic (SKILL.md={skill_lines} lines, "
        f"universal={univ_chars} chars, compact={comp_chars} chars)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
