#!/usr/bin/env python3
"""
Mobile Forge Loop — Zero-pollution git worktree + Side-by-Side iOS Simulator manager.

Subcommands:
  create            Create isolated sparse git worktree under $FORGE_WORKTREES_ROOT/<repo>/<slug> (default: ~/Projects/.worktrees/<repo>/<slug>)
  build-install     Build Debug simulator app in worktree, stamp bundle/icon, install side-by-side
  stamp-and-install Stamp an existing .app copy and install side-by-side on Simulator
  lean              Apply sparse-checkout exclusions and optionally prune build caches in an existing worktree
  list              List active worktrees and their Simulator install status
  promote           Merge approved worktree branch into main, uninstall worktree app, clean up
  discard           Uninstall worktree app, remove worktree directory, delete branch
"""

from __future__ import annotations

import argparse
import fcntl
import glob
import hashlib
import json
import os
import plistlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

WORKTREES_ROOT = Path(os.environ.get("FORGE_WORKTREES_ROOT", str(Path.home() / "Projects" / ".worktrees")))
SCRIPT_DIR = Path(__file__).resolve().parent
BADGE_SWIFT = SCRIPT_DIR / "badge_appicon.swift"

SPARSE_EXCLUDES = [
    "!/fastlane/screenshots/",
    "!/fastlane/screenshots-*/",
    "!/fastlane/previews/",
    "!/fastlane/app-previews/",
    "!/fastlane/creative-assets/",
    "!/fastlane/custom-product-pages/",
    "!/fastlane/in-app-events/",
    "!/fastlane/retention/",
    "!/assets/",
    "!/reports/",
    "!/.appforge/",
    "!/Design/",
    "!/site/",
    "!/qa_reviews/",
]

LEAN_SIM_SUBDIRS_TO_PRUNE = [
    "Build",
    "Index.noindex",
    "CompilationCache.noindex",
    "ModuleCache.noindex",
    "SDKExplicitPrecompiledModules",
    "SDKStatCaches.noindex",
    "Logs",
]

DEFAULT_PALETTE = [
    "#FF5638",  # Forge Orange
    "#0A84FF",  # Apple Blue
    "#BF5AF2",  # Electric Purple
    "#30D158",  # Emerald Green
    "#FF9F0A",  # Amber Gold
    "#64D2FF",  # Cyan Sky
    "#FF375F",  # Magenta Punch
    "#5E5CE6",  # Indigo
]

LOCAL_FILES_TO_COPY = [
    "Config/Secrets.xcconfig",
    "Tuist/DevelopmentTeam",
    ".env",
    "Backend/.env",
]

ANDROID_SPARSE_EXCLUDES = [
    "!/fastlane/metadata/",
    "!/fastlane/screenshots/",
    "!/fastlane/previews/",
    "!/Design/",
    "!/automation/",
    "!/assets/",
    "!/reports/",
]

ANDROID_LOCAL_FILES_TO_COPY = [
    "app/google-services.json",
    "local.properties",
    "keystore/keystore.properties",
    "keystore/upload-keystore.jks",
    ".env",
]


def detect_platform(path: Path) -> str:
    if (path / "app/build.gradle.kts").is_file() or (path / "app/build.gradle").is_file():
        return "android"
    return "ios"


def detect_default_branch(repo: Path) -> str:
    for candidate in ("master", "main"):
        chk = run(["git", "-C", str(repo), "show-ref", "--verify", "--quiet", f"refs/heads/{candidate}"], check=False)
        if chk.returncode == 0:
            return candidate
    head = run(["git", "-C", str(repo), "rev-parse", "--abbrev-ref", "HEAD"], check=False).stdout.strip()
    return head or "main"


def gradle_worktree_slug(slug: str) -> str:
    return re.sub(r"[^a-z0-9]", "", slug.lower()) or "wt"


def list_adb_devices() -> list[tuple[str, str]]:
    proc = run(["adb", "devices", "-l"], check=False)
    if proc.returncode != 0:
        return []
    out: list[tuple[str, str]] = []
    for line in proc.stdout.splitlines()[1:]:
        parts = line.split()
        if len(parts) >= 2 and parts[1] == "device":
            out.append((parts[0], line))
    return out


def resolve_android_target(explicit_serial: str | None = None) -> str:
    devices = list_adb_devices()
    online_serials = {s for s, _ in devices}
    if explicit_serial:
        if explicit_serial not in online_serials:
            raise SystemExit(f"Android device '{explicit_serial}' is not online in adb devices.")
        return explicit_serial
    emus = [(s, desc) for s, desc in devices if s.startswith("emulator-")]
    if not emus:
        raise SystemExit(
            "No booted Android emulator (emulator-*) found. Boot Pixel_9_API_34 or pass --serial explicitly."
        )
    emus.sort(key=lambda item: (0 if "Pixel_9" in item[1] or "sdk_gphone" in item[1] else 1, item[0]))
    return emus[0][0]


def list_installed_android_packages(serial: str) -> set[str]:
    proc = run(["adb", "-s", serial, "shell", "pm", "list", "packages"], check=False)
    if proc.returncode != 0:
        return set()
    pkgs: set[str] = set()
    for line in proc.stdout.splitlines():
        if line.startswith("package:"):
            pkgs.add(line.removeprefix("package:").strip())
    return pkgs


