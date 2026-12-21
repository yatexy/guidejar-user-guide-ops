#!/usr/bin/env python3
"""Deterministic QA auditor and copy normalizer for Guidejar user guides.

Checks all 5 team standards defined in references/qa-standards.md:
  1. Standardised stakeholder box color & no ALL CAPS stakeholder names
  2. Full stop (.) at the end of every action step
  3. Dummy data preference & complete PII masking (including top black bar)
  4. No process description in Guidejar folder/process settings
  5. Client-specific rules (e.g., Obayashi rocket emoji ban)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

PROFILES_PATH = Path(__file__).resolve().parent.parent / "references" / "client-profiles.json"

EMOJI_PATTERN = re.compile(
    "["
    "\U0001F300-\U0001F9FF"
    "\U0001FA00-\U0001FAFF"
    "\u2600-\u27BF"
    "\uFE0F"
    "]+",
    flags=re.UNICODE,
)
RGB_PATTERN = re.compile(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)")
EMP_ID_PATTERN = re.compile(r"\(\s*\d{5,9}\s*\)")
ON_BEHALF_PATTERN = re.compile(r"on\s+behalf\s+of\s*:\s*([^\n\r]+)", flags=re.IGNORECASE)


def load_profiles() -> dict[str, Any]:
    with PROFILES_PATH.open("r", encoding="utf-8-sig") as f:
        return json.load(f)


def normalize_color(value: str | None) -> str | None:
    if not value:
        return None
    raw = value.strip().lower()
    if raw.startswith("#"):
        hex_part = raw[1:]
        if len(hex_part) == 3:
            hex_part = "".join(ch * 2 for ch in hex_part)
        if len(hex_part) == 6 and all(c in "0123456789abcdef" for c in hex_part):
            return f"#{hex_part}"
        return raw
    m = RGB_PATTERN.search(raw)
    if m:
        r, g, b = (max(0, min(255, int(m.group(i)))) for i in (1, 2, 3))
        return f"#{r:02x}{g:02x}{b:02x}"
    return raw


def detect_client(guide: dict[str, Any], profiles: dict[str, Any], cli_client: str | None) -> str:
    if cli_client:
        if cli_client not in profiles:
            raise SystemExit(f"Unknown client profile '{cli_client}'. Available: {', '.join(profiles.keys())}")
        return cli_client
    explicit = guide.get("client")
    if explicit and explicit in profiles:
        return explicit
    title = (guide.get("title") or "").strip()
    for name, cfg in profiles.items():
        if name == "default":
            continue
        for prefix in cfg.get("title_prefixes", []):
            if title.lower().startswith(prefix.lower()):
                return name
    return "default"


def is_all_caps_stakeholder(name: str, allowed_acronyms: set[str]) -> bool:
    tokens = re.findall(r"[A-Za-z]+", name)
    if not tokens:
        return False
    non_acronym_tokens = [t for t in tokens if t.upper() not in allowed_acronyms]
    if not non_acronym_tokens:
        return False
    return any(len(t) >= 2 and t.isupper() for t in non_acronym_tokens)


def suggest_title_case_stakeholder(name: str, allowed_acronyms: set[str]) -> str:
    def fix_word(match: re.Match[str]) -> str:
        word = match.group(0)
        if word.upper() in allowed_acronyms:
            return word.upper()
        return word[0].upper() + word[1:].lower()

    return re.sub(r"[A-Za-z]+", fix_word, name.strip())


def contains_dummy_marker(text: str, dummy_keywords: list[str]) -> bool:
    lowered = text.lower()
    return any(k.lower() in lowered for k in dummy_keywords)


def strip_emojis(text: str, only_rocket: bool = False) -> str:
    if only_rocket:
        cleaned = text.replace("\U0001F680", "")
    else:
        cleaned = EMOJI_PATTERN.sub("", text)
    return re.sub(r"\s{2,}", " ", cleaned).strip()


def normalize_action_text(text: str, ban_rocket: bool, ban_all_emojis: bool) -> str:
    fixed = text.strip()
    if ban_all_emojis:
        fixed = strip_emojis(fixed, only_rocket=False)
    elif ban_rocket:
        fixed = strip_emojis(fixed, only_rocket=True)
    fixed = re.sub(r"\.{2,}$", ".", fixed)
    if fixed and not fixed.endswith("."):
        fixed = f"{fixed}."
    return fixed


def audit_single_guide(
    guide: dict[str, Any],
    profiles: dict[str, Any],
    cli_client: str | None = None,
) -> dict[str, Any]:
    client_key = detect_client(guide, profiles, cli_client)
    profile = profiles[client_key]
    allowed_acronyms = {a.upper() for a in profile.get("allowed_acronyms", [])}
    dummy_keywords = profile.get("dummy_keywords", ["dummy", "test "])

    findings: list[dict[str, Any]] = []
    fixed_steps: list[dict[str, Any]] = []

    title = (guide.get("title") or "").strip()
    description = (guide.get("process_description") or guide.get("description") or "").strip()

    # Rule 4: Process description
    if profile.get("ban_process_description", True) and description:
        findings.append({
            "step": "Folder / Settings",
            "rule": "Rule 4 (Process Description)",
            "severity": "FAIL",
            "finding": f"Process description is populated: {description!r}",
            "fix": "Clear the Description field so only the guide title appears.",
        })

    # Rule 5 on guide title
    if profile.get("ban_rocket_emoji", False) and "\U0001F680" in title:
        findings.append({
            "step": "Guide Title",
            "rule": f"Rule 5 ({profile['display_name']} Emoji)",
            "severity": "FAIL",
            "finding": f"Rocket emoji found in guide title: {title!r}",
            "fix": strip_emojis(title, only_rocket=True),
        })

    seen_stakeholder_colors: list[tuple[int, str]] = []
    expected_color = normalize_color(profile.get("stakeholder_color"))

    for idx, step in enumerate(guide.get("steps", []), start=1):
        step_num = step.get("step_number", idx)
        step_label = f"Step {step_num}"
        step_type = (step.get("type") or "action").strip().lower()
        raw_text = step.get("text") or ""
        text = raw_text.strip()
        fixed_text = text

        # Rule 5: Rocket / Emoji checks
        if profile.get("ban_rocket_emoji", False) and "\U0001F680" in text:
            cleaned = strip_emojis(text, only_rocket=True)
            if step_type in ("action", "done") and profile.get("require_step_full_stop", True):
                cleaned = normalize_action_text(cleaned, True, profile.get("ban_all_emojis", False))
            findings.append({
                "step": step_label,
                "rule": f"Rule 5 ({profile['display_name']} Emoji)",
                "severity": "FAIL",
                "finding": f"Rocket emoji present in {text!r}",
                "fix": cleaned,
            })
            fixed_text = cleaned
        elif profile.get("ban_all_emojis", False) and EMOJI_PATTERN.search(text):
            cleaned = strip_emojis(text, only_rocket=False)
            findings.append({
                "step": step_label,
                "rule": f"Rule 5 ({profile['display_name']} Emoji)",
                "severity": "FAIL",
                "finding": f"Emoji present in {text!r}",
                "fix": cleaned,
            })
            fixed_text = cleaned

        # Rule 1: Stakeholder box rules
        if step_type == "stakeholder":
            if profile.get("ban_all_caps_stakeholder", True) and is_all_caps_stakeholder(text, allowed_acronyms):
                suggested = suggest_title_case_stakeholder(text, allowed_acronyms)
                findings.append({
                    "step": step_label,
                    "rule": "Rule 1 (Stakeholder Casing)",
                    "severity": "FAIL",
                    "finding": f"Stakeholder name uses ALL CAPS: {text!r}",
                    "fix": suggested,
                })
                fixed_text = suggested

            norm_color = normalize_color(step.get("stakeholder_color"))
            if norm_color:
                seen_stakeholder_colors.append((step_num, norm_color))
                if expected_color and norm_color != expected_color:
                    findings.append({
                        "step": step_label,
                        "rule": "Rule 1 (Stakeholder Color)",
                        "severity": "FAIL",
                        "finding": f"Stakeholder box color {norm_color} does not match {profile['display_name']} standard {expected_color}",
                        "fix": f"Set stakeholder box background color to {expected_color}.",
                    })
            else:
                findings.append({
                    "step": step_label,
                    "rule": "Rule 1 (Stakeholder Color)",
                    "severity": "WARN",
                    "finding": "Stakeholder box color was not recorded in audit input.",
                    "fix": f"Verify visually that the stakeholder box uses the standard color{f' ({expected_color})' if expected_color else ''}.",
                })

        # Rule 2: Full stop punctuation
        if step_type in ("action", "done") and profile.get("require_step_full_stop", True):
            check_text = strip_emojis(text, only_rocket=False) if profile.get("ban_all_emojis", False) else text
            if check_text and not check_text.endswith("."):
                suggested = normalize_action_text(
                    text,
                    profile.get("ban_rocket_emoji", False),
                    profile.get("ban_all_emojis", False),
                )
                findings.append({
                    "step": step_label,
                    "rule": "Rule 2 (Punctuation)",
                    "severity": "FAIL",
                    "finding": f"Missing trailing full stop in {text!r}",
                    "fix": suggested,
                })
                fixed_text = suggested
            elif check_text.endswith(".."):
                suggested = normalize_action_text(
                    text,
                    profile.get("ban_rocket_emoji", False),
                    profile.get("ban_all_emojis", False),
                )
                findings.append({
                    "step": step_label,
                    "rule": "Rule 2 (Punctuation)",
                    "severity": "FAIL",
                    "finding": f"Double full stop at end of {text!r}",
                    "fix": suggested,
                })
                fixed_text = suggested

        # Rule 3: PII & Top Black Bar Masking
        if step.get("has_unmasked_top_bar"):
            findings.append({
                "step": step_label,
                "rule": "Rule 3 (PII Masking)",
                "severity": "FAIL",
                "finding": "Top black 'On behalf of:' proxy bar is unmasked in screenshot.",
                "fix": "In Guidejar Image Editor, apply Blur box (Intensity 40) or cover box across the top black bar.",
            })

        unmasked_items = step.get("unmasked_pii_items") or []
        if unmasked_items:
            findings.append({
                "step": step_label,
                "rule": "Rule 3 (PII Masking)",
                "severity": "FAIL",
                "finding": f"Unmasked employee PII detected: {', '.join(str(x) for x in unmasked_items)}",
                "fix": "Use dummy data if possible, or blur/cover all listed fields in Guidejar Image Editor (Intensity 40).",
            })

        banner = (step.get("detected_actor_banner") or "").strip()
        if banner and not contains_dummy_marker(banner, dummy_keywords):
            if not step.get("top_bar_masked", False):
                findings.append({
                    "step": step_label,
                    "rule": "Rule 3 (PII / Dummy Data)",
                    "severity": "FAIL",
                    "finding": "Non-dummy employee detected in 'On behalf of:' banner (top black bar appears unmasked).",
                    "fix": "Re-record with a dummy account or mask the top black bar and greeting in Guidejar Image Editor.",
                })

        ocr_text = (step.get("screenshot_ocr_text") or "").strip()
        if ocr_text:
            m = ON_BEHALF_PATTERN.search(ocr_text)
            if m and not contains_dummy_marker(m.group(1), dummy_keywords) and not step.get("top_bar_masked", False):
                findings.append({
                    "step": step_label,
                    "rule": "Rule 3 (PII / OCR)",
                    "severity": "FAIL",
                    "finding": "OCR detected unmasked non-dummy 'On behalf of:' text in screenshot.",
                    "fix": "Blur or cover the top black bar and welcome greeting containing the real employee name.",
                })
            if EMP_ID_PATTERN.search(ocr_text) and not contains_dummy_marker(ocr_text, dummy_keywords):
                findings.append({
                    "step": step_label,
                    "rule": "Rule 3 (PII / Employee ID)",
                    "severity": "WARN",
                    "finding": "Potential real employee ID pattern (e.g. 6-8 digits in parentheses) detected in screenshot text.",
                    "fix": "Verify whether this is real employee data and mask it if not a dummy account.",
                })

        if EMP_ID_PATTERN.search(text) and not contains_dummy_marker(text, dummy_keywords):
            findings.append({
                "step": step_label,
                "rule": "Rule 3 (PII in Step Text)",
                "severity": "WARN",
                "finding": f"Potential employee ID found in step text: {text!r}",
                "fix": "Remove personal identifiers from step copy or replace with generic wording.",
            })

        fixed_steps.append({
            "step_number": step_num,
            "type": step_type,
            "original": text,
            "fixed": fixed_text,
            "changed": fixed_text != text,
        })

    # Rule 1 cross-step stakeholder color consistency
    if profile.get("enforce_stakeholder_color_consistency", True) and len(seen_stakeholder_colors) > 1:
        unique_colors = sorted({c for _, c in seen_stakeholder_colors})
        if len(unique_colors) > 1:
            detail = ", ".join(f"Step {n}={c}" for n, c in seen_stakeholder_colors)
            findings.append({
                "step": "Stakeholder Slides",
                "rule": "Rule 1 (Stakeholder Color Consistency)",
                "severity": "FAIL",
                "finding": f"Inconsistent stakeholder box colors across guide ({detail}).",
                "fix": f"Standardise all stakeholder boxes to a single color{f' ({expected_color})' if expected_color else ''}.",
            })

    fail_count = sum(1 for f in findings if f["severity"] == "FAIL")
    warn_count = sum(1 for f in findings if f["severity"] == "WARN")
    status = "PASS" if fail_count == 0 else "FAIL"

    return {
        "title": title or "(Untitled Guide)",
        "url": guide.get("url", ""),
        "client": client_key,
        "client_display": profile["display_name"],
        "status": status,
        "fail_count": fail_count,
        "warn_count": warn_count,
        "findings": findings,
        "fixed_copy": fixed_steps,
    }


def render_markdown(reports: list[dict[str, Any]], include_fix_copy: bool) -> str:
    lines: list[str] = []
    for rep in reports:
        lines.append(f"# QA Audit Report — {rep['title']}")
        lines.append("")
        if rep["url"]:
            lines.append(f"- **URL**: {rep['url']}")
        lines.append(f"- **Client Profile**: {rep['client_display']} (`{rep['client']}`)")
        lines.append(f"- **Result**: **{rep['status']}** ({rep['fail_count']} FAIL, {rep['warn_count']} WARN)")
        lines.append("")

        if not rep["findings"]:
            lines.append("All automated QA checks passed with 0 issues.")
            lines.append("")
        else:
            lines.append("## Issues Found")
            lines.append("")
            lines.append("| Step | Rule | Severity | Finding | Recommended Fix |")
            lines.append("| :--- | :--- | :--- | :--- | :--- |")
            for item in rep["findings"]:
                step = str(item["step"]).replace("|", "\\|")
                rule = str(item["rule"]).replace("|", "\\|")
                sev = str(item["severity"])
                finding = str(item["finding"]).replace("|", "\\|")
                fix = str(item["fix"]).replace("|", "\\|")
                lines.append(f"| {step} | {rule} | {sev} | {finding} | {fix} |")
            lines.append("")

        if include_fix_copy:
            changed = [s for s in rep["fixed_copy"] if s["changed"]]
            lines.append("## Auto-Corrected Copy")
            lines.append("")
            if not changed:
                lines.append("No text changes required.")
            else:
                for s in changed:
                    lines.append(f"- **Step {s['step_number']}**: `{s['original']}` -> `{s['fixed']}`")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit Guidejar user guides against team QA standards.")
    parser.add_argument("input", help="Path to guide extract JSON file (single guide object or {guides: [...]})")
    parser.add_argument("--client", default=None, help="Client profile key from references/client-profiles.json")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown", help="Output format")
    parser.add_argument("--fix-copy", action="store_true", help="Include auto-corrected step copy in output")
    parser.add_argument("--strict", action="store_true", help="Exit with code 1 if any FAIL finding exists")
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: Input file not found: {input_path}", file=sys.stderr)
        return 2

    profiles = load_profiles()
    with input_path.open("r", encoding="utf-8-sig") as f:
        payload = json.load(f)

    if isinstance(payload, dict) and "guides" in payload and isinstance(payload["guides"], list):
        guides = payload["guides"]
    elif isinstance(payload, list):
        guides = payload
    elif isinstance(payload, dict):
        guides = [payload]
    else:
        print("Error: Input JSON must be a guide object or a list of guides.", file=sys.stderr)
        return 2

    reports = [audit_single_guide(g, profiles, args.client) for g in guides]

    if args.format == "json":
        print(json.dumps(reports if len(reports) > 1 else reports[0], ensure_ascii=False, indent=2))
    else:
        print(render_markdown(reports, include_fix_copy=args.fix_copy))

    has_fail = any(r["fail_count"] > 0 for r in reports)
    return 1 if (args.strict and has_fail) else 0


if __name__ == "__main__":
    raise SystemExit(main())
