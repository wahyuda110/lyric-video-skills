#!/usr/bin/env python
"""Fetch song audio + metadata + YouTube Most-Replayed heatmap from a URL or local audio file."""

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def is_url(source: str) -> bool:
    return source.startswith(("http://", "https://", "www.", "youtu.be/", "youtube.com/"))


def probe_duration(audio_path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(audio_path),
        ],
        text=True,
    ).strip()
    return round(float(out), 3)


def best_heatmap_windows(heatmap: list[dict], window_sec: float = 48.0, top_k: int = 3) -> list[dict]:
    """Find the highest-engagement 45-55s windows from YouTube's Most Replayed heatmap."""
    if not heatmap:
        return []
    total_end = float(heatmap[-1].get("end_time", 0.0))
    if total_end <= window_sec:
        return [{"start": 0.0, "end": round(total_end, 2), "score": 1.0}]

    candidates = []
    step = 2.0
    t = 0.0
    while t + 30.0 <= total_end:
        w_end = min(total_end, t + window_sec)
        acc = 0.0
        dur_sum = 0.0
        for bin_item in heatmap:
            bs = float(bin_item.get("start_time", 0.0))
            be = float(bin_item.get("end_time", bs))
            val = float(bin_item.get("value", 0.0))
            ov = max(0.0, min(w_end, be) - max(t, bs))
            if ov > 0:
                acc += val * ov
                dur_sum += ov
        if dur_sum > 0:
            candidates.append({"start": round(t, 2), "end": round(w_end, 2), "score": round(acc / dur_sum, 4)})
        t += step

    candidates.sort(key=lambda x: x["score"], reverse=True)
    picked: list[dict] = []
    for cand in candidates:
        if all(abs(cand["start"] - p["start"]) >= 25.0 for p in picked):
            picked.append(cand)
            if len(picked) >= top_k:
                break
    return picked


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare local song audio from YouTube/music URL or local audio/video file.")
    parser.add_argument("source", help="YouTube/music URL or path to local .mp3/.wav/.m4a/.mp4")
    parser.add_argument("--project-dir", required=True, help="Output project folder")
    args = parser.parse_args()

    proj = Path(args.project_dir).resolve()
    proj.mkdir(parents=True, exist_ok=True)
    dst_audio = proj / "full_song.mp3"

    meta_info = {
        "source": args.source,
        "is_url": is_url(args.source),
        "title": None,
        "artist": None,
        "duration": 0.0,
        "chapters": [],
        "most_replayed_windows": [],
        "audio_file": str(dst_audio),
    }

    if is_url(args.source):
        url = args.source if args.source.startswith("http") else f"https://{args.source}"
        if not shutil.which("yt-dlp"):
            raise RuntimeError("yt-dlp is required to download YouTube links. Install with: pip install -U yt-dlp")

        print(f"[1/2] Inspecting metadata & Most-Replayed heatmap from URL: {url}", flush=True)
        raw_json = subprocess.check_output(
            ["yt-dlp", "--dump-json", "--no-playlist", url],
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        info = json.loads(raw_json.splitlines()[0])
        meta_info["title"] = info.get("track") or info.get("title")
        meta_info["artist"] = info.get("artist") or info.get("creator") or info.get("uploader")
        meta_info["chapters"] = info.get("chapters") or []
        meta_info["most_replayed_windows"] = best_heatmap_windows(info.get("heatmap") or [])

        print("[2/2] Downloading high-quality MP3 audio via yt-dlp...", flush=True)
        out_tmpl = str(proj / "full_song.%(ext)s")
        subprocess.run(
            [
                "yt-dlp", "--no-playlist",
                "-x", "--audio-format", "mp3", "--audio-quality", "0",
                "-o", out_tmpl,
                url,
            ],
            check=True,
        )
    else:
        src_path = Path(args.source).resolve()
        if not src_path.exists():
            raise FileNotFoundError(f"Audio source not found: {src_path}")
        meta_info["title"] = src_path.stem
        if src_path.suffix.lower() == ".mp3":
            shutil.copy2(src_path, dst_audio)
        else:
            subprocess.run(
                ["ffmpeg", "-y", "-loglevel", "error", "-i", str(src_path), "-vn", "-c:a", "libmp3lame", "-q:a", "2", str(dst_audio)],
                check=True,
            )

    meta_info["duration"] = probe_duration(dst_audio)
    info_path = proj / "source_info.json"
    info_path.write_text(json.dumps(meta_info, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved audio ({meta_info['duration']:.2f}s) & metadata -> {info_path}", flush=True)


if __name__ == "__main__":
    main()