def stamp_android_webp_icons(worktree: Path, badge_text: str, hex_color: str) -> Path:
    from PIL import Image, ImageDraw, ImageFont

    res_out = worktree / "app/build/generated/worktreeRes"
    targets = [
        ("drawable-nodpi/ic_launcher_foreground.webp", (432, 432)),
        ("mipmap-xxxhdpi/ic_launcher.webp", (192, 192)),
        ("mipmap-xxxhdpi/ic_launcher_round.webp", (192, 192)),
    ]
    rgba_accent = tuple(int(hex_color.lstrip("#")[i : i + 2], 16) for i in (0, 2, 4)) + (245,)
    for rel, fallback_sz in targets:
        src = worktree / "app/src/main/res" / rel
        if not src.is_file():
            continue
        dst = res_out / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(src) as im:
            img = im.convert("RGBA")
        w, h = img.size if img.size[0] > 0 else fallback_sz
        overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        is_adaptive_fg = "foreground" in rel
        ribbon_y0 = int(h * (0.64 if is_adaptive_fg else 0.72))
        ribbon_y1 = int(h * (0.82 if is_adaptive_fg else 1.00))
        draw.rectangle([0, ribbon_y0, w, ribbon_y1], fill=rgba_accent)
        if not is_adaptive_fg:
            bw = max(2, int(w * 0.04))
            draw.rectangle([bw // 2, bw // 2, w - 1 - bw // 2, h - 1 - bw // 2], outline=rgba_accent, width=bw)
        font_size = max(12, int((ribbon_y1 - ribbon_y0) * 0.55))
        try:
            font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", font_size)
        except Exception:
            font = ImageFont.load_default()
        label = badge_text.upper()[:10]
        bbox = draw.textbbox((0, 0), label, font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        tx = (w - tw) / 2
        ty = ribbon_y0 + ((ribbon_y1 - ribbon_y0) - th) / 2 - bbox[1]
        draw.text((tx, ty), label, font=font, fill=(255, 255, 255, 255))
        out_img = Image.alpha_composite(img, overlay)
        out_img.save(dst, format="WEBP", quality=92, method=4)
    return res_out


def run(
    cmd: list[str],
    cwd: Path | None = None,
    check: bool = True,
    capture: bool = True,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        text=True,
        capture_output=capture,
        check=check,
    )


def sanitize_slug(raw: str) -> str:
    slug = re.sub(r"[^a-z0-9-]+", "-", raw.strip().lower()).strip("-")
    if not slug:
        raise SystemExit(f"Invalid empty slug from: {raw!r}")
    return slug


def default_color_for_slug(slug: str) -> str:
    digest = hashlib.sha256(slug.encode("utf-8")).digest()
    return DEFAULT_PALETTE[digest[0] % len(DEFAULT_PALETTE)]


def default_label_for_slug(slug: str) -> str:
    compact = "".join(part.capitalize() for part in slug.split("-") if part)
    return f"⚡{compact[:9]}" if compact else f"⚡{slug[:9]}"


def default_badge_for_slug(slug: str) -> str:
    return slug.replace("-", " ").upper()[:10]


def _booted_ios_simulators() -> list[tuple[int, str, str]]:
    proc = run(["xcrun", "simctl", "list", "devices", "booted", "-j"])
    data = json.loads(proc.stdout)
    devices_map = data.get("devices", {})
    candidates: list[tuple[int, str, str]] = []
    for runtime, devices in devices_map.items():
        if "iOS" not in runtime:
            continue
        for dev in devices:
            if dev.get("state") == "Booted" and dev.get("isAvailable", True):
                name = dev.get("name", "")
                udid = dev.get("udid", "")
                score = 0 if ("iPhone" in name and "Duo" not in name) else 1
                candidates.append((score, name, udid))
    candidates.sort(key=lambda item: (item[0], item[1], item[2]))
    return candidates


def resolve_booted_simulators(explicit_udid: str | None = None) -> list[tuple[str, str]]:
    booted = _booted_ios_simulators()
    names_by_udid = {udid: name for _, name, udid in booted}
    target = (explicit_udid or os.environ.get("IOS_SIMULATOR_UDID", "")).strip()
    if target:
        return [(target, names_by_udid.get(target, target))]
    if not booted:
        raise SystemExit(
            "No booted iOS Simulator found. Boot one in Simulator or pass --udid."
        )
    return [(udid, name) for _, name, udid in booted]


def resolve_booted_simulator(explicit_udid: str | None = None) -> str:
    return resolve_booted_simulators(explicit_udid)[0][0]


def list_installed_apps(udid: str) -> dict[str, dict[str, Any]]:
    proc = run(["xcrun", "simctl", "listapps", udid], check=False)
    if proc.returncode != 0 or not proc.stdout.strip():
        return {}
    try:
        # simctl listapps outputs OpenStep plist; plutil converts cleanly to JSON
        conv = subprocess.run(
            ["plutil", "-convert", "json", "-o", "-", "-"],
            input=proc.stdout,
            text=True,
            capture_output=True,
            check=True,
        )
        return json.loads(conv.stdout)
    except Exception:
        return {}


def parse_worktree_list(repo: Path) -> list[dict[str, str]]:
    proc = run(["git", "-C", str(repo), "worktree", "list", "--porcelain"])
    entries: list[dict[str, str]] = []
    current: dict[str, str] = {}
    for line in proc.stdout.splitlines():
        if not line.strip():
            if current:
                entries.append(current)
                current = {}
            continue
        if line.startswith("worktree "):
            current["path"] = line[len("worktree ") :].strip()
        elif line.startswith("HEAD "):
            current["head"] = line[len("HEAD ") :].strip()
        elif line.startswith("branch "):
            ref = line[len("branch ") :].strip()
            current["branch_ref"] = ref
            current["branch"] = ref.removeprefix("refs/heads/")
        elif line == "detached":
            current["branch"] = "(detached)"
    if current:
        entries.append(current)
    return entries


def find_assets_xcassets(worktree: Path) -> Path:
    preferred = worktree / "Sources/Resources/Assets.xcassets"
    if (preferred / "AppIcon.appiconset").is_dir():
        return preferred
    for match in worktree.rglob("AppIcon.appiconset"):
        if "build/" in str(match) or "Derived/" in str(match) or ".worktrees/" in str(match):
            continue
        return match.parent
    raise SystemExit(f"Could not find AppIcon.appiconset inside {worktree}")


def detect_base_bundle_id(repo: Path) -> str:
    if detect_platform(repo) == "android":
        for grad_name in ("app/build.gradle.kts", "app/build.gradle"):
            gp = repo / grad_name
            if gp.is_file():
                txt = gp.read_text(encoding="utf-8", errors="ignore")
                m = re.search(r'applicationId\s*(?:=|\s)\s*"([^"]+)"', txt)
                if m:
                    return m.group(1)
    project_swift = repo / "Project.swift"
    if project_swift.is_file():
        txt = project_swift.read_text(encoding="utf-8", errors="ignore")
        m = re.search(r'let\s+bundleId\s*=\s*"([^"]+)"', txt)
        if m:
            return m.group(1)
    xcconfig = repo / "Config/Base.xcconfig"
    if xcconfig.is_file():
        txt = xcconfig.read_text(encoding="utf-8", errors="ignore")
        m = re.search(r"PRODUCT_BUNDLE_IDENTIFIER\s*=\s*(\S+)", txt)
        if m:
            return m.group(1)
    # Fallback: read from built product if present
    for plist_path in (repo / "build").rglob("*.app/Info.plist"):
        if "WorktreeStamped" in str(plist_path):
            continue
        with plist_path.open("rb") as fh:
            data = plistlib.load(fh)
        bid = data.get("CFBundleIdentifier")
        if bid and ".wt." not in bid:
            return bid
    raise SystemExit(f"Unable to detect base bundle ID from {repo}")


def clone_apfs_tree(src: Path, dst: Path) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    # Try macOS APFS copy-on-write clonefile first; fall back to standard cp -R across volumes
    proc = subprocess.run(["cp", "-cR", str(src), str(dst)], text=True, capture_output=True)
    if proc.returncode != 0:
        shutil.rmtree(dst, ignore_errors=True)
        run(["cp", "-R", str(src), str(dst)])


def resolve_repo_from_worktree(worktree: Path) -> Path:
    proc = run(["git", "-C", str(worktree), "rev-parse", "--git-common-dir"], check=False)
    raw = proc.stdout.strip()
    if proc.returncode == 0 and raw:
        common = Path(raw)
        if not common.is_absolute():
            common = (worktree / common).resolve()
        else:
            common = common.resolve()
        if common.name == ".git":
            return common.parent
    return worktree.resolve()


def resolve_worktree_git_dir(worktree: Path) -> Path:
    raw = run(["git", "-C", str(worktree), "rev-parse", "--git-dir"]).stdout.strip()
    p = Path(raw)
    return p.resolve() if p.is_absolute() else (worktree / p).resolve()


def prune_empty_excluded_dirs(wt_path: Path, excludes: list[str] | None = None) -> list[str]:
    removed: list[str] = []
    for excl in (excludes or SPARSE_EXCLUDES):
        rel = excl.lstrip("!").strip("/")
        target = wt_path / rel
        if not target.is_dir():
            continue
        has_real_files = False
        for root, _, files in os.walk(target):
            for fname in files:
                if fname != ".DS_Store":
                    has_real_files = True
                    break
            if has_real_files:
                break
        if not has_real_files:
            shutil.rmtree(target, ignore_errors=True)
            removed.append(rel)
    return removed


def configure_worktree_sparse_checkout(
    repo: Path, wt_path: Path, reapply: bool = False
) -> dict[str, Any]:
    excludes = ANDROID_SPARSE_EXCLUDES if detect_platform(repo) == "android" else SPARSE_EXCLUDES
    run(["git", "-C", str(repo), "config", "extensions.worktreeConfig", "true"])
    wt_git_dir = resolve_worktree_git_dir(wt_path)
    info_dir = wt_git_dir / "info"
    info_dir.mkdir(parents=True, exist_ok=True)
    sparse_file = info_dir / "sparse-checkout"
    sparse_file.write_text("/*\n" + "\n".join(excludes) + "\n", encoding="utf-8")

    # Write per-worktree config (config.worktree via git config --worktree)
    run(["git", "-C", str(wt_path), "config", "--worktree", "core.sparseCheckout", "true"])
    run(["git", "-C", str(wt_path), "config", "--worktree", "core.sparseCheckoutCone", "false"])

    pruned_dirs: list[str] = []
    if reapply:
        run(["git", "-C", str(wt_path), "sparse-checkout", "reapply"], capture=False)
        pruned_dirs = prune_empty_excluded_dirs(wt_path, excludes=excludes)

    return {
        "sparse_checkout_file": str(sparse_file),
        "excludes": excludes,
        "pruned_empty_dirs": pruned_dirs,
    }


def snapshot_xcode_derived_data() -> set[str]:
    dd_root = Path.home() / "Library/Developer/Xcode/DerivedData"
    if not dd_root.is_dir():
        return set()
    return {p.name for p in dd_root.iterdir() if p.is_dir()}


def cleanup_xcode_derived_data_for_worktree(
    wt_path: Path, before_names: set[str] | None = None
) -> list[str]:
    dd_root = Path.home() / "Library/Developer/Xcode/DerivedData"
    if not dd_root.is_dir():
        return []
    wt_str = str(wt_path.resolve())
    removed: list[str] = []
    for entry in dd_root.iterdir():
        if not entry.is_dir():
            continue
        info_plist = entry / "info.plist"
        matches_wt = False
        belongs_elsewhere = False
        if info_plist.is_file():
            try:
                with info_plist.open("rb") as fh:
                    info = plistlib.load(fh)
                ws_path = str(info.get("WorkspacePath", ""))
                wt_prefix = wt_str.rstrip("/") + "/"
                if ws_path == wt_str or ws_path.startswith(wt_prefix):
                    matches_wt = True
                elif ws_path:
                    belongs_elsewhere = True
            except Exception:
                pass
        if matches_wt:
            shutil.rmtree(entry, ignore_errors=True)
            removed.append(entry.name)
        elif (
            not belongs_elsewhere
            and before_names is not None
            and entry.name not in before_names
        ):
            shutil.rmtree(entry, ignore_errors=True)
            removed.append(entry.name)
    return removed


def ensure_xcode_project(
    repo: Path, wt_path: Path, regen_project: bool = False
) -> dict[str, Any]:
    if not regen_project:
        cloned_items: list[str] = []
        repo_projects = sorted(repo.glob("*.xcodeproj"))
        repo_workspaces = [
            p for p in sorted(repo.glob("*.xcworkspace")) if p.name != "project.xcworkspace"
        ]
        if repo_projects or repo_workspaces:
            for src in repo_projects + repo_workspaces:
                dst = wt_path / src.name
                if not dst.exists():
                    clone_apfs_tree(src, dst)
                    cloned_items.append(src.name)
            repo_derived = repo / "Derived"
            dst_derived = wt_path / "Derived"
            if repo_derived.is_dir() and not dst_derived.exists():
                clone_apfs_tree(repo_derived, dst_derived)
                cloned_items.append("Derived")
            has_proj = any(wt_path.glob("*.xcodeproj")) or any(
                p for p in wt_path.glob("*.xcworkspace") if p.name != "project.xcworkspace"
            )
            if has_proj:
                return {
                    "mode": "apfs_clone",
                    "cloned_items": cloned_items,
                    "cleaned_derived_data": [],
                }

    before_dd = snapshot_xcode_derived_data()
    generated_with = None
    if (wt_path / "Project.swift").is_file():
        for ws in wt_path.glob("*.xcworkspace"):
            resolved_link = ws / "xcshareddata/swiftpm/Package.resolved"
            if resolved_link.is_symlink() or resolved_link.exists():
                resolved_link.unlink(missing_ok=True)
        print(f"Running `tuist generate --no-open` in {wt_path}...")
        run(["tuist", "generate", "--no-open"], cwd=wt_path, capture=False)
        generated_with = "tuist"
    elif (wt_path / "project.yml").is_file():
        print(f"Running `xcodegen generate` in {wt_path}...")
        run(["xcodegen", "generate"], cwd=wt_path, capture=False)
        generated_with = "xcodegen"
    cleaned_dd = cleanup_xcode_derived_data_for_worktree(wt_path, before_names=before_dd)
    return {
        "mode": generated_with or "none",
        "cloned_items": [],
        "cleaned_derived_data": cleaned_dd,
    }


def prune_build_artifacts(worktree: Path, repo: Path | None = None) -> list[str]:
    pruned: list[str] = []
    derived_data = worktree / "build/SimDerivedData"
    subdirs = list(LEAN_SIM_SUBDIRS_TO_PRUNE)
    resolved_repo = repo or resolve_repo_from_worktree(worktree)
    if (resolved_repo / "build/SimDerivedData/SourcePackages").is_dir():
        subdirs.append("SourcePackages")
    for sub in subdirs:
        target = derived_data / sub
        if target.exists():
            shutil.rmtree(target, ignore_errors=True)
            pruned.append(f"build/SimDerivedData/{sub}")
    if derived_data.is_dir() and not any(
        p.name != "info.plist" for p in derived_data.iterdir()
    ):
        shutil.rmtree(derived_data, ignore_errors=True)
        pruned.append("build/SimDerivedData")
    stamped_dir = worktree / "build/WorktreeStamped"
    if stamped_dir.exists():
        shutil.rmtree(stamped_dir, ignore_errors=True)
        pruned.append("build/WorktreeStamped")
    build_dir = worktree / "build"
    if build_dir.is_dir() and not any(build_dir.iterdir()):
        shutil.rmtree(build_dir, ignore_errors=True)
    pruned.extend(
        f"XcodeDerivedData/{name}"
        for name in cleanup_xcode_derived_data_for_worktree(worktree)
    )
    return pruned


class BuildSlotLock:
    """Limits concurrent xcodebuild invocations to 3 slots without colliding."""

    def __init__(self, max_slots: int = 3) -> None:
        self.max_slots = max_slots
        self.fd: int | None = None
        self.slot: int | None = None

    def __enter__(self) -> int:
        while True:
            for idx in range(self.max_slots):
                lock_path = Path(f"/tmp/forge_xcodebuild_slot_{idx}.lock")
                fd = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o666)
                try:
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    os.ftruncate(fd, 0)
                    os.write(fd, f"{os.getpid()}\n".encode())
                    self.fd = fd
                    self.slot = idx
                    return idx
                except BlockingIOError:
                    os.close(fd)
            time.sleep(1.5)

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        if self.fd is not None:
            try:
                fcntl.flock(self.fd, fcntl.LOCK_UN)
            finally:
                os.close(self.fd)
                self.fd = None


class SimctlLock:
    """Serializes xcrun simctl install/spawn calls across parallel subagents."""

    def __init__(self) -> None:
        self.fd: int | None = None

    def __enter__(self) -> None:
        lock_path = Path("/tmp/forge_simctl.lock")
        self.fd = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o666)
        fcntl.flock(self.fd, fcntl.LOCK_EX)

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        if self.fd is not None:
            try:
                fcntl.flock(self.fd, fcntl.LOCK_UN)
            finally:
                os.close(self.fd)
                self.fd = None


def cmd_create(args: argparse.Namespace) -> None:
    repo = Path(args.repo).resolve()
    slug = sanitize_slug(args.slug)
    branch_prefix = args.branch_prefix.strip("/")
    branch = f"{branch_prefix}/{slug}"
    wt_path = WORKTREES_ROOT / repo.name / slug
    wt_path.parent.mkdir(parents=True, exist_ok=True)

    existing = parse_worktree_list(repo)
    matching_wt = next((w for w in existing if Path(w["path"]).resolve() == wt_path.resolve()), None)
    sparse_info: dict[str, Any] | None = None

    if matching_wt:
        print(f"Worktree already exists at {wt_path} (branch: {matching_wt.get('branch', '?')})")
        if not args.full_checkout:
            sparse_info = configure_worktree_sparse_checkout(repo, wt_path, reapply=True)
    else:
        if wt_path.exists():
            raise SystemExit(
                f"Directory {wt_path} exists on disk but is not registered in `git worktree list`. Clean it manually."
            )
        # Check whether branch already exists locally
        br_check = run(["git", "-C", str(repo), "show-ref", "--verify", "--quiet", f"refs/heads/{branch}"], check=False)
        add_cmd = ["git", "-C", str(repo), "worktree", "add"]
        if not args.full_checkout:
            add_cmd.append("--no-checkout")
        if br_check.returncode == 0:
            add_cmd.extend([str(wt_path), branch])
        else:
            add_cmd.extend(["-b", branch, str(wt_path), args.base])
        run(add_cmd, capture=False)

        if not args.full_checkout:
            sparse_info = configure_worktree_sparse_checkout(repo, wt_path, reapply=False)
            run(["git", "-C", str(wt_path), "read-tree", "-mu", "HEAD"], capture=False)

    platform = detect_platform(repo)
    # Copy gitignored local secrets / signing files
    copied_files: list[str] = []
    copy_list = ANDROID_LOCAL_FILES_TO_COPY if platform == "android" else LOCAL_FILES_TO_COPY
    for rel in copy_list:
        src = repo / rel
        dst = wt_path / rel
        if src.is_file():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            copied_files.append(rel)
    if platform == "android":
        for ks in glob.glob(str(repo / "keystore/*")):
            src = Path(ks)
            if src.is_file():
                dst = wt_path / "keystore" / src.name
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
                rel = f"keystore/{src.name}"
                if rel not in copied_files:
                    copied_files.append(rel)
        summary = {
            "platform": "android",
            "repo": str(repo),
            "worktree_path": str(wt_path),
            "slug": slug,
            "branch": branch,
            "sparse_checkout": sparse_info,
            "copied_local_files": copied_files,
        }
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        return

    for local_cfg in glob.glob(str(repo / "Config/*.local.xcconfig")):
        src = Path(local_cfg)
        dst = wt_path / "Config" / src.name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        copied_files.append(f"Config/{src.name}")

    # APFS copy-on-write clone SourcePackages for instant SwiftPM resolution
    src_spm = repo / "build/SimDerivedData/SourcePackages"
    dst_spm = wt_path / "build/SimDerivedData/SourcePackages"
    cloned_spm = False
    if src_spm.is_dir() and not dst_spm.exists():
        clone_apfs_tree(src_spm, dst_spm)
        cloned_spm = True

    # Clone existing .xcodeproj/.xcworkspace/Derived via APFS CoW by default; run tuist only on --regen-project
    proj_info = ensure_xcode_project(repo, wt_path, regen_project=args.regen_project)

    summary = {
        "platform": "ios",
        "repo": str(repo),
        "worktree_path": str(wt_path),
        "slug": slug,
        "branch": branch,
        "sparse_checkout": sparse_info,
        "copied_local_files": copied_files,
        "cloned_source_packages": cloned_spm,
        "xcode_project": proj_info,
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))


