#!/usr/bin/env python
"""Cross-platform GPU WebGL2 60fps MP4 renderer + mechanical keystroke outro SFX + visual QC sheet."""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import math
import os
import subprocess
import sys
import time
import wave
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def get_browser_args() -> list[str]:
    base = [
        "--enable-webgl",
        "--ignore-gpu-blocklist",
        "--disable-background-timer-throttling",
        "--disable-renderer-backgrounding",
    ]
    if sys.platform == "win32":
        return ["--use-gl=angle", "--use-angle=d3d11"] + base
    if sys.platform == "darwin":
        return ["--use-gl=angle", "--use-angle=metal"] + base
    return ["--use-gl=egl"] + base


BROWSER_ARGS = get_browser_args()


def synthesize_terminal_clicks(duration: float, keystroke_times: list[float], out_wav: Path, sr: int = 48000) -> None:
    """Synthesize crisp tactile mechanical keyboard switch clicks strictly at terminal outro keystroke times."""
    total_samples = int(math.ceil(duration * sr)) + sr // 4
    buf = np.zeros((total_samples, 2), dtype=np.float32)
    rng = np.random.default_rng(20261202)

    for idx, kt in enumerate(keystroke_times):
        start_idx = int(kt * sr)
        if start_idx < 0 or start_idx >= total_samples - 2400:
            continue
        is_enter = (idx == len(keystroke_times) - 1)
        click_len = int(0.042 * sr) if is_enter else int(0.024 * sr)
        t = np.arange(click_len, dtype=np.float32) / sr

        f_body = 1650.0 if is_enter else (2150.0 + (idx % 5) * 95.0)
        f_thock = 210.0 if is_enter else (285.0 + (idx % 3) * 25.0)
        env_fast = np.exp(-t * 260.0)
        env_thock = np.exp(-t * (68.0 if is_enter else 95.0))
        noise = rng.normal(0.0, 1.0, size=click_len).astype(np.float32)

        wave_mono = (
            0.48 * noise * env_fast
            + 0.34 * np.sin(2.0 * math.pi * f_body * t) * env_fast
            + 0.42 * np.sin(2.0 * math.pi * f_thock * t) * env_thock
        )
        gain = 0.28 if is_enter else 0.19
        pan = 0.5 + 0.08 * math.sin(idx * 0.9)
        buf[start_idx : start_idx + click_len, 0] += wave_mono * gain * (1.0 - 0.25 * (pan - 0.5))
        buf[start_idx : start_idx + click_len, 1] += wave_mono * gain * (1.0 + 0.25 * (pan - 0.5))

    buf = np.clip(buf, -0.95, 0.95)
    pcm = (buf[: int(duration * sr)] * 32767.0).astype(np.int16)
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def render_chunk_worker(
    worker_id: int,
    url: str,
    width: int,
    height: int,
    fps: int,
    f_start: int,
    f_end: int,
    part_mp4: str,
) -> tuple[int, int]:
    """Render deterministic frame slice [f_start, f_end) to a video-only H.264 segment."""
    ff_cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "image2pipe",
        "-vcodec", "mjpeg",
        "-framerate", str(fps),
        "-i", "-",
        "-an",
        "-c:v", "libx264",
        "-preset", "medium",
        "-profile:v", "high",
        "-level", "4.2",
        "-crf", "16",
        "-bf", "2",
        "-g", "60",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709",
        "-color_primaries", "bt709",
        "-color_trc", "bt709",
        "-fps_mode", "cfr",
        "-r", str(fps),
        part_mp4,
    ]
    proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    with sync_playwright() as p:
        browser = p.chromium.launch(args=BROWSER_ARGS)
        page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
        page.goto(url, wait_until="networkidle")
        page.wait_for_function("() => window.__READY === true", timeout=15000)

        for f in range(f_start, f_end):
            ts = f / fps
            page.evaluate(f"window.renderFrame({ts:.6f})")
            jpg_bytes = page.screenshot(type="jpeg", quality=100)
            proc.stdin.write(jpg_bytes)

        browser.close()

    proc.stdin.close()
    err = proc.stderr.read() if proc.stderr else b""
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"Worker {worker_id} FFmpeg error ({ret}): {err.decode('utf-8', errors='replace')}")
    return (worker_id, f_end - f_start)


def build_contact_sheet(mp4_path: Path, sheet_path: Path, cols: int = 4, rows: int = 3) -> None:
    cap = cv2.VideoCapture(str(mp4_path))
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 60.0
    total = cols * rows
    thumb_w, thumb_h = 360, 640
    pad = 16
    canvas = Image.new("RGB", (cols * thumb_w + (cols + 1) * pad, rows * thumb_h + (rows + 1) * pad), (12, 14, 22))
    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype("consola.ttf", 22)
    except Exception:
        font = ImageFont.load_default()

    for i in range(total):
        frac = (i + 0.5) / total if i < total - 1 else 0.975
        f_idx = min(max(0, int(frac * frame_count)), max(0, frame_count - 1))
        cap.set(cv2.CAP_PROP_POS_FRAMES, f_idx)
        ok, bgr = cap.read()
        if not ok:
            continue
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        pil_im = Image.fromarray(rgb).resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        r, c = divmod(i, cols)
        x = pad + c * (thumb_w + pad)
        y = pad + r * (thumb_h + pad)
        canvas.paste(pil_im, (x, y))
        ts = f_idx / fps
        label = f"#{i+1:02d}  {ts:05.2f}s"
        draw.rectangle([x + 10, y + 10, x + 168, y + 42], fill=(10, 12, 20))
        draw.text((x + 18, y + 15), label, fill=(255, 213, 79), font=font)

    cap.release()
    sheet_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(str(sheet_path), quality=92)


