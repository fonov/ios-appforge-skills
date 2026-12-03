#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import shlex
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from PIL import Image

try:
    import yaml
except ImportError:  # pragma: no cover - optional at runtime
    yaml = None  # type: ignore[assignment]


SKILL_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONTRACT = SKILL_ROOT / "references" / "ds-validation-contract.yaml"
DESIGN_LINT_SCRIPT = SKILL_ROOT / "scripts" / "design_lint_swiftui.sh"


@dataclass(frozen=True)
class SurfaceRect:
    x: int
    y: int
    width: int
    height: int

    @property
    def right(self) -> int:
        return self.x + self.width

    def as_dict(self) -> dict[str, int]:
        return {"x": self.x, "y": self.y, "width": self.width, "height": self.height, "right": self.right}


@dataclass
class Finding:
    rule_id: str
    severity: str
    message: str
    context: dict[str, Any] = field(default_factory=dict)

    def as_dict(self) -> dict[str, Any]:
        return {
            "rule_id": self.rule_id,
            "severity": self.severity,
            "message": self.message,
            "context": self.context,
        }


def run(command: list[str], *, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, text=True, capture_output=True, cwd=cwd)


def load_yaml(path: Path) -> dict[str, Any]:
    if yaml is None:
        raise RuntimeError("PyYAML is required to load profile/contract files")
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


def load_contract(profile_path: Path | None, strictness: str) -> dict[str, Any]:
    contract = load_yaml(DEFAULT_CONTRACT) if DEFAULT_CONTRACT.is_file() else {"rules": {}, "strictness_profiles": {}}
    if profile_path and profile_path.is_file():
        override = load_yaml(profile_path)
        rules = contract.setdefault("rules", {})
        rules.update(override.get("rules", {}))
        profiles = contract.setdefault("strictness_profiles", {})
        profiles.update(override.get("strictness_profiles", {}))
    contract["active_strictness"] = strictness
    return contract