def rewrite_url_schemes(plist_data: dict[str, Any], orig_bundle_id: str, slug: str) -> None:
    url_types = plist_data.get("CFBundleURLTypes")
    if not isinstance(url_types, list):
        return
    base_short = orig_bundle_id.split(".")[-2] if orig_bundle_id.endswith(".app") else orig_bundle_id.split(".")[-1]
    for entry in url_types:
        if not isinstance(entry, dict):
            continue
        schemes = entry.get("CFBundleURLSchemes")
        if not isinstance(schemes, list):
            continue
        new_schemes: list[str] = []
        for s in schemes:
            if not isinstance(s, str):
                new_schemes.append(s)
                continue
            # Rewrite custom app deeplink scheme (e.g. "myapp") so worktrees never steal main deeplinks,
            # while leaving third-party SDK schemes (like TikTok client key) untouched.
            if s.lower() == base_short.lower() or entry.get("CFBundleURLName", "").endswith(".deeplink"):
                new_schemes.append(f"{s}-wt-{slug}")
            else:
                new_schemes.append(s)
        entry["CFBundleURLSchemes"] = new_schemes
        if isinstance(entry.get("CFBundleURLName"), str) and entry["CFBundleURLName"].startswith(orig_bundle_id.rsplit(".", 1)[0]):
            entry["CFBundleURLName"] = f"{entry['CFBundleURLName']}.wt.{slug}"


