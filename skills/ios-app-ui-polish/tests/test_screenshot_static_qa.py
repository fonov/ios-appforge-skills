#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw
import yaml


SKILL_ROOT = Path(__file__).resolve().parents[1]
GATE_SCRIPT = SKILL_ROOT / "scripts" / "screenshot_static_qa.py"
FIXTURES = Path(__file__).resolve().parent / "fixtures"


def run_gate(*args: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    command = [sys.executable, str(GATE_SCRIPT), *args]
    merged = os.environ.copy()
    if env:
        merged.update(env)
    return subprocess.run(command, text=True, capture_output=True, env=merged)


def make_fixture_png(
    path: Path,
    *,
    width: int = 1242,
    height: int = 2688,
    mode: str = "RGB",
    draw_surfaces: bool = True,
    text: str = "Continue Settings Restore Terms Privacy",
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    image = Image.new(mode, (width, height), "white" if mode == "RGB" else (255, 255, 255, 255))
    draw = ImageDraw.Draw(image)
    if draw_surfaces:
        draw.rectangle((80, 900, width - 80, 980), fill="#E8EEF5")
        draw.rectangle((80, 1020, width - 80, 1100), fill="#E8EEF5")
    draw.text((120, 760), text, fill="black")
    if mode == "RGBA":
        image.save(path, format="PNG")
    else:
        image.convert("RGB").save(path, format="PNG")


def write_v5_contract(app_repo: Path, *, allow_media_colors: bool = False) -> None:
    contract = {
        "schema_version": 5,
        "monetization": {"paywall_required": False},
        "screens": [
            {
                "id": "settings",
                "route": "settings",
                "accessibility_ids": ["settings.root"],
                "design_acceptance": {
                    "hierarchy": "app-specific settings",
                    "component_roles": ["setting"],
                    "states": ["loaded"],
                    "interactions": ["change_setting"],
                    "navigation_destinations": [],
                    "safe_area": "required",
                    "overflow": "scroll_or_reflow",
                    "visual_evidence": ["light_loaded"],
                    "allow_media_colors": allow_media_colors,
                },
            }
        ],
        "design": {
            "palette": {
                "light": {"background": "#FFFFFF", "surface": "#E8EEF5", "textPrimary": "#000000"},
                "dark": {"background": "#000000", "surface": "#FF00FF", "textPrimary": "#FFFFFF"},
            }
        },
    }
    path = app_repo / "docs" / "app_blueprint_contract.yaml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(contract, sort_keys=False), encoding="utf-8")


class ScreenshotStaticQATests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = Path(tempfile.mkdtemp(prefix="ui-polish-gate-"))

    def tearDown(self) -> None:
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def report_path(self, name: str) -> Path:
        return self.temp_dir / f"{name}.json"

    def screenshots_dir(self, name: str) -> Path:
        return self.temp_dir / name

    def load_report(self, path: Path) -> dict:
        return json.loads(path.read_text(encoding="utf-8"))

    def test_pass_case(self) -> None:
        shots = self.screenshots_dir("pass")
        make_fixture_png(shots / "onboarding_light.png")
        report = self.report_path("pass")
        result = run_gate(
            "--screenshots-dir", str(shots),
            "--output-report", str(report),
            "--required-text", "Continue",
        )
        payload = self.load_report(report)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(payload["verdict"], "PASS")
        self.assertEqual(payload["hard_failures"], [])
        self.assertIn("SCREENSHOT_STATIC_QA_PASS", result.stdout)

    def test_hard_fail_invalid_size_and_placeholder(self) -> None:
        shots = self.screenshots_dir("hard")
        make_fixture_png(shots / "bad.png", width=800, height=600, text="TODO PLACEHOLDER")
        report = self.report_path("hard")
        result = run_gate(
            "--screenshots-dir", str(shots),
            "--output-report", str(report),
            "--required-text", "Continue",
            "--forbidden-text", "TODO",
        )
        payload = self.load_report(report)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(payload["verdict"], "FIX_REQUIRED")
        rule_ids = {item["rule_id"] for item in payload["hard_failures"]}
        self.assertIn("DS-SIZE", rule_ids)
        self.assertTrue({"DS-PLACEHOLDER", "DS-REQ-TEXT"} & rule_ids)

    def test_blocked_missing_screenshots(self) -> None:
        shots = self.screenshots_dir("empty")
        shots.mkdir(parents=True, exist_ok=True)
        report = self.report_path("blocked")
        result = run_gate(
            "--screenshots-dir", str(shots),
            "--output-report", str(report),
        )
        payload = self.load_report(report)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(payload["verdict"], "BLOCKED")
        self.assertTrue(payload["blocked_reasons"])

    def test_soft_only_required_text_when_ocr_unavailable(self) -> None:
        shots = self.screenshots_dir("soft")
        make_fixture_png(shots / "settings_light.png", text="Settings")
        report = self.report_path("soft")
        empty_bin = self.temp_dir / "empty_bin"
        empty_bin.mkdir(parents=True, exist_ok=True)
        result = run_gate(
            "--screenshots-dir", str(shots),
            "--output-report", str(report),
            "--required-text", "Continue",
            env={"PATH": str(empty_bin)},
        )
        payload = self.load_report(report)
        self.assertFalse(payload["tesseract_available"])
        self.assertEqual(result.returncode, 0)
        self.assertEqual(payload["verdict"], "PASS")
        self.assertEqual(payload["hard_failures"], [])
        soft_rule_ids = {item["rule_id"] for item in payload["soft_findings"]}
        self.assertIn("DS-REQ-TEXT", soft_rule_ids)

    def test_soft_inset_skip_without_enough_surfaces(self) -> None:
        shots = self.screenshots_dir("inset-soft")
        make_fixture_png(shots / "plain.png", draw_surfaces=False, text="Plain screen")
        report = self.report_path("inset-soft")
        result = run_gate(
            "--screenshots-dir", str(shots),
            "--output-report", str(report),
            "--audit-insets",
        )
        payload = self.load_report(report)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(payload["verdict"], "PASS")
        soft_rule_ids = {item["rule_id"] for item in payload["soft_findings"]}
        self.assertIn("DS-INSET-SKIP", soft_rule_ids)

    def test_contract_palette_accepts_declared_custom_settings(self) -> None:
        app_repo = self.temp_dir / "app-pass"
        write_v5_contract(app_repo)
        shots = self.screenshots_dir("palette-pass")
        make_fixture_png(shots / "settings_light_loaded.png")
        report = self.report_path("palette-pass")
        result = run_gate(
            "--screenshots-dir", str(shots),
            "--output-report", str(report),
            "--app-repo", str(app_repo),
        )
        payload = self.load_report(report)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(payload["results"][0]["contract_screen"], "settings")
        self.assertEqual(payload["results"][0]["palette"]["status"], "pass")

    def test_contract_palette_rejects_inconsistent_settings(self) -> None:
        app_repo = self.temp_dir / "app-fail"
        write_v5_contract(app_repo)
        shots = self.screenshots_dir("palette-fail")
        path = shots / "settings_light_loaded.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.new("RGB", (1242, 2688), "#00A0FF").save(path)
        report = self.report_path("palette-fail")
        result = run_gate(
            "--screenshots-dir", str(shots),
            "--output-report", str(report),
            "--app-repo", str(app_repo),
        )
        payload = self.load_report(report)
        self.assertEqual(result.returncode, 1)
        self.assertIn("DS-DESIGN-PALETTE", {item["rule_id"] for item in payload["hard_failures"]})

    def test_light_screenshot_cannot_use_dark_only_palette_surface(self) -> None:
        app_repo = self.temp_dir / "appearance-fail"
        write_v5_contract(app_repo)
        shots = self.screenshots_dir("appearance-fail")
        path = shots / "settings_light_loaded.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.new("RGB", (1242, 2688), "#FF00FF").save(path)
        report = self.report_path("appearance-fail")
        result = run_gate(
            "--screenshots-dir", str(shots),
            "--output-report", str(report),
            "--app-repo", str(app_repo),
        )
        payload = self.load_report(report)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(payload["results"][0]["contract_appearance"], "light")
        self.assertIn("DS-DESIGN-PALETTE", {item["rule_id"] for item in payload["hard_failures"]})

    def test_inconsistent_safe_area_insets_remain_blocking(self) -> None:
        shots = self.screenshots_dir("inset-fail")
        path = shots / "settings.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        image = Image.new("RGB", (1242, 2688), "white")
        draw = ImageDraw.Draw(image)
        draw.rectangle((30, 900, 1212, 980), fill="#E8EEF5")
        draw.rectangle((95, 1020, 1147, 1100), fill="#E8EEF5")
        image.save(path)
        report = self.report_path("inset-fail")
        result = run_gate(
            "--screenshots-dir", str(shots),
            "--output-report", str(report),
            "--audit-insets",
        )
        payload = self.load_report(report)
        self.assertEqual(result.returncode, 1)
        self.assertIn("DS-INSET", {item["rule_id"] for item in payload["hard_failures"]})

    def test_app_repo_without_v5_contract_fails(self) -> None:
        app_repo = self.temp_dir / "legacy-app"
        app_repo.mkdir()
        shots = self.screenshots_dir("legacy")
        make_fixture_png(shots / "settings.png")
        report = self.report_path("legacy")
        result = run_gate(
            "--screenshots-dir", str(shots),
            "--output-report", str(report),
            "--app-repo", str(app_repo),
        )
        payload = self.load_report(report)
        self.assertEqual(result.returncode, 1)
        self.assertIn("DS-DESIGN-CONTRACT", {item["rule_id"] for item in payload["hard_failures"]})


if __name__ == "__main__":
    raise SystemExit(unittest.main())
