#!/usr/bin/env python3
"""Repository validation gate for ios-appforge-skills.

Checks:
1. Exact count (27) and valid YAML frontmatter of all skills/*/SKILL.md
2. Generic privacy, PII, secret, hardcoded-path, and decoupling checks
3. Relative Markdown links and intra-skill references/scripts integrity
4. Syntax checks for Python, Bash, and JSON manifests + repo hygiene
"""

from __future__ import annotations

import json
import os
import py_compile
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
EXPECTED_SKILL_COUNT = 27

ALLOWED_EMAIL_DOMAINS = {"example.com", "yourdomain.com", "company.com", "domain.com"}

# Generic patterns checked across skills/**, scripts/** (excluding validate_repo.py), and install.sh
SKILL_AND_SCRIPT_DENYLIST: list[tuple[str, re.Pattern[str]]] = [
    (
        "hardcoded_home_path",
        re.compile(r"(?:/Users/[A-Za-z0-9._-]+|/home/[A-Za-z0-9._-]+|C:\\\\Users\\\\[A-Za-z0-9._-]+)", re.I),
    ),
    (
        "private_tooling_refs",
        re.compile(
            r"(?:appforge_skill_gate_runner|appforge_checklist_runner|fastlane_session_bot|"
            r"check_fastlane_session\.sh|refresh_fastlane_session|reference_app_video_harvester|"
            r"ai_qa_review_compiler|send_completion_telegram|appforge-telegram-delivery|"
            r"ios-appforge-upgrader|backend-telegram-ops|ios-app-prep|"
            r"\.system/imagegen|\{skills\})",
            re.I,
        ),
    ),
]

# Additional rules strictly inside skills/**
SKILLS_ONLY_DENYLIST: list[tuple[str, re.Pattern[str]]] = [
    (
        "private_appforge_cli",
        re.compile(r"\bappforge\s+(?:blueprint|manifest|theme|design|test|autopilot|checklist)\b", re.I),
    ),
    (
        "hardcoded_agent_dir",
        re.compile(r"(?:^|[\s`\"'(\[])(?:~|\$HOME)?/\.(?:codex|gemini|claude|appforge)/"),
    ),
    (
        "hardcoded_apple_team_or_key_id",
        re.compile(
            r"(?:Team ID|DEVELOPMENT_TEAM|KEY_ID)[^\n]{0,25}\b"
            r"(?=[A-Z0-9]{10}\b)(?=[A-Z0-9]*[A-Z])(?=[A-Z0-9]*[0-9])[A-Z0-9]{10}\b"
        ),
    ),
    ("cyrillic_text", re.compile(r"[А-Яа-яЁё]")),
]

# Secrets and key patterns checked across the entire repository
GLOBAL_SECRETS_DENYLIST: list[tuple[str, re.Pattern[str]]] = [
    ("openai_or_api_key", re.compile(r"\bsk-[A-Za-z0-9]{20,}\b")),
    ("github_pat", re.compile(r"\b(?:ghp|gho|ghu|ghs)_[A-Za-z0-9]{20,}\b")),
    ("aws_access_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("private_key_block", re.compile(r"BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY")),
    ("telegram_bot_token", re.compile(r"\b\d{8,10}:[A-Za-z0-9_-]{30,}\b")),
    ("apple_p8_key_filename", re.compile(r"AuthKey_[A-Z0-9]{10}\.p8|(?:iap|apns)_[A-Z0-9]{10}\.p8")),
]

PHONE_RE = re.compile(r"\+\d[\d\s\-]{7,}\d")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})")
MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
BACKTICK_PATH_RE = re.compile(r"`((?:references|scripts)/[A-Za-z0-9_.\-/]+)`")


def parse_frontmatter(text: str) -> tuple[dict[str, str], list[str]]:
    errors: list[str] = []
    if not text.startswith("---\n"):
        return {}, ["Missing YAML frontmatter opening '---'"]
    end_idx = text.find("\n---\n", 4)
    if end_idx == -1:
        return {}, ["Missing YAML frontmatter closing '---'"]
    block = text[4:end_idx]
    data: dict[str, str] = {}
    lines = block.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if not m:
            i += 1
            continue
        key, val = m.group(1), m.group(2).strip()
        if val in (">", "|", ">-", "|-"):
            folded: list[str] = []
            i += 1
            while i < len(lines) and (lines[i].startswith("  ") or not lines[i].strip()):
                folded.append(lines[i].strip())
                i += 1
            data[key] = " ".join(p for p in folded if p)
            continue
        if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
            val = val[1:-1]
        data[key] = val
        i += 1
    return data, errors


def check_hygiene() -> list[str]:
    errors: list[str] = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        if ".git" in Path(dirpath).parts:
            continue
        if "__pycache__" in dirnames:
            errors.append(f"Hygiene: __pycache__ directory present at {Path(dirpath) / '__pycache__'}")
        for fn in filenames:
            if fn == ".DS_Store" or fn.endswith(".pyc"):
                errors.append(f"Hygiene: disallowed artifact {Path(dirpath) / fn}")
    return errors