def codesign_adhoc(target: Path, identifier: str | None = None) -> None:
    cmd = ["codesign", "--force", "--sign", "-", "--timestamp=none"]
    if identifier:
        cmd.extend(["--identifier", identifier])
    cmd.append(str(target))
    run(cmd, capture=True)


def detect_whats_new_seed(worktree: Path, fallback_version: str) -> tuple[str, str]:
    seen_key = "whatsNewSeenVersion"
    version = fallback_version
    candidates = [worktree / "Sources/Features/WhatsNew/WhatsNewGate.swift"]
    if not candidates[0].is_file():
        candidates = [
            p
            for p in worktree.rglob("WhatsNewGate.swift")
            if "build/" not in str(p) and "Derived/" not in str(p)
        ]
    for gate_file in candidates:
        if not gate_file.is_file():
            continue
        txt = gate_file.read_text(encoding="utf-8", errors="ignore")
        ver_match = re.search(r'static\s+let\s+currentVersion\s*=\s*"([^"]+)"', txt)
        key_match = re.search(r'static\s+let\s+seenKey\s*=\s*"([^"]+)"', txt)
        if key_match:
            seen_key = key_match.group(1)
        if ver_match:
            version = ver_match.group(1)
            break
    return seen_key, version


def resolve_worktree_guide_metadata(
    worktree: Path,
    branch_name: str,
    slug: str,
    short_label: str,
    title: str | None = None,
    summary: str | None = None,
    test_steps: list[str] | None = None,
    notes_file: Path | None = None,
) -> dict[str, Any]:
    file_data: dict[str, Any] = {}
    if notes_file is not None and notes_file.is_file():
        try:
            loaded = json.loads(notes_file.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                file_data = loaded
        except Exception:
            file_data = {}

    commit_proc = run(["git", "-C", str(worktree), "rev-parse", "--short", "HEAD"], check=False)
    commit_sha = commit_proc.stdout.strip() or "local"

    resolved_title = (
        (title or "").strip()
        or str(file_data.get("title", "")).strip()
        or short_label
        or slug
    )

    resolved_summary = (summary or "").strip() or str(file_data.get("summary", "")).strip()
    if not resolved_summary:
        log_proc = run(
            ["git", "-C", str(worktree), "log", "-n", "5", "--no-merges", "--format=- %s", "main..HEAD"],
            check=False,
        )
        lines = [ln.strip() for ln in log_proc.stdout.splitlines() if ln.strip()]
        if not lines:
            fallback_proc = run(
                ["git", "-C", str(worktree), "log", "-n", "3", "--no-merges", "--format=- %s"],
                check=False,
            )
            lines = [ln.strip() for ln in fallback_proc.stdout.splitlines() if ln.strip()]
        dirty_proc = run(["git", "-C", str(worktree), "status", "--short"], check=False)
        dirty_lines = [ln for ln in dirty_proc.stdout.splitlines() if ln.strip()]
        if dirty_lines:
            lines.append(f"- Uncommitted changes in worktree: {len(dirty_lines)}")
        resolved_summary = "\n".join(lines) if lines else f"Isolated branch {branch_name}."

    raw_steps = list(test_steps or [])
    if not raw_steps and isinstance(file_data.get("test_steps"), list):
        raw_steps = [str(item) for item in file_data["test_steps"]]
    resolved_steps = [s.strip() for s in raw_steps if isinstance(s, str) and s.strip()]

    return {
        "commit": commit_sha,
        "title": resolved_title,
        "summary": resolved_summary,
        "test_steps": resolved_steps,
    }


def stamp_and_install(
    app_path: Path,
    worktree: Path,
    slug: str,
    label: str | None = None,
    badge: str | None = None,
    color: str | None = None,
    udid: str | None = None,
    seed_ready: bool = False,
    launch: bool = False,
    title: str | None = None,
    summary: str | None = None,
    test_steps: list[str] | None = None,
    notes_file: Path | None = None,
) -> dict[str, Any]:
    app_path = app_path.resolve()
    worktree = worktree.resolve()
    slug = sanitize_slug(slug)
    if not app_path.is_dir() or app_path.suffix != ".app":
        raise SystemExit(f"Invalid .app bundle path: {app_path}")

    short_label = label or default_label_for_slug(slug)
    badge_text = badge or default_badge_for_slug(slug)
    hex_color = color or default_color_for_slug(slug)
    target_sims = resolve_booted_simulators(udid)
    sim_udid = target_sims[0][0]

    stamped_dir = worktree / "build/WorktreeStamped"
    stamped_app = stamped_dir / f"{app_path.stem}-{slug}.app"
    clone_apfs_tree(app_path, stamped_app)

    info_plist_path = stamped_app / "Info.plist"
    with info_plist_path.open("rb") as fh:
        plist_data = plistlib.load(fh)

    orig_bundle_id = plist_data.get("CFBundleIdentifier")
    if not orig_bundle_id:
        raise SystemExit(f"Missing CFBundleIdentifier in {info_plist_path}")
    # Support stamping either an unstamped build or re-stamping cleanly
    if ".wt." in orig_bundle_id:
        orig_bundle_id = orig_bundle_id.split(".wt.", 1)[0]

    new_bundle_id = f"{orig_bundle_id}.wt.{slug}"
    marketing_version = str(plist_data.get("CFBundleShortVersionString", "1.0"))
    min_ios = str(plist_data.get("MinimumOSVersion", "17.0"))

    branch_proc = run(["git", "-C", str(worktree), "rev-parse", "--abbrev-ref", "HEAD"], check=False)
    branch_name = branch_proc.stdout.strip() or f"exp/{slug}"
    guide = resolve_worktree_guide_metadata(
        worktree=worktree,
        branch_name=branch_name,
        slug=slug,
        short_label=short_label,
        title=title,
        summary=summary,
        test_steps=test_steps,
        notes_file=notes_file,
    )

    plist_data["CFBundleIdentifier"] = new_bundle_id
    plist_data["CFBundleDisplayName"] = short_label
    plist_data["FORGE_WORKTREE_SLUG"] = slug
    plist_data["FORGE_WORKTREE_BRANCH"] = branch_name
    plist_data["FORGE_WORKTREE_COMMIT"] = guide["commit"]
    plist_data["FORGE_WORKTREE_TITLE"] = guide["title"]
    plist_data["FORGE_WORKTREE_SUMMARY"] = guide["summary"]
    plist_data["FORGE_WORKTREE_TEST_STEPS"] = guide["test_steps"]
    rewrite_url_schemes(plist_data, orig_bundle_id, slug)

    # Stamp embedded extensions (PlugIns/*.appex) so Simulator accepts install without MIInstaller error 57
    stamped_appex_ids: list[tuple[Path, str]] = []
    plugins_dir = stamped_app / "PlugIns"
    if plugins_dir.is_dir():
        for appex in sorted(plugins_dir.glob("*.appex")):
            ext_plist_path = appex / "Info.plist"
            if not ext_plist_path.is_file():
                continue
            with ext_plist_path.open("rb") as fh:
                ext_plist = plistlib.load(fh)
            orig_ext_id = str(ext_plist.get("CFBundleIdentifier", ""))
            if orig_ext_id.startswith(orig_bundle_id + "."):
                suffix = orig_ext_id[len(orig_bundle_id) :]
                new_ext_id = new_bundle_id + suffix
            elif ".wt." in orig_ext_id:
                new_ext_id = f"{new_bundle_id}.{appex.stem.lower()}"
            else:
                new_ext_id = f"{new_bundle_id}.{appex.stem.lower()}"
            ext_plist["CFBundleIdentifier"] = new_ext_id
            ext_plist["CFBundleDisplayName"] = short_label
            if "WKCompanionAppBundleIdentifier" in ext_plist:
                ext_plist["WKCompanionAppBundleIdentifier"] = new_bundle_id
            with ext_plist_path.open("wb") as fh:
                plistlib.dump(ext_plist, fh, fmt=plistlib.FMT_BINARY)
            stamped_appex_ids.append((appex, new_ext_id))

    # Burn badge onto temporary copy of Assets.xcassets and recompile Assets.car + AppIcon PNGs via actool
    assets_src = find_assets_xcassets(worktree)
    with tempfile.TemporaryDirectory(prefix=f"forge_wt_icon_{slug}_") as tmp_root:
        tmp_path = Path(tmp_root)
        tmp_assets = tmp_path / "Assets.xcassets"
        clone_apfs_tree(assets_src, tmp_assets)
        iconset = tmp_assets / "AppIcon.appiconset"
        run(["swift", str(BADGE_SWIFT), str(iconset), badge_text, hex_color])
        partial_plist = tmp_path / "partial.plist"
        run(
            [
                "xcrun",
                "actool",
                str(tmp_assets),
                "--compile",
                str(stamped_app),
                "--platform",
                "iphonesimulator",
                "--minimum-deployment-target",
                min_ios,
                "--app-icon",
                "AppIcon",
                "--target-device",
                "iphone",
                "--target-device",
                "ipad",
                "--output-partial-info-plist",
                str(partial_plist),
            ]
        )
        if partial_plist.is_file():
            with partial_plist.open("rb") as fh:
                partial_data = plistlib.load(fh)
            for k in ("CFBundleIcons", "CFBundleIcons~ipad"):
                if k in partial_data:
                    plist_data[k] = partial_data[k]

    with info_plist_path.open("wb") as fh:
        plistlib.dump(plist_data, fh, fmt=plistlib.FMT_BINARY)

    # Re-sign inner-to-outer (crucial for Xcode 26 ENABLE_DEBUG_DYLIB=YES + PlugIns)
    for appex, new_ext_id in stamped_appex_ids:
        for inner_dylib in sorted(appex.rglob("*.dylib")):
            codesign_adhoc(inner_dylib)
        appex_frameworks = appex / "Frameworks"
        if appex_frameworks.is_dir():
            for fw in sorted(appex_frameworks.glob("*.framework")):
                codesign_adhoc(fw)
        codesign_adhoc(appex, identifier=new_ext_id)

    frameworks_dir = stamped_app / "Frameworks"
    if frameworks_dir.is_dir():
        for fw in sorted(frameworks_dir.glob("*.framework")):
            codesign_adhoc(fw)
        for fw_dylib in sorted(frameworks_dir.glob("*.dylib")):
            codesign_adhoc(fw_dylib)

    for top_dylib in sorted(stamped_app.glob("*.dylib")):
        codesign_adhoc(top_dylib)

    codesign_adhoc(stamped_app, identifier=new_bundle_id)
    run(["codesign", "--verify", "--deep", "--strict", str(stamped_app)])

    simulators_result: list[dict[str, Any]] = []
    container_path = ""
    launch_output = None
    with SimctlLock():
        for target_udid, target_name in target_sims:
            run(["xcrun", "simctl", "install", target_udid, str(stamped_app)])
            if seed_ready:
                run(
                    [
                        "xcrun",
                        "simctl",
                        "spawn",
                        target_udid,
                        "defaults",
                        "write",
                        new_bundle_id,
                        "hasCompletedOnboarding",
                        "-bool",
                        "YES",
                    ]
                )
                run(
                    [
                        "xcrun",
                        "simctl",
                        "spawn",
                        target_udid,
                        "defaults",
                        "write",
                        new_bundle_id,
                        "debugEntitlementOverride",
                        "-string",
                        "pro",
                    ]
                )
                whats_new_key, whats_new_version = detect_whats_new_seed(worktree, marketing_version)
                run(
                    [
                        "xcrun",
                        "simctl",
                        "spawn",
                        target_udid,
                        "defaults",
                        "write",
                        new_bundle_id,
                        whats_new_key,
                        "-string",
                        whats_new_version,
                    ]
                )
            container_proc = run(["xcrun", "simctl", "get_app_container", target_udid, new_bundle_id])
            target_container = container_proc.stdout.strip()
            target_launch = None
            if launch:
                lp = run(["xcrun", "simctl", "launch", target_udid, new_bundle_id])
                target_launch = lp.stdout.strip()
            if not container_path:
                container_path = target_container
                launch_output = target_launch
            simulators_result.append(
                {
                    "udid": target_udid,
                    "name": target_name,
                    "container": target_container,
                    "launch_output": target_launch,
                }
            )

    result = {
        "slug": slug,
        "branch": branch_name,
        "commit": guide["commit"],
        "title": guide["title"],
        "bundle_id": new_bundle_id,
        "display_name": short_label,
        "badge": badge_text,
        "color": hex_color,
        "simulator_udid": sim_udid,
        "simulators": simulators_result,
        "stamped_app": str(stamped_app),
        "container": container_path,
        "seed_ready": seed_ready,
        "launch_output": launch_output,
    }
    return result


def cmd_stamp_and_install(args: argparse.Namespace) -> None:
    res = stamp_and_install(
        app_path=Path(args.app),
        worktree=Path(args.worktree),
        slug=args.slug,
        label=args.label,
        badge=args.badge,
        color=args.color,
        udid=args.udid,
        seed_ready=args.seed_ready,
        launch=args.launch,
        title=args.title,
        summary=args.summary,
        test_steps=args.test_step,
        notes_file=Path(args.notes_file) if args.notes_file else None,
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))


