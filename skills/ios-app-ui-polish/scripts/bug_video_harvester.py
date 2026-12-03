#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Local screen-recording QA harvester: probes video metadata, extracts "
            "scene-change keyframes, builds a contact sheet, and runs optional Tesseract OCR."
        )
    )
    parser.add_argument("--video", required=True, help="Path to .mov/.mp4 screen recording.")
    parser.add_argument("--output-dir", required=True, help="Directory for extracted evidence artifacts.")
    parser.add_argument("--language", default="eng", help="Tesseract language code.")
    parser.add_argument("--scene-threshold", type=float, default=0.16, help="ffmpeg scene-change threshold.")
    parser.add_argument("--fallback-fps", default="1/5", help="Fallback sampling rate when scene extraction yields no frames.")
    parser.add_argument("--max-frames", type=int, default=60, help="Maximum retained frames.")
    return parser.parse_args()


def command_exists(name: str) -> bool:
    return shutil.which(name) is not None


def run(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, text=True, capture_output=True)


def write_json(path: Path, payload: object) -> None:
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def probe_video(video: Path) -> dict[str, object]:
    if not command_exists("ffprobe"):
        return {"status": "SKIPPED", "blocker": "ffprobe not found"}

    result = run([
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration:stream=codec_type,width,height,avg_frame_rate,codec_name",
        "-of",
        "json",
        str(video),
    ])
    if result.returncode != 0:
        return {"status": "FAILED", "blocker": result.stderr.strip()}

    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError as error:
        return {"status": "FAILED", "blocker": str(error)}

    payload["status"] = "PASS"
    return payload


def extract_frames(video: Path, frames_dir: Path, scene_threshold: float, fallback_fps: str, max_frames: int) -> dict[str, object]:
    frames_dir.mkdir(parents=True, exist_ok=True)
    for frame in frames_dir.glob("frame_*.png"):
        frame.unlink()

    if not command_exists("ffmpeg"):
        return {"status": "BLOCKED", "blocker": "ffmpeg not found", "frames": []}

    pattern = str(frames_dir / "frame_%05d.png")
    scene_filter = f"select=gt(scene\\,{scene_threshold}),scale='min(1242,iw)':-2"
    result = run([
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        str(video),
        "-vf",
        scene_filter,
        "-vsync",
        "vfr",
        pattern,
    ])
    fallback_used = False
    frames = sorted(frames_dir.glob("frame_*.png"))

    if result.returncode != 0 or not frames:
        fallback_used = True
        for frame in frames_dir.glob("frame_*.png"):
            frame.unlink()
        result = run([
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(video),
            "-vf",
            f"fps={fallback_fps},scale='min(1242,iw)':-2",
            pattern,
        ])
        frames = sorted(frames_dir.glob("frame_*.png"))

    if max_frames > 0 and len(frames) > max_frames:
        keep = {
            round(index * (len(frames) - 1) / (max_frames - 1))
            for index in range(max_frames)
        }
        retained = []
        for index, frame in enumerate(frames):
            if index in keep:
                retained.append(frame)
            else:
                frame.unlink()
        frames = retained

    return {
        "status": "PASS" if frames else "BLOCKED",
        "blocker": None if frames else (result.stderr.strip() or "No frames extracted"),
        "fallback_used": fallback_used,
        "frames": [str(frame) for frame in frames],
    }


def build_contact_sheet(frames_dir: Path, output_path: Path) -> dict[str, object]:
    frames = sorted(frames_dir.glob("frame_*.png"))
    if not frames:
        return {"status": "SKIPPED", "blocker": "No frames available"}
    if not command_exists("ffmpeg"):
        return {"status": "SKIPPED", "blocker": "ffmpeg not found"}

    columns = 4
    rows = max(1, (len(frames) + columns - 1) // columns)
    result = run([
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-framerate",
        "1",
        "-pattern_type",
        "glob",
        "-i",
        str(frames_dir / "frame_*.png"),
        "-vf",
        f"scale=248:-1,tile={columns}x{rows}:padding=8:margin=8:color=white",
        str(output_path),
    ])
    return {
        "status": "PASS" if result.returncode == 0 and output_path.is_file() else "FAILED",
        "path": str(output_path) if output_path.is_file() else None,
        "blocker": None if result.returncode == 0 else result.stderr.strip(),
    }


def run_ocr(frames_dir: Path, ocr_dir: Path, language: str) -> dict[str, object]:
    frames = sorted(frames_dir.glob("frame_*.png"))
    ocr_dir.mkdir(parents=True, exist_ok=True)
    if not frames:
        return {"status": "SKIPPED", "blocker": "No frames available", "results": []}
    if not command_exists("tesseract"):
        return {"status": "SKIPPED", "blocker": "tesseract not found", "results": []}

    results = []
    for frame in frames:
        result = run(["tesseract", str(frame), "stdout", "-l", language, "--psm", "6"])
        lines = [line.strip() for line in result.stdout.splitlines() if line.strip()]
        text_path = ocr_dir / f"{frame.stem}.txt"
        text_path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
        results.append({
            "frame": str(frame),
            "text_path": str(text_path),
            "status": "PASS" if result.returncode == 0 else "FAILED",
            "ocr_text": lines,
            "blocker": None if result.returncode == 0 else result.stderr.strip(),
        })

    return {"status": "PASS", "results": results}


def main() -> int:
    args = parse_args()
    video = Path(args.video).expanduser().resolve()
    output_dir = Path(args.output_dir).expanduser().resolve()
    frames_dir = output_dir / "frames"
    ocr_dir = output_dir / "ocr"
    metadata_dir = output_dir / "metadata"
    metadata_dir.mkdir(parents=True, exist_ok=True)

    if not video.is_file():
        raise SystemExit(f"ERROR: video not found: {video}")

    generated_at = datetime.now(timezone.utc).isoformat()
    probe = probe_video(video)
    extraction = extract_frames(video, frames_dir, args.scene_threshold, args.fallback_fps, args.max_frames)
    contact_sheet = build_contact_sheet(frames_dir, output_dir / "contact_sheet.jpg")
    ocr = run_ocr(frames_dir, ocr_dir, args.language)

    report = {
        "generated_at": generated_at,
        "video_path": str(video),
        "output_dir": str(output_dir),
        "video_metadata": probe,
        "frame_extraction": extraction,
        "contact_sheet": contact_sheet,
        "ocr": ocr,
    }
    write_json(metadata_dir / "bug_video_evidence.json", report)
    print(json.dumps({
        "status": extraction["status"],
        "output_dir": str(output_dir),
        "frame_count": len(extraction["frames"]),
        "contact_sheet": contact_sheet.get("path"),
        "ocr_status": ocr["status"],
        "metadata": str(metadata_dir / "bug_video_evidence.json"),
    }, indent=2))
    return 0 if extraction["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