def check_skills_structure_and_links() -> tuple[int, list[str]]:
    errors: list[str] = []
    if not SKILLS_DIR.is_dir():
        return 0, ["Missing skills/ directory"]

    skill_dirs = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir())
    if len(skill_dirs) != EXPECTED_SKILL_COUNT:
        errors.append(f"Expected {EXPECTED_SKILL_COUNT} skill directories, found {len(skill_dirs)}")

    for sdir in skill_dirs:
        skill_md = sdir / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"{sdir.name}: missing SKILL.md")
            continue
        content = skill_md.read_text(encoding="utf-8")
        fm, fm_errs = parse_frontmatter(content)
        for err in fm_errs:
            errors.append(f"{sdir.name}/SKILL.md: {err}")
        if fm.get("name") != sdir.name:
            errors.append(f"{sdir.name}/SKILL.md: frontmatter name={fm.get('name')!r} != {sdir.name!r}")
        desc = fm.get("description", "").strip()
        if not desc:
            errors.append(f"{sdir.name}/SKILL.md: empty frontmatter description")
        elif len(desc) > 1024:
            errors.append(f"{sdir.name}/SKILL.md: description exceeds 1024 chars ({len(desc)})")

        for link in MD_LINK_RE.findall(content):
            link_clean = link.split("#", 1)[0].strip()
            if not link_clean or link_clean.startswith(("http://", "https://", "mailto:", "#")):
                continue
            if any(ch in link_clean for ch in ("<", ">", "*", "$", "{")):
                continue
            if not (sdir / link_clean).exists():
                errors.append(f"{sdir.name}/SKILL.md: broken relative link ({link_clean})")

        for lineno, line in enumerate(content.splitlines(), 1):
            for m in BACKTICK_PATH_RE.finditer(line):
                rel_p = m.group(1)
                if any(ch in rel_p for ch in ("<", ">", "*", "$", "{")):
                    continue
                prefix = line[: m.start()]
                if re.search(r"`[a-z0-9-]+`\s*\(\s*$", prefix):
                    continue
                if not (sdir / rel_p).exists():
                    errors.append(f"{sdir.name}/SKILL.md:{lineno}: missing referenced file `{rel_p}`")

    return len(skill_dirs), errors


def check_denylist() -> list[str]:
    errors: list[str] = []
    self_path = Path(__file__).resolve()

    for dirpath, _, filenames in os.walk(ROOT):
        p_dir = Path(dirpath)
        if ".git" in p_dir.parts or ".idea" in p_dir.parts:
            continue
        for fn in sorted(filenames):
            fp = p_dir / fn
            if fp.resolve() == self_path:
                continue
            if fp.suffix in {".png", ".jpg", ".jpeg", ".webp", ".gif", ".ico", ".mp4", ".mov"}:
                continue
            try:
                text = fp.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue

            rel = fp.relative_to(ROOT)
            rel_str = rel.as_posix()
            in_skills = rel_str.startswith("skills/")
            in_strict_code = in_skills or rel_str.startswith("scripts/") or rel_str == "install.sh"

            for lineno, line in enumerate(text.splitlines(), 1):
                for label, rx in GLOBAL_SECRETS_DENYLIST:
                    if rx.search(line):
                        errors.append(f"{rel_str}:{lineno}: matched global secret/ID rule [{label}]")

                if in_strict_code:
                    for label, rx in SKILL_AND_SCRIPT_DENYLIST:
                        if rx.search(line):
                            errors.append(f"{rel_str}:{lineno}: matched denylist [{label}]")

                if in_skills:
                    for label, rx in SKILLS_ONLY_DENYLIST:
                        if rx.search(line):
                            errors.append(f"{rel_str}:{lineno}: matched skills-only denylist [{label}]")

                    for pm in PHONE_RE.finditer(line):
                        num = pm.group(0)
                        compact = re.sub(r"[\s\-]", "", num)
                        if not compact.startswith("+1555"):
                            errors.append(f"{rel_str}:{lineno}: disallowed real phone number pattern ({num})")

                    for em in EMAIL_RE.finditer(line):
                        domain = em.group(1).lower()
                        if domain not in ALLOWED_EMAIL_DOMAINS:
                            errors.append(f"{rel_str}:{lineno}: disallowed email domain ({domain})")

    return errors


def check_syntax() -> list[str]:
    errors: list[str] = []

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        for py_file in sorted(ROOT.rglob("*.py")):
            if ".git" in py_file.parts:
                continue
            cfile = tmp_path / f"{py_file.stem}.pyc"
            try:
                py_compile.compile(str(py_file), cfile=str(cfile), doraise=True)
            except py_compile.PyCompileError as exc:
                errors.append(f"Python syntax error in {py_file.relative_to(ROOT)}: {exc}")

    for sh_file in sorted(ROOT.rglob("*.sh")):
        if ".git" in sh_file.parts:
            continue
        res = subprocess.run(["bash", "-n", str(sh_file)], capture_output=True, text=True)
        if res.returncode != 0:
            errors.append(f"Bash syntax error in {sh_file.relative_to(ROOT)}: {res.stderr.strip()}")

    for json_file in sorted((ROOT / ".claude-plugin").glob("*.json")):
        try:
            json.loads(json_file.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"JSON error in {json_file.relative_to(ROOT)}: {exc}")

    readme = ROOT / "README.md"
    if readme.is_file():
        readme_text = readme.read_text(encoding="utf-8")
        for link in MD_LINK_RE.findall(readme_text):
            clean = link.split("#", 1)[0].strip()
            if not clean or clean.startswith(("http://", "https://", "mailto:", "#")):
                continue
            if not (ROOT / clean).exists():
                errors.append(f"README.md: broken relative link ({clean})")

    return errors


def main() -> int:
    errors: list[str] = []
    errors.extend(check_hygiene())
    skill_count, skill_errors = check_skills_structure_and_links()
    errors.extend(skill_errors)
    errors.extend(check_denylist())
    errors.extend(check_syntax())

    if errors:
        print(f"FAIL — {len(errors)} validation error(s):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(
        f"PASS — {skill_count} skills validated, 0 privacy leaks, "
        "0 broken links, 0 syntax errors."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