def main() -> None:
    parser = argparse.ArgumentParser(description="Render 60fps 1080x1920 3D Code Lyric Video from HTML scene.")
    parser.add_argument("--html", required=True, help="Path to index.html built from template.html")
    parser.add_argument("--audio", default=None, help="Optional song audio file (.mp3/.wav/.m4a)")
    parser.add_argument("--out", required=True, help="Output .mp4 path")
    parser.add_argument("--width", type=int, default=1080)
    parser.add_argument("--height", type=int, default=1920)
    parser.add_argument("--fps", type=int, default=60)
    parser.add_argument("--workers", type=int, default=min(4, max(1, (os.cpu_count() or 4) // 2)))
    parser.add_argument("--duration", type=float, default=None, help="Override video duration in seconds")
    parser.add_argument("--sheet", default=None, help="Optional output path for _verify_sheet.jpg")
    parser.add_argument("--stills", default=None, help="Comma-separated timestamps (s) to render still PNGs only, then exit")
    args = parser.parse_args()

    html_path = Path(args.html).resolve()
    if not html_path.exists():
        raise FileNotFoundError(f"HTML file not found: {html_path}")

    out_mp4 = Path(args.out).resolve()
    out_mp4.parent.mkdir(parents=True, exist_ok=True)

    url = html_path.as_uri() + "?clean=1"
    t0 = time.perf_counter()

    with sync_playwright() as p:
        browser = p.chromium.launch(args=BROWSER_ARGS)
        page = browser.new_page(viewport={"width": args.width, "height": args.height}, device_scale_factor=1)
        page.goto(url, wait_until="networkidle")
        page.wait_for_function("() => window.__READY === true", timeout=15000)

        meta = page.evaluate("() => window.getSceneMeta()")
        duration = float(args.duration if args.duration is not None else meta["duration"])
        keystrokes = meta.get("terminalKeystrokes", [])

        if args.stills:
            stills_dir = out_mp4.parent / "stills"
            stills_dir.mkdir(parents=True, exist_ok=True)
            for idx, raw_t in enumerate(args.stills.split(",")):
                ts = float(raw_t.strip())
                page.evaluate(f"window.renderFrame({ts})")
                still_file = stills_dir / f"still_{idx:02d}_{ts:.2f}s.png"
                page.screenshot(path=str(still_file), type="png")
                print(f"Saved still -> {still_file}", flush=True)
            browser.close()
            return
        browser.close()

    total_frames = max(1, int(round(duration * args.fps)))
    workers = max(1, min(args.workers, total_frames // 30 or 1))
    print(f"Rendering {total_frames} frames ({duration:.2f}s @ {args.fps} fps, {args.width}x{args.height}) across {workers} D3D11 GPU workers...", flush=True)

    part_files: list[Path] = []
    tasks = []
    chunk_size = math.ceil(total_frames / workers)
    for w_idx in range(workers):
        f0 = w_idx * chunk_size
        f1 = min(total_frames, (w_idx + 1) * chunk_size)
        if f0 >= f1:
            break
        part_path = out_mp4.parent / f"_chunk_{w_idx:02d}.mp4"
        part_files.append(part_path)
        tasks.append((w_idx, url, args.width, args.height, args.fps, f0, f1, str(part_path)))

    with ProcessPoolExecutor(max_workers=len(tasks)) as pool:
        futs = [pool.submit(render_chunk_worker, *tk) for tk in tasks]
        for fut in as_completed(futs):
            wid, count = fut.result()
            elapsed = time.perf_counter() - t0
            print(f"  Chunk #{wid} finished ({count} frames, {elapsed:.1f}s elapsed)", flush=True)

    concat_txt = out_mp4.parent / "_chunks_concat.txt"
    concat_lines = [f"file '{pf.as_posix()}'" for pf in part_files]
    concat_txt.write_text("\n".join(concat_lines), encoding="utf-8")

    sfx_wav = out_mp4.parent / "_terminal_clicks.wav"
    has_sfx = len(keystrokes) > 0
    if has_sfx:
        synthesize_terminal_clicks(duration, keystrokes, sfx_wav)

    mux_cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "concat", "-safe", "0",
        "-i", str(concat_txt),
    ]

    if args.audio and Path(args.audio).exists():
        mux_cmd += ["-i", str(Path(args.audio).resolve())]
        if has_sfx:
            mux_cmd += [
                "-i", str(sfx_wav),
                "-filter_complex", "[1:a][2:a]amix=inputs=2:duration=first:dropout_transition=0:weights='1 0.85'[aout]",
                "-map", "0:v:0",
                "-map", "[aout]",
            ]
        else:
            mux_cmd += ["-map", "0:v:0", "-map", "1:a:0"]
        mux_cmd += ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest"]
    elif has_sfx:
        mux_cmd += ["-i", str(sfx_wav), "-map", "0:v:0", "-map", "1:a:0", "-c:a", "aac", "-b:a", "192k"]

    mux_cmd += ["-c:v", "copy", "-movflags", "+faststart", str(out_mp4)]
    subprocess.run(mux_cmd, check=True)

    # Clean temporary chunks
    concat_txt.unlink(missing_ok=True)
    sfx_wav.unlink(missing_ok=True)
    for pf in part_files:
        pf.unlink(missing_ok=True)

    sheet_out = Path(args.sheet).resolve() if args.sheet else (out_mp4.parent / "_verify_sheet.jpg")
    build_contact_sheet(out_mp4, sheet_out)
    total_sec = time.perf_counter() - t0
    eff_fps = total_frames / max(0.001, total_sec)
    print(f"Done in {total_sec:.1f}s ({eff_fps:.1f} effective fps) -> {out_mp4}", flush=True)
    print(f"Verification sheet -> {sheet_out}", flush=True)


if __name__ == "__main__":
    main()