def detect_build_target(
    worktree: Path,
    explicit_scheme: str | None = None,
    derived_data: Path | None = None,
    spm_dir: Path | None = None,
) -> tuple[list[str], str]:
    workspaces = sorted(
        p for p in worktree.glob("*.xcworkspace") if p.name != "project.xcworkspace"
    )
    projects = sorted(worktree.glob("*.xcodeproj"))
    if workspaces:
        container_flag = ["-workspace", str(workspaces[0])]
    elif projects:
        container_flag = ["-project", str(projects[0])]
    else:
        raise SystemExit(f"No .xcworkspace or .xcodeproj found in {worktree}")

    if explicit_scheme:
        return container_flag, explicit_scheme

    schemes: list[str] = []
    seen_schemes: set[str] = set()
    for container in projects + workspaces:
        for scheme_file in sorted((container / "xcshareddata/xcschemes").glob("*.xcscheme")):
            name = scheme_file.stem
            if name == "Generate Project" or name in seen_schemes:
                continue
            seen_schemes.add(name)
            schemes.append(name)

    if not schemes:
        list_cmd = ["xcodebuild", *container_flag, "-list", "-json"]
        if derived_data is not None:
            list_cmd.extend(["-derivedDataPath", str(derived_data)])
        if spm_dir is not None and spm_dir.is_dir():
            list_cmd.extend(["-clonedSourcePackagesDirPath", str(spm_dir)])
        list_proc = run(list_cmd)
        info = json.loads(list_proc.stdout)
        schemes = (
            info.get("workspace", {}).get("schemes")
            or info.get("project", {}).get("schemes")
            or []
        )

    if not schemes:
        raise SystemExit(f"No Xcode schemes found in {worktree}")
    preferred = [
        s
        for s in schemes
        if not any(suffix in s for suffix in ("Smoke", "Tests", "UITests", "Widget", "-Workspace"))
    ]
    chosen = preferred[0] if preferred else schemes[0]
    return container_flag, chosen


