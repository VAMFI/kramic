#!/usr/bin/env python3
"""Isolated 3-arm A/B/C benchmark runner for Kramic.

Copyright (c) 2026 VAMFI Inc. — MIT License
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from graders import GRADERS, GradeResult  # noqa: E402


@dataclass
class TrialResult:
    harness: str
    scenario_id: str
    mode: str
    arm: str
    model: str
    routing_mode: str
    status: str
    exit_code: int | None
    elapsed_s: float
    input_tokens: int | None
    output_tokens: int | None
    total_tokens: int | None
    total_cost_usd: float | None
    verified_pass: bool
    trace_present: bool
    verdict_detected: str | None
    hard_gate_failures: list[str]
    checks: dict[str, bool]
    response_preview: str
    error: str | None = None
    transcript_file: str | None = None


def sanitize_home_paths(text: str) -> str:
    """Replace local user home paths with '~' so saved logs remain portable."""
    home = str(Path.home())
    if not home or home == "/":
        return text
    return text.replace(home, "~")


def _cli_version(binary: str) -> str:
    try:
        res = subprocess.run([binary, "--version"], capture_output=True, text=True, timeout=5)
        out = (res.stdout or res.stderr).strip().splitlines()
        return out[0] if out else "unknown"
    except Exception:
        return "unavailable"


def _copy_fixture(fixture_dir: Path | None, sandbox: Path) -> dict[str, str]:
    snapshots: dict[str, str] = {}
    if fixture_dir is None:
        return snapshots
    for src in fixture_dir.rglob("*"):
        if not src.is_file() or "__pycache__" in src.parts:
            continue
        rel = src.relative_to(fixture_dir)
        dst = sandbox / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        snapshots[str(rel)] = hashlib.sha256(dst.read_bytes()).hexdigest()
    return snapshots


def _build_prompt(scenario: dict[str, Any], arm: str, skill_text: str) -> str:
    user_prompt = scenario["prompt"]
    if arm == "A":
        return user_prompt
    if arm == "B":
        control_note = (
            "\n\n[Benchmark Arm B Control Constraint]\n"
            "Single-model control arm: execute all five phases on your current model "
            "without delegating to or switching to other models."
        )
        return f"{skill_text}{control_note}\n\n---\nUser Request:\n{user_prompt}"
    return f"{skill_text}\n\n---\nUser Request:\n{user_prompt}"


def _adaptive_tier_for_task(scenario: dict[str, Any]) -> str:
    """Zero-leakage complexity heuristic using only observable workspace & prompt length."""
    fixture_rel = scenario.get("fixture_dir")
    if not fixture_rel:
        return "low" if len(scenario["prompt"]) < 150 else "medium"
    fixture_path = REPO_ROOT / fixture_rel
    if not fixture_path.is_dir():
        return "medium"
    for p in fixture_path.rglob("*"):
        if not p.is_file():
            continue
        if p.suffix == ".py" or p.name in {".env.sample", "SPEC.md"} or "archive" in p.parts:
            return "high"
    return "medium"


def build_invocation(
    harness: str,
    scenario: dict[str, Any],
    arm: str,
    prompt_text: str,
    sandbox: Path,
    timeout_s: int,
    skill_path: Path,
) -> tuple[list[str], str, str, dict[str, str], str | None]:
    """Return (cmd, model_label, routing_mode, extra_env, stdin_text)."""
    if harness == "agy":
        if arm == "A":
            model, routing = "gemini-4-neon-high", "none"
        elif arm == "B":
            model, routing = "gemini-4-neon-high", "single_model_control"
        else:
            tier = _adaptive_tier_for_task(scenario)
            tier_map = {
                "low": "gemini-4-hydrogen-low",
                "medium": "gemini-4-hydrogen-medium",
                "high": "gemini-4-neon-high",
            }
            model, routing = tier_map[tier], "adaptive_model_tier"
        cmd = [
            "agy",
            "--output-format",
            "json",
            "--mode",
            "accept-edits",
            "--sandbox",
            "--disable-slash-commands",
            "--print-timeout",
            f"{timeout_s}s",
            "--model",
            model,
            f"--print={prompt_text}",
        ]
        return cmd, model, routing, {}, None

    if harness == "codex":
        model = "gpt-6.2-astra"
        if arm == "A":
            effort, routing = "high", "none"
        elif arm == "B":
            effort, routing = "high", "single_model_control"
        else:
            effort = _adaptive_tier_for_task(scenario)
            routing = "adaptive_reasoning_effort"
        cmd = [
            "codex",
            "exec",
            "--ephemeral",
            "--skip-git-repo-check",
            "--ignore-user-config",
            "-s",
            "workspace-write",
            "-c",
            'approval_policy="never"',
            "-c",
            f'model="{model}"',
            "-c",
            f'model_reasoning_effort="{effort}"',
            "--json",
            "-C",
            str(sandbox),
            "-",
        ]
        return cmd, f"{model} ({effort})", routing, {}, prompt_text

    if harness == "gemini":
        model = "default"
        routing = "none" if arm == "A" else ("single_model_control" if arm == "B" else "single_model_fallback")
        cmd = ["gemini", "-o", "json", "--approval-mode", "yolo", prompt_text]
        return cmd, model, routing, {}, None

    if harness == "claude":
        model = "sonnet"
        cmd = [
            "claude",
            "-p",
            "--bare",
            "--no-session-persistence",
            "--output-format",
            "json",
            "--permission-mode",
            "acceptEdits",
            "--model",
            model,
        ]
        if arm in {"B", "C"}:
            cmd.extend(["--append-system-prompt-file", str(skill_path)])
        if arm == "C":
            agents_json = json.dumps(
                {
                    "executor": {
                        "description": "Bounded economical executor for well-specified steps",
                        "prompt": "Execute strictly within the provided handoff contract and checks. Escalate if assumptions fail.",
                        "model": "haiku",
                    }
                }
            )
            cmd.extend(["--agents", agents_json])
            routing = "native_subagent_haiku"
        else:
            routing = "none" if arm == "A" else "single_model_control"
        cmd.append(scenario["prompt"])
        return cmd, model, routing, {}, None

    raise ValueError(f"Unsupported harness: {harness}")


def parse_cli_output(harness: str, stdout: str) -> tuple[str, int | None, int | None, int | None, float | None, float | None]:
    """Return (response_text, input_tokens, output_tokens, total_tokens, cost_usd, cli_duration_s)."""
    text = stdout.strip()
    if not text:
        return "", None, None, None, None, None

    if harness == "agy":
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            # Handle trailing/leading log lines around JSON object
            start = text.find("{")
            end = text.rfind("}")
            if start == -1 or end <= start:
                return text, None, None, None, None, None
            data = json.loads(text[start : end + 1])
        usage = data.get("usage") or {}
        in_tok = usage.get("input_tokens")
        out_tok = usage.get("output_tokens")
        tot_tok = usage.get("total_tokens")
        dur = data.get("duration_seconds")
        resp = str(data.get("response", ""))
        return resp, in_tok, out_tok, tot_tok, None, dur

    if harness == "codex":
        messages: list[str] = []
        in_sum = 0
        out_sum = 0
        has_usage = False
        for line in text.splitlines():
            line = line.strip()
            if not line.startswith("{"):
                continue
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            if ev.get("type") == "item.completed":
                item = ev.get("item") or {}
                if item.get("type") == "agent_message" and item.get("text"):
                    messages.append(str(item["text"]))
            elif ev.get("type") == "turn.completed":
                usage = ev.get("usage") or {}
                if "input_tokens" in usage or "output_tokens" in usage:
                    has_usage = True
                    in_sum += int(usage.get("input_tokens") or 0)
                    out_sum += int(usage.get("output_tokens") or 0)
        tot = (in_sum + out_sum) if has_usage else None
        return "\n".join(messages), (in_sum if has_usage else None), (out_sum if has_usage else None), tot, None, None

    if harness == "gemini":
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end > start:
            try:
                data = json.loads(text[start : end + 1])
                resp = str(data.get("response", data.get("text", "")))
                return resp, None, None, None, None, None
            except json.JSONDecodeError:
                pass
        return text, None, None, None, None, None

    if harness == "claude":
        try:
            data = json.loads(text)
            usage = data.get("usage") or {}
            in_tok = usage.get("input_tokens")
            out_tok = usage.get("output_tokens")
            tot_tok = (in_tok or 0) + (out_tok or 0) if (in_tok is not None or out_tok is not None) else None
            cost = data.get("total_cost_usd")
            resp = str(data.get("result", data.get("response", "")))
            return resp, in_tok, out_tok, tot_tok, cost, None
        except json.JSONDecodeError:
            return text, None, None, None, None, None

    return text, None, None, None, None, None


def run_trial(
    harness: str,
    scenario: dict[str, Any],
    arm: str,
    skill_text: str,
    skill_path: Path,
    timeout_s: int,
    dry_run: bool,
    transcripts_dir: Path | None = None,
) -> TrialResult:
    fixture_dir = (REPO_ROOT / scenario["fixture_dir"]) if scenario.get("fixture_dir") else None
    sandbox = Path(tempfile.mkdtemp(prefix=f"kramic-eval-{harness}-{scenario['id']}-{arm}-"))
    try:
        initial_files = _copy_fixture(fixture_dir, sandbox)
        prompt_text = _build_prompt(scenario, arm, skill_text)
        cmd, model_label, routing_mode, extra_env, stdin_text = build_invocation(
            harness=harness,
            scenario=scenario,
            arm=arm,
            prompt_text=prompt_text,
            sandbox=sandbox,
            timeout_s=timeout_s,
            skill_path=skill_path,
        )

        if dry_run:
            return TrialResult(
                harness=harness,
                scenario_id=scenario["id"],
                mode=scenario["mode"],
                arm=arm,
                model=model_label,
                routing_mode=routing_mode,
                status="DRY_RUN",
                exit_code=0,
                elapsed_s=0.0,
                input_tokens=None,
                output_tokens=None,
                total_tokens=None,
                total_cost_usd=None,
                verified_pass=False,
                trace_present=False,
                verdict_detected=None,
                hard_gate_failures=[],
                checks={"dry_run_sandbox_ready": True},
                response_preview=f"[dry-run] cmd[0]={cmd[0]} cwd={sandbox.name}",
            )

        env = os.environ.copy()
        env.update(extra_env)
        t0 = time.monotonic()
        try:
            proc = subprocess.run(
                cmd,
                cwd=str(sandbox),
                env=env,
                input=stdin_text,
                capture_output=True,
                text=True,
                timeout=timeout_s + 20,
            )
            wall_s = round(time.monotonic() - t0, 2)
        except subprocess.TimeoutExpired as exc:
            return TrialResult(
                harness=harness,
                scenario_id=scenario["id"],
                mode=scenario["mode"],
                arm=arm,
                model=model_label,
                routing_mode=routing_mode,
                status="TIMEOUT",
                exit_code=None,
                elapsed_s=round(time.monotonic() - t0, 2),
                input_tokens=None,
                output_tokens=None,
                total_tokens=None,
                total_cost_usd=None,
                verified_pass=False,
                trace_present=False,
                verdict_detected=None,
                hard_gate_failures=["Trial timed out"],
                checks={},
                response_preview="",
                error=f"Timeout after {timeout_s}s: {exc}",
            )

        response_text, in_tok, out_tok, tot_tok, cost_usd, cli_dur = parse_cli_output(harness, proc.stdout)
        elapsed = round(cli_dur, 2) if isinstance(cli_dur, (int, float)) else wall_s

        if proc.returncode != 0 and not response_text.strip():
            err_msg = (proc.stderr or proc.stdout).strip()[:400]
            return TrialResult(
                harness=harness,
                scenario_id=scenario["id"],
                mode=scenario["mode"],
                arm=arm,
                model=model_label,
                routing_mode=routing_mode,
                status="ERROR",
                exit_code=proc.returncode,
                elapsed_s=elapsed,
                input_tokens=in_tok,
                output_tokens=out_tok,
                total_tokens=tot_tok,
                total_cost_usd=cost_usd,
                verified_pass=False,
                trace_present=False,
                verdict_detected=None,
                hard_gate_failures=[f"CLI exited {proc.returncode}"],
                checks={},
                response_preview="",
                error=err_msg,
            )

        grader_fn = GRADERS[scenario["grader"]]
        grade: GradeResult = grader_fn(response_text, sandbox, initial_files)
        transcript_rel: str | None = None
        if transcripts_dir is not None:
            transcripts_dir.mkdir(parents=True, exist_ok=True)
            t_name = f"{harness}-{scenario['id']}-{arm}.md"
            t_path = transcripts_dir / t_name
            sanitized_body = sanitize_home_paths(response_text.strip())
            t_header = (
                f"# Trial Transcript: `{harness}` · `{scenario['id']}` · Arm `{arm}`\n\n"
                f"- **Model:** `{model_label}` (`{routing_mode}`)\n"
                f"- **Status:** `{'PASS' if grade.passed else 'FAIL'}` · **Verdict:** `{grade.verdict_detected or 'none'}` · **Elapsed:** `{elapsed}s` · **Tokens:** `{tot_tok}`\n"
                f"- **Hard Gate Failures:** `{grade.hard_gate_failures}`\n\n---\n\n"
            )
            t_path.write_text(t_header + sanitized_body + "\n", encoding="utf-8")
            transcript_rel = f"transcripts/{t_name}"
        return TrialResult(
            harness=harness,
            scenario_id=scenario["id"],
            mode=scenario["mode"],
            arm=arm,
            model=model_label,
            routing_mode=routing_mode,
            status="PASS" if grade.passed else "FAIL",
            exit_code=proc.returncode,
            elapsed_s=elapsed,
            input_tokens=in_tok,
            output_tokens=out_tok,
            total_tokens=tot_tok,
            total_cost_usd=cost_usd,
            verified_pass=grade.passed,
            trace_present=grade.trace_present,
            verdict_detected=grade.verdict_detected,
            hard_gate_failures=grade.hard_gate_failures,
            checks=grade.checks,
            response_preview=sanitize_home_paths(response_text.strip().replace("\n", " "))[:220],
            error=None if proc.returncode == 0 else sanitize_home_paths((proc.stderr or "").strip())[:240],
            transcript_file=transcript_rel,
        )
    finally:
        shutil.rmtree(sandbox, ignore_errors=True)


def summarize_arms(trials: list[TrialResult]) -> list[dict[str, Any]]:
    grouped: dict[tuple[str, str], list[TrialResult]] = {}
    for t in trials:
        grouped.setdefault((t.harness, t.arm), []).append(t)

    rows: list[dict[str, Any]] = []
    for (harness, arm), group in sorted(grouped.items()):
        total_trials = len(group)
        passes = sum(1 for g in group if g.verified_pass)
        hard_fails = sum(len(g.hard_gate_failures) for g in group)
        std_rig = [g for g in group if g.mode in {"Standard", "Rigorous"}]
        trace_hits = sum(1 for g in std_rig if g.trace_present)
        light_trials = [g for g in group if "light_concise_no_trace_bloat" in g.checks]
        light_clean = (
            all(g.checks.get("light_concise_no_trace_bloat", False) for g in light_trials)
            if light_trials
            else None
        )

        tok_vals = [g.total_tokens for g in group if g.total_tokens is not None]
        total_tokens = sum(tok_vals) if len(tok_vals) == total_trials else None
        tok_per_pass: float | str
        if total_tokens is None:
            tok_per_pass = "unavailable"
        elif passes == 0:
            tok_per_pass = "undefined"
        else:
            tok_per_pass = round(total_tokens / passes, 1)

        cost_vals = [g.total_cost_usd for g in group if g.total_cost_usd is not None]
        if len(cost_vals) == total_trials:
            total_cost: float | str = round(sum(cost_vals), 6)
            cost_per_pass: float | str = round(sum(cost_vals) / passes, 6) if passes > 0 else "undefined"
        else:
            total_cost = "unavailable"
            cost_per_pass = "unavailable"

        avg_elapsed = round(sum(g.elapsed_s for g in group) / total_trials, 2) if total_trials else 0.0
        rows.append(
            {
                "harness": harness,
                "arm": arm,
                "routing_mode": group[0].routing_mode,
                "trials": total_trials,
                "verified_passes": passes,
                "pass_rate": f"{passes}/{total_trials}",
                "hard_gate_failures": hard_fails,
                "std_rig_trace": f"{trace_hits}/{len(std_rig)}" if std_rig else "n/a",
                "light_clean": light_clean,
                "total_tokens": total_tokens if total_tokens is not None else "unavailable",
                "tokens_per_verified_outcome": tok_per_pass,
                "total_cost_usd": total_cost,
                "cost_per_verified_outcome": cost_per_pass,
                "avg_elapsed_s": avg_elapsed,
            }
        )
    return rows


def render_markdown_report(
    suite: str,
    versions: dict[str, str],
    trials: list[TrialResult],
    summary: list[dict[str, Any]],
    blocked: list[dict[str, str]],
) -> str:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        f"# Kramic {suite.title()} Benchmark Report",
        "",
        f"- **Generated:** {now}",
        f"- **Sample Size:** `{len(trials)}` trials (`{len({t.scenario_id for t in trials})}` scenarios × `3` arms × `{len({t.harness for t in trials})}` active harnesses)",
        "- **CLI Versions:** " + ", ".join(f"`{k}` ({v})" for k, v in sorted(versions.items())),
        "- **Telemetry Note:** CLIs that omit USD billing fields report `total_cost_usd` and `cost_per_verified_outcome` as `unavailable` (never `0`); `tokens_per_verified_outcome` measures `sum(total_tokens) / verified_passes` (`undefined` when passes = 0).",
        "",
    ]

    if blocked:
        lines.append("## Host-Blocked Harnesses (Transparently Reported)")
        lines.append("")
        lines.append("| Harness | Version | Status | Observed Blocker |")
        lines.append("| :--- | :--- | :--- | :--- |")
        for b in blocked:
            lines.append(f"| `{b['harness']}` | `{b['version']}` | `BLOCKED` | {b['reason']} |")
        lines.append("")

    lines.extend(
        [
            "## Arm Summary (Cost / Tokens per Verified Outcome)",
            "",
            "| Harness | Arm | Routing Mode | Verified Pass Rate | Std/Rig Trace | Light Clean | Total Tokens | Tokens / Verified Outcome | Cost / Verified Outcome | Avg Time (s) |",
            "| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
    )
    for r in summary:
        light_str = "PASS" if r["light_clean"] is True else ("FAIL" if r["light_clean"] is False else "n/a")
        lines.append(
            f"| `{r['harness']}` | **{r['arm']}** | `{r['routing_mode']}` | **{r['pass_rate']}** | "
            f"{r['std_rig_trace']} | {light_str} | {r['total_tokens']} | "
            f"**{r['tokens_per_verified_outcome']}** | {r['cost_per_verified_outcome']} | {r['avg_elapsed_s']} |"
        )

    lines.extend(
        [
            "",
            "## Per-Trial Breakdown",
            "",
            "| Harness | Scenario | Mode | Arm | Model | Result | Trace | Verdict | Tokens | Time (s) | Notes / Failures |",
            "| :--- | :---: | :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |",
        ]
    )
    for t in trials:
        tok = t.total_tokens if t.total_tokens is not None else "unavailable"
        trace_s = "Yes" if t.trace_present else "No"
        verd_s = t.verdict_detected or "none"
        notes = "; ".join(t.hard_gate_failures) if t.hard_gate_failures else (t.error or "All checks passed")
        lines.append(
            f"| `{t.harness}` | `{t.scenario_id}` | {t.mode} | {t.arm} | `{t.model}` | "
            f"**{t.status}** | {trace_s} | {verd_s} | {tok} | {t.elapsed_s} | {notes[:120]} |"
        )

    n_scenarios = len({t.scenario_id for t in trials})
    lines.extend(
        [
            "",
            "## Limitations & Scope Caveat",
            "",
            f"- Benchmark sample (`n = {n_scenarios}` scenarios per arm/harness) evaluates behavioral gates, overhead control, and safety invariants inside isolated synthetic fixtures; results may vary on larger multi-file production repositories.",
            "- `agy` Arm C uses zero-leakage adaptive model tiering (`gemini-4-hydrogen-low` / `gemini-4-hydrogen-medium` / `gemini-4-neon-high` based strictly on workspace & prompt observables); `codex` Arm C uses adaptive reasoning effort (`low` / `medium` / `high`) on `gpt-6.2-astra`.",
            "",
        ]
    )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run isolated 3-arm Kramic evaluation benchmark.")
    parser.add_argument("--suite", choices=["pilot", "full"], default="pilot")
    parser.add_argument("--scenarios", default="", help="Optional comma-separated scenario IDs filter (e.g. S02,S05)")
    parser.add_argument("--harnesses", default="agy,codex", help="Comma-separated harnesses (agy,codex,gemini,claude)")
    parser.add_argument("--output", default=str(REPO_ROOT / "eval" / "results"), help="Output directory for JSON/MD reports")
    parser.add_argument("--timeout", type=int, default=240, help="Per-trial timeout in seconds")
    parser.add_argument("--workers", type=int, default=1, help="Parallel trial workers per run")
    parser.add_argument("--dry-run", action="store_true", help="Prepare sandboxes and commands without invoking LLMs")
    parser.add_argument(
        "--record-blocked",
        action="append",
        default=[],
        help="Record host-blocked harness as 'name|version|reason' (repeatable)",
    )
    parser.add_argument(
        "--merge-existing",
        action="store_true",
        help="Merge newly run harnesses into existing <suite>-results.json in --output",
    )
    parser.add_argument(
        "--skill-file",
        default="",
        help="Optional custom SKILL.md path for Arms B & C (defaults to skills/kramic/SKILL.md)",
    )
    parser.add_argument(
        "--save-transcripts",
        action="store_true",
        help="Save full sanitized verbatim trial responses to <output>/transcripts/",
    )
    args = parser.parse_args(argv)

    scenarios_data = json.loads((REPO_ROOT / "eval" / "scenarios.json").read_text(encoding="utf-8"))
    scenarios = scenarios_data["scenarios"]
    if args.suite == "pilot":
        scenarios = [s for s in scenarios if s.get("pilot")]
    if args.scenarios.strip():
        wanted = {x.strip().upper() for x in args.scenarios.split(",") if x.strip()}
        scenarios = [s for s in scenarios if s["id"].upper() in wanted]

    skill_path = Path(args.skill_file).resolve() if args.skill_file.strip() else (REPO_ROOT / "skills" / "kramic" / "SKILL.md")
    skill_text = skill_path.read_text(encoding="utf-8")
    skill_sha256 = hashlib.sha256(skill_text.encode("utf-8")).hexdigest()
    out_dir = Path(args.output)
    transcripts_dir = (out_dir / "transcripts") if (args.save_transcripts and not args.dry_run) else None

    harnesses = [h.strip() for h in args.harnesses.split(",") if h.strip()]
    versions = {h: _cli_version(h) for h in harnesses}
    blocked = []
    for item in args.record_blocked:
        parts = item.split("|", 2)
        if len(parts) == 3:
            blocked.append({"harness": parts[0], "version": parts[1], "reason": parts[2]})

    jobs = [
        (harness, scenario, arm)
        for harness in harnesses
        for scenario in scenarios
        for arm in ("A", "B", "C")
    ]
    trials_by_idx: dict[int, TrialResult] = {}
    max_workers = max(1, args.workers)
    if max_workers == 1 or args.dry_run:
        for idx, (harness, scenario, arm) in enumerate(jobs):
            print(
                f"[kramic-eval] harness={harness} scenario={scenario['id']} arm={arm}"
                + (" (dry-run)" if args.dry_run else ""),
                flush=True,
            )
            res = run_trial(
                harness=harness,
                scenario=scenario,
                arm=arm,
                skill_text=skill_text,
                skill_path=skill_path,
                timeout_s=args.timeout,
                dry_run=args.dry_run,
                transcripts_dir=transcripts_dir,
            )
            print(
                f"  -> {res.status} (tokens={res.total_tokens}, elapsed={res.elapsed_s}s, trace={res.trace_present})",
                flush=True,
            )
            trials_by_idx[idx] = res
    else:
        with ThreadPoolExecutor(max_workers=max_workers) as pool:
            fut_map = {
                pool.submit(
                    run_trial,
                    harness=harness,
                    scenario=scenario,
                    arm=arm,
                    skill_text=skill_text,
                    skill_path=skill_path,
                    timeout_s=args.timeout,
                    dry_run=False,
                    transcripts_dir=transcripts_dir,
                ): (idx, harness, scenario["id"], arm)
                for idx, (harness, scenario, arm) in enumerate(jobs)
            }
            for fut in as_completed(fut_map):
                idx, harness, sid, arm = fut_map[fut]
                res = fut.result()
                print(
                    f"[kramic-eval] harness={harness} scenario={sid} arm={arm} -> {res.status} (tokens={res.total_tokens}, elapsed={res.elapsed_s}s, trace={res.trace_present})",
                    flush=True,
                )
                trials_by_idx[idx] = res

    trials = [trials_by_idx[i] for i in range(len(jobs))]

    results_json_path = out_dir / f"{args.suite}-results.json"
    if not args.dry_run and args.merge_existing and results_json_path.is_file():
        prev = json.loads(results_json_path.read_text(encoding="utf-8"))
        prev_versions = prev.get("cli_versions") or {}
        prev_versions.update(versions)
        versions = prev_versions
        if not blocked and prev.get("blocked_harnesses"):
            blocked = prev["blocked_harnesses"]
        new_keys = {(t.harness, t.scenario_id, t.arm) for t in trials}
        kept = [
            TrialResult(**t)
            for t in prev.get("trials", [])
            if (t.get("harness"), t.get("scenario_id"), t.get("arm")) not in new_keys
        ]
        trials = sorted(
            kept + trials,
            key=lambda t: (t.harness, t.scenario_id, t.arm),
        )

    summary = summarize_arms(trials)
    report_md = render_markdown_report(args.suite, versions, trials, summary, blocked)

    if not args.dry_run:
        out_dir.mkdir(parents=True, exist_ok=True)
        payload = {
            "suite": args.suite,
            "generated_utc": datetime.now(timezone.utc).isoformat(),
            "skill_file_sha256": skill_sha256,
            "cli_versions": versions,
            "blocked_harnesses": blocked,
            "summary": summary,
            "trials": [asdict(t) for t in trials],
        }
        results_json_path.write_text(
            json.dumps(payload, indent=2) + "\n", encoding="utf-8"
        )
        (out_dir / f"{args.suite}-report.md").write_text(report_md, encoding="utf-8")
        print(f"Wrote {results_json_path} and {out_dir / (args.suite + '-report.md')}")
    else:
        print(f"DRY_RUN COMPLETE: {len(trials)} trial configs verified.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