def resolve_app_config(app_repo: Path | None) -> dict[str, Any]:
    if app_repo is None:
        return {}
    candidates = [
        app_repo / "APP_FORGE_CONFIG.json",
        app_repo / "docs" / "APP_FORGE_CONFIG.json",
        app_repo / "docs" / "appforge" / "APP_FORGE_CONFIG.json",
    ]
    for path in candidates:
        if path.is_file():
            try:
                return json.loads(path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                return {}
    return {}


def resolve_design_contract(app_repo: Path | None) -> dict[str, Any]:
    if app_repo is None or yaml is None:
        return {}
    contract_path = app_repo / "docs" / "app_blueprint_contract.yaml"
    if not contract_path.is_file():
        return {}
    return load_yaml(contract_path)


def resolve_development_mode(app_repo: Path | None) -> str:
    """Read the product mode while keeping the approved v5 design authoritative."""
    contract = resolve_design_contract(app_repo)
    product = contract.get("product", {})
    if not isinstance(product, dict):
        return "appforge_native"
    mode = str(product.get("development_mode", "appforge_native"))
    return mode if mode in {"appforge_native", "reference_first"} else "appforge_native"


def parse_hex_color(value: object) -> tuple[int, int, int] | None:
    raw = str(value).strip().lstrip("#")
    if len(raw) != 6:
        return None
    try:
        return tuple(int(raw[index:index + 2], 16) for index in (0, 2, 4))  # type: ignore[return-value]
    except ValueError:
        return None


def design_palette_colors(app_contract: dict[str, Any], appearance: str | None = None) -> list[tuple[int, int, int]]:
    design = app_contract.get("design", {})
    palette = design.get("palette", {}) if isinstance(design, dict) else {}
    colors: list[tuple[int, int, int]] = []
    if isinstance(palette, dict):
        appearances = (appearance,) if appearance in {"light", "dark"} else ("light", "dark")
        for selected_appearance in appearances:
            values = palette.get(selected_appearance, {})
            if not isinstance(values, dict):
                continue
            for value in values.values():
                parsed = parse_hex_color(value)
                if parsed is not None and parsed not in colors:
                    colors.append(parsed)
    return colors


def matching_screen_contract(path: Path, app_contract: dict[str, Any]) -> dict[str, Any] | None:
    haystack = path.stem.lower().replace("-", "_")
    screens = app_contract.get("screens", [])
    if not isinstance(screens, list):
        return None
    matches = [
        screen for screen in screens
        if isinstance(screen, dict) and str(screen.get("id", "")).lower().replace("-", "_") in haystack
    ]
    return max(matches, key=lambda item: len(str(item.get("id", ""))), default=None)


def audit_contract_palette(
    path: Path,
    screen: dict[str, Any] | None,
    palette_colors: list[tuple[int, int, int]],
    *,
    tolerance: float,
    minimum_ratio: float,
) -> dict[str, Any]:
    acceptance = screen.get("design_acceptance", {}) if isinstance(screen, dict) else {}
    if isinstance(acceptance, dict) and acceptance.get("allow_media_colors") is True:
        return {"status": "skipped", "reason": "screen_contract_allows_media_colors"}
    if not palette_colors:
        return {"status": "skipped", "reason": "no_contract_palette"}

    with Image.open(path) as raw_image:
        image = raw_image.convert("RGB")
        image.thumbnail((240, 520))
        quantized = image.quantize(colors=16, method=Image.Quantize.MEDIANCUT).convert("RGB")
        counts = quantized.getcolors(maxcolors=16) or []
        total = max(1, quantized.width * quantized.height)

    undeclared: list[dict[str, Any]] = []
    for count, color in counts:
        ratio = count / total
        if ratio < minimum_ratio:
            continue
        nearest = min(color_distance(color, token) for token in palette_colors)
        if nearest > tolerance:
            undeclared.append({"color": "#%02X%02X%02X" % color, "ratio": round(ratio, 4), "nearest_distance": round(nearest, 2)})
    return {"status": "pass" if not undeclared else "fail", "undeclared_dominant_colors": undeclared}


def effective_severity(rule_id: str, contract: dict[str, Any], *, ocr_unavailable: bool = False) -> str:
    rule = contract.get("rules", {}).get(rule_id, {})
    if ocr_unavailable and rule_id == "DS-REQ-TEXT":
        return str(rule.get("ocr_unavailable_severity", "soft"))
    severity = str(rule.get("default_severity", "hard"))
    strictness = contract.get("active_strictness", "standard")
    profile = contract.get("strictness_profiles", {}).get(strictness, {})
    if rule_id in profile.get("promote_soft_to_hard", []):
        return "hard"
    if strictness == "strict" and rule.get("strict_severity"):
        return str(rule["strict_severity"])
    return severity


def inspect_png(path: Path) -> dict[str, object]:
    if shutil.which("sips") is not None:
        result = run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", "-g", "hasAlpha", str(path)])
        if result.returncode != 0:
            return {"path": str(path), "status": "fail", "error": result.stderr.strip() or result.stdout.strip()}
        width = height = None
        has_alpha = "unknown"
        for line in result.stdout.splitlines():
            text = line.strip()
            if text.startswith("pixelWidth:"):
                width = int(text.split(":", 1)[1].strip())
            elif text.startswith("pixelHeight:"):
                height = int(text.split(":", 1)[1].strip())
            elif text.startswith("hasAlpha:"):
                has_alpha = text.split(":", 1)[1].strip().lower()
        return {"path": str(path), "status": "pass", "width": width, "height": height, "has_alpha": has_alpha}
    try:
        with Image.open(path) as img:
            width, height = img.size
            has_alpha = "yes" if ("A" in img.getbands() or "transparency" in img.info) else "no"
        return {"path": str(path), "status": "pass", "width": width, "height": height, "has_alpha": has_alpha}
    except Exception as exc:
        return {"path": str(path), "status": "fail", "error": str(exc)}


def ocr_png(path: Path, language: str) -> dict[str, object]:
    if shutil.which("tesseract") is None:
        return {"status": "skipped", "reason": "tesseract_not_found", "text": ""}
    result = run(["tesseract", str(path), "stdout", "-l", language])
    if result.returncode != 0:
        return {"status": "fail", "reason": result.stderr.strip(), "text": ""}
    return {"status": "pass", "text": result.stdout.strip()}


def color_distance(left: tuple[int, int, int], right: tuple[int, int, int]) -> float:
    return sum((left[index] - right[index]) ** 2 for index in range(3)) ** 0.5


def median_color(colors: list[tuple[int, int, int]]) -> tuple[int, int, int]:
    channels = []
    for channel in range(3):
        values = sorted(color[channel] for color in colors)
        channels.append(values[len(values) // 2])
    return tuple(channels)  # type: ignore[return-value]


def detect_surface_rects(
    path: Path,
    *,
    min_width_ratio: float,
    min_height: int,
    max_width_ratio: float,
    sample_step: int,
    edge_sample: int,
    color_distance_threshold: float,
) -> list[SurfaceRect]:
    with Image.open(path) as raw_image:
        image = raw_image.convert("RGB")
        width, height = image.size
        pixels = image.load()

        row_runs: list[tuple[int, int, int]] = []
        min_width = int(width * min_width_ratio)
        max_width = int(width * max_width_ratio)
        safe_top = max(60, int(height * 0.05))
        safe_bottom = height - max(80, int(height * 0.08))

        for y in range(safe_top, safe_bottom, sample_step):
            edge_colors = [pixels[x, y] for x in range(0, min(edge_sample, width))]
            edge_colors.extend(pixels[x, y] for x in range(max(0, width - edge_sample), width))
            row_background = median_color(edge_colors)

            runs: list[tuple[int, int]] = []
            run_start: int | None = None
            for x in range(width):
                is_surface = color_distance(pixels[x, y], row_background) >= color_distance_threshold
                if is_surface and run_start is None:
                    run_start = x
                elif not is_surface and run_start is not None:
                    runs.append((run_start, x))
                    run_start = None
            if run_start is not None:
                runs.append((run_start, width))

            candidates = [
                (start, end)
                for start, end in runs
                if min_width <= end - start <= max_width and start > 8 and width - end > 8
            ]
            if not candidates:
                continue
            start, end = max(candidates, key=lambda candidate: candidate[1] - candidate[0])
            row_runs.append((y, start, end))

        rects: list[SurfaceRect] = []
        active: list[tuple[int, int, int]] = []
        for run in row_runs:
            if not active:
                active = [run]
                continue
            previous_y, previous_start, previous_end = active[-1]
            _, start, end = run
            if run[0] - previous_y <= sample_step * 2 and abs(start - previous_start) <= 14 and abs(end - previous_end) <= 14:
                active.append(run)
            else:
                rect = make_rect(active, sample_step)
                if rect.height >= min_height:
                    rects.append(rect)
                active = [run]
        if active:
            rect = make_rect(active, sample_step)
            if rect.height >= min_height:
                rects.append(rect)

        return merge_duplicate_rects(rects)


def make_rect(runs: list[tuple[int, int, int]], sample_step: int) -> SurfaceRect:
    y_values = [run[0] for run in runs]
    starts = sorted(run[1] for run in runs)
    ends = sorted(run[2] for run in runs)
    x = starts[len(starts) // 2]
    right = ends[len(ends) // 2]
    return SurfaceRect(x=x, y=min(y_values), width=right - x, height=max(y_values) - min(y_values) + sample_step)


def merge_duplicate_rects(rects: list[SurfaceRect]) -> list[SurfaceRect]:
    merged: list[SurfaceRect] = []
    for rect in rects:
        if merged and abs(rect.x - merged[-1].x) <= 10 and abs(rect.right - merged[-1].right) <= 10 and rect.y <= merged[-1].y + merged[-1].height + 18:
            previous = merged[-1]
            top = min(previous.y, rect.y)
            bottom = max(previous.y + previous.height, rect.y + rect.height)
            x = min(previous.x, rect.x)
            right = max(previous.right, rect.right)
            merged[-1] = SurfaceRect(x=x, y=top, width=right - x, height=bottom - top)
        else:
            merged.append(rect)
    return merged


def audit_insets(path: Path, args: argparse.Namespace) -> dict[str, object]:
    rects = detect_surface_rects(
        path,
        min_width_ratio=args.inset_min_width_ratio,
        min_height=args.inset_min_height,
        max_width_ratio=args.inset_max_width_ratio,
        sample_step=args.inset_sample_step,
        edge_sample=args.inset_edge_sample,
        color_distance_threshold=args.inset_color_distance,
    )
    with Image.open(path) as raw_image:
        image_width = raw_image.size[0]
    max_leading = int(image_width * args.inset_max_edge_ratio)
    max_trailing = int(image_width * args.inset_max_edge_ratio)
    rects = [
        rect for rect in rects
        if rect.x <= max_leading and image_width - rect.right <= max_trailing
    ]
    if len(rects) < args.inset_min_surfaces:
        return {"status": "skipped", "reason": "not_enough_surfaces", "surface_count": len(rects), "surfaces": [rect.as_dict() for rect in rects]}

    lefts = [rect.x for rect in rects]
    rights = [rect.right for rect in rects]
    left_span = max(lefts) - min(lefts)
    right_span = max(rights) - min(rights)
    issues = []
    if left_span > args.inset_tolerance:
        issues.append(f"left inset span {left_span}px exceeds tolerance {args.inset_tolerance}px")
    if right_span > args.inset_tolerance:
        issues.append(f"right inset span {right_span}px exceeds tolerance {args.inset_tolerance}px")
    return {
        "status": "pass" if not issues else "fail",
        "issues": issues,
        "left_span": left_span,
        "right_span": right_span,
        "surface_count": len(rects),
        "surfaces": [rect.as_dict() for rect in rects],
    }


def add_finding(
    findings: list[Finding],
    *,
    rule_id: str,
    severity: str,
    message: str,
    context: dict[str, Any] | None = None,
) -> None:
    findings.append(Finding(rule_id=rule_id, severity=severity, message=message, context=context or {}))


def run_design_lint(app_repo: Path, contract: dict[str, Any]) -> tuple[dict[str, Any], list[Finding]]:
    findings: list[Finding] = []
    if not DESIGN_LINT_SCRIPT.is_file():
        add_finding(
            findings,
            rule_id="DS-LINT-TOKENS",
            severity="hard",
            message=f"Bundled design lint script missing: {DESIGN_LINT_SCRIPT}",
        )
        return {"status": "fail", "reason": "script_missing"}, findings

    result = run(["bash", str(DESIGN_LINT_SCRIPT), str(app_repo)])
    status = "pass" if result.returncode == 0 else "fail"
    step = {
        "status": status,
        "stdout": result.stdout.strip(),
        "stderr": result.stderr.strip(),
        "returncode": result.returncode,
    }
    if status != "pass":
        severity = effective_severity("DS-LINT-TOKENS", contract)
        add_finding(
            findings,
            rule_id="DS-LINT-TOKENS",
            severity=severity,
            message="Design lint failed: raw SwiftUI styling values detected",
            context={"stdout": result.stdout.strip(), "stderr": result.stderr.strip()},
        )
    return step, findings


def run_generic_design_evaluation(app_repo: Path, contract: dict[str, Any]) -> tuple[dict[str, Any], list[Finding]]:
    cli = app_repo / "scripts" / "appforge.py"
    if not cli.is_file():
        return {"status": "skipped", "reason": "appforge_cli_missing"}, []
    result = run([sys.executable, str(cli), "design", "evaluate", "--app", str(app_repo), "--strict"])
    step = {"status": "pass" if result.returncode == 0 else "fail", "returncode": result.returncode, "stdout": result.stdout, "stderr": result.stderr}
    if result.returncode == 0:
        return step, []
    return step, [
        Finding(
            rule_id="DS-GENERIC-UI",
            severity=effective_severity("DS-GENERIC-UI", contract),
            message=(result.stdout.strip() or result.stderr.strip() or "generic UI evaluation requires another iteration")[-2000:],
        )
    ]


def run_test_commands(
    app_repo: Path | None,
    commands: list[str],
    contract: dict[str, Any],
) -> tuple[list[dict[str, Any]], list[Finding]]:
    findings: list[Finding] = []
    steps: list[dict[str, Any]] = []
    for command in commands:
        parts = shlex.split(command)
        result = subprocess.run(parts, text=True, capture_output=True, cwd=app_repo)
        step = {
            "command": command,
            "status": "pass" if result.returncode == 0 else "fail",
            "returncode": result.returncode,
            "stdout_tail": result.stdout.strip()[-2000:],
            "stderr_tail": result.stderr.strip()[-2000:],
        }
        steps.append(step)
        if result.returncode != 0:
            severity = effective_severity("DS-TEST-FAIL", contract)
            add_finding(
                findings,
                rule_id="DS-TEST-FAIL",
                severity=severity,
                message=f"Test command failed: {command}",
                context={"returncode": result.returncode, "stderr_tail": step["stderr_tail"]},
            )
    return steps, findings


def load_manifest(path: Path | None) -> list[dict[str, Any]]:
    if path is None or not path.is_file():
        return []
    payload = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(payload, list):
        return payload
    return payload.get("screenshots", [])


def screenshot_matches_manifest_entry(screenshot: Path, entry: dict[str, Any]) -> bool:
    name = str(entry.get("file", "")).lower()
    screen = str(entry.get("screen", "")).lower()
    appearance = str(entry.get("appearance", "")).lower()
    state = str(entry.get("state", "")).lower()
    haystack = screenshot.as_posix().lower()
    tokens = [token for token in (name, screen, appearance, state) if token]
    return all(token in haystack for token in tokens)


def verify_manifest(
    screenshots: list[Path],
    manifest_entries: list[dict[str, Any]],
    contract: dict[str, Any],
) -> list[Finding]:
    findings: list[Finding] = []
    for entry in manifest_entries:
        if any(screenshot_matches_manifest_entry(path, entry) for path in screenshots):
            continue
        severity = effective_severity("DS-MANIFEST-MISSING", contract)
        add_finding(
            findings,
            rule_id="DS-MANIFEST-MISSING",
            severity=severity,
            message="Required screenshot/state missing from manifest",
            context=entry,
        )
    return findings


def is_paywall_screenshot(path: Path, patterns: list[str]) -> bool:
    haystack = path.as_posix().lower()
    return any(pattern.lower() in haystack for pattern in patterns)


BLOCKING_RULE_IDS = frozenset({"DS-SCREENSHOT-MISSING", "DS-TEST-FAIL"})


def classify_findings(
    findings: list[Finding],
    contract: dict[str, Any],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    hard: list[dict[str, Any]] = []
    soft = [item.as_dict() for item in findings if item.severity == "soft"]
    blocked: list[dict[str, Any]] = []
    for item in findings:
        if item.severity != "hard":
            continue
        payload = item.as_dict()
        rule = contract.get("rules", {}).get(item.rule_id, {})
        if item.rule_id in BLOCKING_RULE_IDS and rule.get("blocks_pipeline"):
            blocked.append(payload)
        else:
            hard.append(payload)
    return hard, soft, blocked


def compute_verdict(hard: list[dict[str, Any]], blocked: list[dict[str, Any]]) -> str:
    if blocked:
        return "BLOCKED"
    if hard:
        return "FIX_REQUIRED"
    return "PASS"


def exit_code_for_verdict(verdict: str) -> int:
    if verdict == "BLOCKED":
        return 2
    if verdict == "FIX_REQUIRED":
        return 1
    return 0


def audit_screenshots(
    args: argparse.Namespace,
    contract: dict[str, Any],
    app_config: dict[str, Any],
    app_contract: dict[str, Any],
) -> tuple[list[dict[str, Any]], list[Finding], list[Path]]:
    findings: list[Finding] = []
    root = Path(args.screenshots_dir).expanduser().resolve()
    screenshots = sorted(
        path
        for pattern in ("**/*.png", "**/*.jpg", "**/*.jpeg")
        for path in root.glob(pattern)
    )
    results: list[dict[str, Any]] = []
    tesseract_available = shutil.which("tesseract") is not None

    if not screenshots:
        severity = effective_severity("DS-SCREENSHOT-MISSING", contract)
        add_finding(
            findings,
            rule_id="DS-SCREENSHOT-MISSING",
            severity=severity,
            message=f"No PNG/JPG screenshots found in {root}",
        )
        return results, findings, screenshots

    ui_polish = app_config.get("ui_polish", {})
    forbidden_text = args.forbidden_text or ui_polish.get("forbidden_text") or contract.get("rules", {}).get("DS-PLACEHOLDER", {}).get("default_forbidden", [])
    required_text = args.required_text or ui_polish.get("required_text", [])
    paywall_rule = contract.get("rules", {}).get("DS-PAYWALL-DISCLOSURE", {})
    paywall_patterns = paywall_rule.get("screen_patterns", ["paywall", "subscription"])
    monetization = app_config.get("monetization", {})
    if not monetization and isinstance(app_contract.get("monetization"), dict):
        monetization = app_contract["monetization"]
    paywall_required = bool(monetization.get("paywall_required", monetization.get("subscriptions_enabled", False)))

    for screenshot in screenshots:
        info = inspect_png(screenshot)
        ocr = ocr_png(screenshot, args.language)
        inset_audit = audit_insets(screenshot, args) if args.audit_insets else {"status": "skipped", "reason": "audit_insets_disabled"}
        screen_contract = matching_screen_contract(screenshot, app_contract)
        screenshot_appearance = "dark" if "dark" in screenshot.stem.lower() else "light" if "light" in screenshot.stem.lower() else None
        palette_colors = design_palette_colors(app_contract, screenshot_appearance)
        palette_audit = audit_contract_palette(
            screenshot,
            screen_contract,
            palette_colors,
            tolerance=args.palette_tolerance,
            minimum_ratio=args.palette_minimum_ratio,
        ) if app_contract.get("schema_version") == 5 else {"status": "skipped", "reason": "no_v5_design_contract"}
        text = str(ocr.get("text", ""))
        screen_findings: list[dict[str, Any]] = []

        if info.get("status") != "pass":
            add_finding(
                findings,
                rule_id="DS-IMAGE-UNREADABLE",
                severity=effective_severity("DS-IMAGE-UNREADABLE", contract),
                message=str(info.get("error", "image inspection failed")),
                context={"file": str(screenshot)},
            )
            screen_findings.append(str(info.get("error", "image inspection failed")))
        elif not args.allow_any_size:
            if info.get("width") != args.expected_width or info.get("height") != args.expected_height:
                message = f"invalid dimensions {info.get('width')}x{info.get('height')}"
                add_finding(
                    findings,
                    rule_id="DS-SIZE",
                    severity=effective_severity("DS-SIZE", contract),
                    message=message,
                    context={"file": str(screenshot)},
                )
                screen_findings.append(message)
            if info.get("has_alpha") == "yes":
                message = "PNG has alpha"
                add_finding(
                    findings,
                    rule_id="DS-ALPHA",
                    severity=effective_severity("DS-ALPHA", contract),
                    message=message,
                    context={"file": str(screenshot)},
                )
                screen_findings.append(message)

        ocr_unavailable = not tesseract_available or ocr.get("status") == "skipped"
        for required in required_text:
            if required.lower() not in text.lower():
                severity = effective_severity("DS-REQ-TEXT", contract, ocr_unavailable=ocr_unavailable)
                message = f"required OCR text missing: {required}"
                if ocr_unavailable:
                    message = f"{message} (OCR unavailable; advisory only)"
                add_finding(
                    findings,
                    rule_id="DS-REQ-TEXT",
                    severity=severity,
                    message=message,
                    context={"file": str(screenshot), "required": required, "ocr_unavailable": ocr_unavailable},
                )
                screen_findings.append(message)

        for forbidden in forbidden_text:
            if forbidden.lower() in text.lower():
                message = f"forbidden OCR text present: {forbidden}"
                add_finding(
                    findings,
                    rule_id="DS-PLACEHOLDER",
                    severity=effective_severity("DS-PLACEHOLDER", contract),
                    message=message,
                    context={"file": str(screenshot), "forbidden": forbidden},
                )
                screen_findings.append(message)

        if paywall_required and is_paywall_screenshot(screenshot, paywall_patterns):
            for required in paywall_rule.get("required_text", ["Restore", "Terms", "Privacy"]):
                if required.lower() not in text.lower():
                    severity = effective_severity("DS-PAYWALL-DISCLOSURE", contract, ocr_unavailable=ocr_unavailable)
                    message = f"paywall disclosure missing: {required}"
                    if ocr_unavailable:
                        message = f"{message} (OCR unavailable; advisory only)"
                        severity = "soft"
                    add_finding(
                        findings,
                        rule_id="DS-PAYWALL-DISCLOSURE",
                        severity=severity,
                        message=message,
                        context={"file": str(screenshot), "required": required},
                    )
                    screen_findings.append(message)

        if inset_audit.get("status") == "fail":
            for issue in inset_audit.get("issues", []):
                add_finding(
                    findings,
                    rule_id="DS-INSET",
                    severity=effective_severity("DS-INSET", contract),
                    message=str(issue),
                    context={"file": str(screenshot)},
                )
                screen_findings.append(str(issue))
        elif inset_audit.get("status") == "skipped" and inset_audit.get("reason") == "not_enough_surfaces":
            add_finding(
                findings,
                rule_id="DS-INSET-SKIP",
                severity=effective_severity("DS-INSET-SKIP", contract),
                message="Inset audit skipped: not enough detectable surfaces",
                context={"file": str(screenshot), "surface_count": inset_audit.get("surface_count", 0)},
            )

        if palette_audit.get("status") == "fail":
            message = "dominant screenshot colors are outside the approved design palette"
            add_finding(
                findings,
                rule_id="DS-DESIGN-PALETTE",
                severity=effective_severity("DS-DESIGN-PALETTE", contract),
                message=message,
                context={
                    "file": str(screenshot),
                    "screen": screen_contract.get("id") if screen_contract else None,
                    "undeclared": palette_audit.get("undeclared_dominant_colors", []),
                },
            )
            screen_findings.append(message)

        results.append(
            {
                "file": str(screenshot),
                "image": info,
                "ocr": ocr,
                "insets": inset_audit,
                "contract_screen": screen_contract.get("id") if screen_contract else None,
                "contract_appearance": screenshot_appearance,
                "palette": palette_audit,
                "issues": screen_findings,
            }
        )

    manifest_entries = load_manifest(Path(args.manifest).expanduser().resolve() if args.manifest else None)
    if manifest_entries:
        findings.extend(verify_manifest(screenshots, manifest_entries, contract))

    return results, findings, screenshots


def main() -> int:
    parser = argparse.ArgumentParser(description="Run deterministic DS-enforced UI polish gate without AI vision.")
    parser.add_argument("--screenshots-dir", required=True)
    parser.add_argument("--output-report", required=True)
    parser.add_argument("--app-repo", default=None, help="App repository root for design lint and test execution.")
    parser.add_argument("--design-lint", action="store_true", help="Run bundled SwiftUI design lint against app repo.")
    parser.add_argument("--run-tests", action="store_true", help="Execute configured test commands.")
    parser.add_argument("--test-command", action="append", default=[], help="Repeatable build/test command to execute.")
    parser.add_argument("--profile", default=None, help="Optional YAML profile overriding DS contract severities.")
    parser.add_argument("--manifest", default=None, help="JSON manifest of required screenshot states.")
    parser.add_argument("--strictness", choices=["standard", "strict"], default="standard")
    parser.add_argument("--language", default="eng")
    parser.add_argument("--expected-width", type=int, default=1242)
    parser.add_argument("--expected-height", type=int, default=2688)
    parser.add_argument("--allow-any-size", action="store_true")
    parser.add_argument("--required-text", action="append", default=[])
    parser.add_argument("--forbidden-text", action="append", default=[])
    parser.add_argument("--audit-insets", action="store_true")
    parser.add_argument("--inset-tolerance", type=int, default=10)
    parser.add_argument("--inset-min-surfaces", type=int, default=2)
    parser.add_argument("--inset-min-width-ratio", type=float, default=0.55)
    parser.add_argument("--inset-max-width-ratio", type=float, default=0.96)
    parser.add_argument("--inset-min-height", type=int, default=34)
    parser.add_argument("--inset-sample-step", type=int, default=3)
    parser.add_argument("--inset-edge-sample", type=int, default=18)
    parser.add_argument("--inset-color-distance", type=float, default=18.0)
    parser.add_argument("--inset-max-edge-ratio", type=float, default=0.08)
    parser.add_argument("--palette-tolerance", type=float, default=72.0)
    parser.add_argument("--palette-minimum-ratio", type=float, default=0.04)
    args = parser.parse_args()

    if yaml is None and (args.profile or DEFAULT_CONTRACT.is_file()):
        print("PyYAML is required for DS contract loading. Install with: pip install pyyaml", file=sys.stderr)
        return 2

    profile_path = Path(args.profile).expanduser().resolve() if args.profile else None
    contract = load_contract(profile_path, args.strictness)
    app_repo = Path(args.app_repo).expanduser().resolve() if args.app_repo else None
    app_config = resolve_app_config(app_repo)
    app_contract = resolve_design_contract(app_repo)
    development_mode = resolve_development_mode(app_repo)

    if not args.forbidden_text:
        args.forbidden_text = list(contract.get("rules", {}).get("DS-PLACEHOLDER", {}).get("default_forbidden", ["TODO", "Lorem", "Debug", "Placeholder"]))

    all_findings: list[Finding] = []
    steps: dict[str, Any] = {}

    if app_repo is not None and app_contract.get("schema_version") != 5:
        add_finding(
            all_findings,
            rule_id="DS-DESIGN-CONTRACT",
            severity=effective_severity("DS-DESIGN-CONTRACT", contract),
            message="schema v5 app-specific design contract and selected direction are required for strict UI polish",
            context={"schema_version": app_contract.get("schema_version")},
        )

    if args.design_lint:
        if app_repo is None:
            add_finding(
                all_findings,
                rule_id="DS-LINT-TOKENS",
                severity="hard",
                message="--design-lint requires --app-repo",
            )
            steps["design_lint"] = {"status": "fail", "reason": "missing_app_repo"}
        else:
            lint_step, lint_findings = run_design_lint(app_repo, contract)
            steps["design_lint"] = lint_step
            all_findings.extend(lint_findings)

    if app_repo is not None and app_contract.get("schema_version") == 5:
        generic_step, generic_findings = run_generic_design_evaluation(app_repo, contract)
        steps["generic_design_evaluation"] = generic_step
        all_findings.extend(generic_findings)

    test_commands = list(args.test_command)
    ui_polish = app_config.get("ui_polish", {})
    if not test_commands:
        test_commands = list(ui_polish.get("test_commands", []))

    if args.run_tests:
        if not test_commands:
            add_finding(
                all_findings,
                rule_id="DS-TEST-FAIL",
                severity="hard",
                message="--run-tests enabled but no --test-command or ui_polish.test_commands configured",
            )
            steps["tests"] = {"status": "fail", "reason": "missing_test_commands"}
        else:
            test_steps, test_findings = run_test_commands(app_repo, test_commands, contract)
            steps["tests"] = {"status": "pass" if all(item["status"] == "pass" for item in test_steps) else "fail", "commands": test_steps}
            all_findings.extend(test_findings)

    screenshot_results, screenshot_findings, _ = audit_screenshots(args, contract, app_config, app_contract)
    all_findings.extend(screenshot_findings)
    steps["screenshots"] = {
        "status": "pass" if not any(item.severity == "hard" for item in screenshot_findings) else "fail",
        "count": len(screenshot_results),
        "results": screenshot_results,
    }

    hard_failures, soft_findings, blocked_reasons = classify_findings(all_findings, contract)
    verdict = compute_verdict(hard_failures, blocked_reasons)

    legacy_issues = [f"{item['context'].get('file', 'gate')}: {item['message']}" for item in hard_failures + blocked_reasons]

    report_path = Path(args.output_report).expanduser().resolve()
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "verdict": verdict,
        "strictness": args.strictness,
        "app_repo": str(app_repo) if app_repo else None,
        "app_contract_schema_version": app_contract.get("schema_version") if app_contract else None,
        "development_mode": development_mode,
        "screenshots_dir": str(Path(args.screenshots_dir).expanduser().resolve()),
        "expected_size": "any" if args.allow_any_size else [args.expected_width, args.expected_height],
        "tesseract_available": shutil.which("tesseract") is not None,
        "audit_insets": args.audit_insets,
        "hard_failures": hard_failures,
        "soft_findings": soft_findings,
        "blocked_reasons": blocked_reasons,
        "steps": steps,
        "issues": legacy_issues,
        "results": screenshot_results,
    }
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"SCREENSHOT_STATIC_QA_{verdict}")
    print(f"REPORT={report_path}")
    return exit_code_for_verdict(verdict)


if __name__ == "__main__":
    raise SystemExit(main())