def resolve_android_launch_activity(worktree: Path, base_pkg: str, explicit: str | None) -> str | None:
    if explicit:
        return explicit if "." in explicit else f"{base_pkg}.{explicit}"
    manifest = worktree / "app/src/main/AndroidManifest.xml"
    if manifest.is_file():
        txt = manifest.read_text(encoding="utf-8", errors="ignore")
        m = re.search(r'<activity[^>]*android:name="([^"]+)"[^>]*>.*?android\.intent\.action\.MAIN', txt, re.S)
        if m:
            act = m.group(1)
            if act.startswith("."):
                return f"{base_pkg}{act}"
            return act
    return f"{base_pkg}.MainActivity"


def android_build_install(args: argparse.Namespace, repo: Path, worktree: Path, slug: str) -> None:
    g_slug = gradle_worktree_slug(slug)
    serial = resolve_android_target(getattr(args, "serial", None))
    base_pkg = detect_base_bundle_id(repo)
    target_pkg = f"{base_pkg}.wt.{g_slug}"
    short_label = args.label or default_label_for_slug(slug)
    badge_text = args.badge or default_badge_for_slug(slug)
    hex_color = args.color or default_color_for_slug(slug)

    default_br = detect_default_branch(repo)
    commit_sha = run(["git", "-C", str(worktree), "rev-parse", "--short", "HEAD"], check=False).stdout.strip() or "HEAD"
    summary_text = args.summary
    if not summary_text:
        log_proc = run(
            ["git", "-C", str(worktree), "log", "--oneline", f"{default_br}..HEAD", "-n", "5"],
            check=False,
        )
        summary_text = " | ".join(line.strip() for line in log_proc.stdout.splitlines() if line.strip()) or f"Worktree {slug}"
    title_text = args.title or short_label
    steps_text = "\n".join(args.test_step or [])

    stamp_android_webp_icons(worktree, badge_text, hex_color)
    gradlew = worktree / "gradlew"
    cmd = [
        str(gradlew),
        ":app:assembleDebug",
        f"-PworktreeSlug={g_slug}",
        f"-PworktreeLabel={short_label}",
        f"-PworktreeBadge={badge_text}",
        f"-PworktreeColor={hex_color}",
        f"-PworktreeTitle={title_text}",
        f"-PworktreeSummary={summary_text}",
        f"-PworktreeTestSteps={steps_text}",
    ]
    print(f"[{slug}] Building Android debug APK in {worktree} for {serial}...")
    proc = subprocess.run(cmd, cwd=str(worktree), text=True, capture_output=True)
    if proc.returncode != 0:
        tail = "\n".join((proc.stdout + "\n" + proc.stderr).splitlines()[-80:])
        raise SystemExit(f"[{slug}] Gradle assembleDebug failed (code {proc.returncode}):\n{tail}")

    apk = worktree / "app/build/outputs/apk/debug/app-debug.apk"
    if not apk.is_file():
        raise SystemExit(f"[{slug}] Debug APK missing at {apk}")

    inst = run(["adb", "-s", serial, "install", "-r", str(apk)], check=False)
    if inst.returncode != 0:
        raise SystemExit(f"[{slug}] adb install failed on {serial}:\n{inst.stdout}\n{inst.stderr}")

    launch_output = None
    if args.launch:
        activity = resolve_android_launch_activity(worktree, base_pkg, getattr(args, "android_activity", None))
        if activity:
            launch_args = ["adb", "-s", serial, "shell", "am", "start", "-W", "-n", f"{target_pkg}/{activity}"]
            if args.seed_ready:
                launch_args.extend(["--ez", "auto_skip_onboarding", "true"])
            lp = run(launch_args, check=False)
            if lp.returncode != 0:
                lp = run(["adb", "-s", serial, "shell", "monkey", "-p", target_pkg, "-c", "android.intent.category.LAUNCHER", "1"], check=False)
        else:
            lp = run(["adb", "-s", serial, "shell", "monkey", "-p", target_pkg, "-c", "android.intent.category.LAUNCHER", "1"], check=False)
        launch_output = lp.stdout.strip()

    res = {
        "platform": "android",
        "slug": slug,
        "gradle_slug": g_slug,
        "commit": commit_sha,
        "title": title_text,
        "package_id": target_pkg,
        "display_name": short_label,
        "badge": badge_text,
        "color": hex_color,
        "serial": serial,
        "apk": str(apk),
        "launch_output": launch_output,
    }
    print(json.dumps(res, indent=2, ensure_ascii=False))


def cmd_build_install(args: argparse.Namespace) -> None:
    worktree = Path(args.worktree).resolve()
    repo = resolve_repo_from_worktree(worktree)
    slug = sanitize_slug(args.slug)
    if detect_platform(repo) == "android":
        android_build_install(args, repo, worktree, slug)
        return
    sim_udid = resolve_booted_simulator(args.udid)

    if args.regen_project or (
        not any(worktree.glob("*.xcodeproj"))
        and not any(p for p in worktree.glob("*.xcworkspace") if p.name != "project.xcworkspace")
    ):
        ensure_xcode_project(repo, worktree, regen_project=args.regen_project)

    derived_data = worktree / "build/SimDerivedData"
    spm_dir = derived_data / "SourcePackages"
    repo_spm = repo / "build/SimDerivedData/SourcePackages"
    if not spm_dir.is_dir() and repo_spm.is_dir():
        clone_apfs_tree(repo_spm, spm_dir)

    container_flag, scheme = detect_build_target(
        worktree,
        args.scheme,
        derived_data=derived_data,
        spm_dir=spm_dir,
    )

    cmd = [
        "xcodebuild",
        *container_flag,
        "-scheme",
        scheme,
        "-configuration",
        "Debug",
        "-destination",
        f"platform=iOS Simulator,id={sim_udid}",
        "-derivedDataPath",
        str(derived_data),
        "-jobs",
        "4",
    ]
    if spm_dir.is_dir():
        cmd.extend(["-clonedSourcePackagesDirPath", str(spm_dir)])
    cmd.append("build")

    print(f"[{slug}] Waiting for build slot...")
    with BuildSlotLock(max_slots=3) as slot:
        print(f"[{slug}] Building scheme '{scheme}' in build slot {slot}...")
        proc = subprocess.run(cmd, cwd=str(worktree), text=True, capture_output=True)
        if proc.returncode != 0:
            tail = "\n".join((proc.stdout + "\n" + proc.stderr).splitlines()[-80:])
            raise SystemExit(f"[{slug}] xcodebuild failed (code {proc.returncode}):\n{tail}")

    products_dir = derived_data / "Build/Products/Debug-iphonesimulator"
    apps = sorted(
        p for p in products_dir.glob("*.app") if not p.name.endswith("Runner.app")
    )
    if not apps:
        raise SystemExit(f"[{slug}] No .app bundle found under {products_dir}")

    res = stamp_and_install(
        app_path=apps[0],
        worktree=worktree,
        slug=slug,
        label=args.label,
        badge=args.badge,
        color=args.color,
        udid=args.udid,
        seed_ready=args.seed_ready,
        launch=args.launch,
        title=args.title,
        summary=args.summary,
        test_steps=args.test_step,
        notes_file=Path(args.notes_file) if args.notes_file else None,
    )
    if args.lean_build:
        res["pruned_paths"] = prune_build_artifacts(worktree, repo=repo)
    else:
        res["pruned_paths"] = []
    res["lean_build"] = args.lean_build
    print(json.dumps(res, indent=2, ensure_ascii=False))


def cmd_lean(args: argparse.Namespace) -> None:
    worktree = Path(args.worktree).resolve()
    repo = resolve_repo_from_worktree(worktree)
    sparse_info = configure_worktree_sparse_checkout(repo, worktree, reapply=True)
    pruned = prune_build_artifacts(worktree, repo=repo) if args.prune_build else cleanup_xcode_derived_data_for_worktree(worktree)
    proj_info = ensure_xcode_project(repo, worktree, regen_project=True) if args.regen_project else None
    print(
        json.dumps(
            {
                "repo": str(repo),
                "worktree": str(worktree),
                "sparse_checkout": sparse_info,
                "pruned_paths": pruned,
                "xcode_project": proj_info,
            },
            indent=2,
            ensure_ascii=False,
        )
    )


def cmd_list(args: argparse.Namespace) -> None:
    repo = Path(args.repo).resolve()
    platform = detect_platform(repo)
    base_bundle_id = detect_base_bundle_id(repo)
    worktrees = parse_worktree_list(repo)
    if platform == "android":
        try:
            serial = resolve_android_target(getattr(args, "serial", None))
            installed_pkgs = list_installed_android_packages(serial)
        except SystemExit:
            serial = None
            installed_pkgs = set()
        default_br = detect_default_branch(repo)
        print(f"Repository: {repo} | Android target: {serial or 'none booted'}")
        print(f"{'SLUG':<18} {'BRANCH':<24} {'ADB STATUS':<14} {'PACKAGE ID':<42} PATH")
        print("-" * 130)
        for wt in worktrees:
            wt_path = Path(wt["path"])
            branch = wt.get("branch", "?")
            if wt_path.resolve() == repo.resolve():
                pkg_id = base_bundle_id
                slug = default_br
            else:
                slug = sanitize_slug(wt_path.name)
                pkg_id = f"{base_pkg_id_prefix(base_bundle_id, slug)}"
            status = "INSTALLED" if pkg_id in installed_pkgs else "NOT_INSTALLED"
            print(f"{slug:<18} {branch:<24} {status:<14} {pkg_id:<42} {wt_path}")
        return

    try:
        target_sims = resolve_booted_simulators(args.udid)
        installed_by_sim = [(udid, name, list_installed_apps(udid)) for udid, name in target_sims]
    except SystemExit:
        target_sims = []
        installed_by_sim = []

    rows = []
    for wt in worktrees:
        wt_path = Path(wt["path"])
        branch = wt.get("branch", "?")
        if wt_path.resolve() == repo.resolve():
            bundle_id = base_bundle_id
            slug = "main"
        else:
            slug = sanitize_slug(wt_path.name)
            bundle_id = f"{base_bundle_id}.wt.{slug}"
        matched = [apps[bundle_id] for _, _, apps in installed_by_sim if bundle_id in apps]
        total_sims = len(installed_by_sim)
        if not matched:
            status = "NOT_INSTALLED"
        elif total_sims <= 1 or len(matched) == total_sims:
            status = "INSTALLED"
        else:
            status = f"INSTALLED ({len(matched)}/{total_sims})"
        app_info = matched[0] if matched else None
        display_name = (
            app_info.get("CFBundleDisplayName")
            or app_info.get("CFBundleName")
            or "-"
            if app_info
            else "-"
        )
        rows.append(
            {
                "slug": slug,
                "branch": branch,
                "bundle_id": bundle_id,
                "display_name": display_name,
                "sim_status": status,
                "path": str(wt_path),
            }
        )

    sim_summary = ", ".join(f"{name} ({udid})" for udid, name in target_sims) or "none booted"
    print(f"Repository: {repo} | Simulator(s): {sim_summary}")
    print(
        f"{'SLUG':<18} {'BRANCH':<24} {'SIM STATUS':<14} {'LABEL':<14} {'BUNDLE ID':<38} PATH"
    )
    print("-" * 130)
    for r in rows:
        print(
            f"{r['slug']:<18} {r['branch']:<24} {r['sim_status']:<14} {r['display_name']:<14} {r['bundle_id']:<38} {r['path']}"
        )


def base_pkg_id_prefix(base_bundle_id: str, slug: str) -> str:
    return f"{base_bundle_id}.wt.{gradle_worktree_slug(slug)}"


def uninstall_worktree_app(repo: Path, slug: str, udid: str | None, serial: str | None = None) -> None:
    base_bundle_id = detect_base_bundle_id(repo)
    if detect_platform(repo) == "android":
        target_pkg = base_pkg_id_prefix(base_bundle_id, slug)
        try:
            adb_target = resolve_android_target(serial)
            run(["adb", "-s", adb_target, "uninstall", target_pkg], check=False)
            print(f"Uninstalled {target_pkg} from Android device {adb_target}")
        except SystemExit:
            print(f"No booted Android emulator; skipped uninstall of {target_pkg}")
        return
    target_bundle = f"{base_bundle_id}.wt.{slug}"
    try:
        target_sims = resolve_booted_simulators(udid)
        with SimctlLock():
            for sim_udid, sim_name in target_sims:
                run(["xcrun", "simctl", "uninstall", sim_udid, target_bundle], check=False)
                print(f"Uninstalled {target_bundle} from simulator {sim_name} ({sim_udid})")
    except SystemExit:
        print(f"No booted simulator; skipped uninstall of {target_bundle}")


def find_worktree_entry(repo: Path, slug: str) -> tuple[Path, str]:
    wt_path = (WORKTREES_ROOT / repo.name / slug).resolve()
    entries = parse_worktree_list(repo)
    for e in entries:
        if Path(e["path"]).resolve() == wt_path:
            return wt_path, e.get("branch", f"exp/{slug}")
    raise SystemExit(f"Worktree for slug '{slug}' not found at {wt_path}")


def cmd_promote(args: argparse.Namespace) -> None:
    repo = Path(args.repo).resolve()
    platform = detect_platform(repo)
    default_br = detect_default_branch(repo)
    slug = sanitize_slug(args.slug)
    wt_path, detected_branch = find_worktree_entry(repo, slug)
    branch = args.branch or detected_branch

    # Refuse safely if main/master has uncommitted tracked edits that could conflict with merge
    dirty_cmd = (
        ["git", "-C", str(repo), "diff", "--name-only"]
        if platform == "android"
        else ["git", "-C", str(repo), "status", "--porcelain"]
    )
    dirty_lines = [
        l for l in run(dirty_cmd).stdout.splitlines()
        if l.strip() and not (platform == "android" and l.startswith("automation/"))
    ]
    if dirty_lines:
        raise SystemExit(
            f"Refusing to merge '{branch}' while {repo} has uncommitted changes. Commit or stash {default_br} first."
        )

    wt_dirty = run(["git", "-C", str(wt_path), "status", "--porcelain"]).stdout.strip()
    if wt_dirty:
        raise SystemExit(
            f"Worktree {wt_path} has uncommitted changes. Commit or discard them before promoting."
        )

    run(
        [
            "git",
            "-C",
            str(repo),
            "merge",
            "--no-ff",
            branch,
            "-m",
            f"Merge worktree experiment {branch} into {default_br}",
        ],
        capture=False,
    )
    uninstall_worktree_app(repo, slug, args.udid, getattr(args, "serial", None))
    if platform == "android":
        shutil.rmtree(wt_path / "app/build", ignore_errors=True)
    else:
        cleanup_xcode_derived_data_for_worktree(wt_path)
    run(["git", "-C", str(repo), "worktree", "remove", "--force", str(wt_path)], capture=False)
    run(["git", "-C", str(repo), "branch", "-D", branch], capture=False)
    print(f"Promoted '{branch}' into {default_br} and cleaned up worktree '{slug}'.")


def cmd_discard(args: argparse.Namespace) -> None:
    repo = Path(args.repo).resolve()
    platform = detect_platform(repo)
    slug = sanitize_slug(args.slug)
    wt_path, detected_branch = find_worktree_entry(repo, slug)
    branch = args.branch or detected_branch

    uninstall_worktree_app(repo, slug, args.udid, getattr(args, "serial", None))
    if platform == "android":
        shutil.rmtree(wt_path / "app/build", ignore_errors=True)
    else:
        cleanup_xcode_derived_data_for_worktree(wt_path)
    run(["git", "-C", str(repo), "worktree", "remove", "--force", str(wt_path)], capture=False)
    run(["git", "-C", str(repo), "branch", "-D", branch], check=False, capture=False)
    print(f"Discarded worktree '{slug}' and branch '{branch}'.")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Mobile Forge Loop worktree CLI")
    sub = p.add_subparsers(dest="command", required=True)

    c = sub.add_parser("create", help="Create isolated git worktree")
    c.add_argument("--repo", required=True)
    c.add_argument("--slug", required=True)
    c.add_argument("--base", default="HEAD")
    c.add_argument("--branch-prefix", default="exp")
    c.add_argument("--regen-project", action="store_true", help="Run tuist/xcodegen instead of APFS-cloning existing project")
    c.add_argument("--full-checkout", action="store_true", help="Disable sparse-checkout exclusions and check out full tree")
    c.set_defaults(func=cmd_create)

    s = sub.add_parser("stamp-and-install", help="Stamp .app copy and install on Simulator")
    s.add_argument("--app", required=True)
    s.add_argument("--worktree", required=True)
    s.add_argument("--slug", required=True)
    s.add_argument("--label", default=None)
    s.add_argument("--badge", default=None)
    s.add_argument("--color", default=None)
    s.add_argument("--udid", default=None)
    s.add_argument("--seed-ready", action="store_true")
    s.add_argument("--launch", action="store_true")
    s.add_argument("--title", default=None, help="Short title shown in the in-app worktree testing guide sheet")
    s.add_argument("--summary", default=None, help="Concise description of what changed in this worktree")
    s.add_argument("--test-step", action="append", default=[], help="Verification step for the in-app testing guide (repeatable)")
    s.add_argument("--notes-file", default=None, help="Optional JSON file with title, summary, and test_steps")
    s.set_defaults(func=cmd_stamp_and_install)

    b = sub.add_parser("build-install", help="Build worktree app, stamp, and install on Simulator")
    b.add_argument("--worktree", required=True)
    b.add_argument("--slug", required=True)
    b.add_argument("--scheme", default=None)
    b.add_argument("--label", default=None)
    b.add_argument("--badge", default=None)
    b.add_argument("--color", default=None)
    b.add_argument("--udid", default=None)
    b.add_argument("--serial", default=None, help="Explicit Android adb serial (defaults to booted emulator-*)")
    b.add_argument("--android-activity", default=None, help="Optional Android launcher activity class (defaults to manifest MAIN or <base_pkg>.MainActivity)")
    b.add_argument("--seed-ready", action="store_true")
    b.add_argument("--launch", action="store_true")
    b.add_argument("--title", default=None, help="Short title shown in the in-app worktree testing guide sheet")
    b.add_argument("--summary", default=None, help="Concise description of what changed in this worktree")
    b.add_argument("--test-step", action="append", default=[], help="Verification step for the in-app testing guide (repeatable)")
    b.add_argument("--notes-file", default=None, help="Optional JSON file with title, summary, and test_steps")
    b.add_argument("--regen-project", action="store_true", help="Regenerate Xcode project via tuist/xcodegen before building")
    b.add_argument(
        "--lean-build",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Prune build/SimDerivedData/Build and build/WorktreeStamped after Simulator install (default: enabled)",
    )
    b.set_defaults(func=cmd_build_install)

    ln = sub.add_parser("lean", help="Apply sparse-checkout exclusions and prune caches in an existing worktree")
    ln.add_argument("--worktree", required=True)
    ln.add_argument("--prune-build", action="store_true", help="Also prune build/SimDerivedData/Build and WorktreeStamped")
    ln.add_argument("--regen-project", action="store_true", help="Regenerate Xcode project and clean DerivedData orphan")
    ln.set_defaults(func=cmd_lean)

    ls_p = sub.add_parser("list", help="List active worktrees and Simulator install status")
    ls_p.add_argument("--repo", default=".")
    ls_p.add_argument("--udid", default=None)
    ls_p.add_argument("--serial", default=None)
    ls_p.set_defaults(func=cmd_list)

    pr = sub.add_parser("promote", help="Merge worktree branch into main/master and clean up")
    pr.add_argument("--repo", required=True)
    pr.add_argument("--slug", required=True)
    pr.add_argument("--branch", default=None)
    pr.add_argument("--udid", default=None)
    pr.add_argument("--serial", default=None)
    pr.set_defaults(func=cmd_promote)

    dc = sub.add_parser("discard", help="Uninstall Simulator/Emulator app, delete worktree and branch")
    dc.add_argument("--repo", required=True)
    dc.add_argument("--slug", required=True)
    dc.add_argument("--branch", default=None)
    dc.add_argument("--udid", default=None)
    dc.add_argument("--serial", default=None)
    dc.set_defaults(func=cmd_discard)

    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
