#!/usr/bin/env python
"""Extract word-level vocal timestamps with Whisper, auto-tighten post-pause vocal onsets, and score best chorus/hook windows."""

import argparse
import collections
import difflib
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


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


def normalize_token(word: str) -> str:
    return re.sub(r"[^a-z0-9']+", "", word.lower())


def compute_vocal_rms_envelope(audio_path: Path, sr: int = 16000, hop_ms: int = 20) -> tuple[np.ndarray, float]:
    """Compute 20ms vocal-band (320-3400 Hz) RMS energy envelope to snap post-pause word starts."""
    raw = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(audio_path), "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"],
    )
    samples = np.frombuffer(raw, dtype=np.float32)
    if samples.size == 0:
        return np.zeros(1, dtype=np.float32), hop_ms / 1000.0

    try:
        from scipy.signal import butter, filtfilt
        b, a = butter(4, [320.0 / (sr * 0.5), 3400.0 / (sr * 0.5)], btype="band")
        filtered = filtfilt(b, a, samples)
    except Exception:
        filtered = samples

    hop = int(sr * hop_ms / 1000)
    n_frames = max(1, (len(filtered) - hop) // hop)
    frames = np.lib.stride_tricks.sliding_window_view(filtered[: n_frames * hop], hop)[::hop]
    rms = np.sqrt(np.mean(frames.astype(np.float32) ** 2, axis=1))
    return rms, hop_ms / 1000.0


def tighten_post_pause_onsets(words: list[dict], rms: np.ndarray, hop_sec: float) -> list[dict]:
    """Trim leading silence when Whisper stretches a post-pause word's start backward across a breath."""
    if not words or rms.size < 4:
        return words

    for idx, w in enumerate(words):
        dur = w["end"] - w["start"]
        prev_end = words[idx - 1]["end"] if idx > 0 else 0.0
        # Check words that span >0.65s right after previous word or at start of clip
        if dur < 0.65 and idx > 0:
            continue
        if idx > 0 and (w["start"] - prev_end) > 0.35 and dur < 0.85:
            continue

        i0 = max(0, int(w["start"] / hop_sec))
        i1 = min(len(rms), int(w["end"] / hop_sec))
        if i1 - i0 < 6:
            continue

        window = rms[i0:i1]
        peak = float(np.max(window))
        floor = float(np.percentile(window, 20))
        if peak <= 1e-4 or peak < floor * 1.65:
            continue

        thresh = floor + 0.36 * (peak - floor)
        above = np.where(window >= thresh)[0]
        if above.size > 0 and above[0] >= 3:
            new_start = round((i0 + max(0, int(above[0]) - 1)) * hop_sec, 3)
            if new_start < w["end"] - 0.12:
                w["start"] = new_start

    return words


def parse_reference_lyrics(lyrics_path: Path) -> list[list[str]]:
    lines: list[list[str]] = []
    for raw in lyrics_path.read_text(encoding="utf-8").splitlines():
        stripped = raw.strip()
        if not stripped or stripped.startswith("#") or (stripped.startswith("[") and stripped.endswith("]")):
            continue
        tokens = [tok for tok in re.split(r"\s+", stripped) if normalize_token(tok)]
        if tokens:
            lines.append(tokens)
    return lines


def enforce_strict_monotonic_and_lead(lines: list[dict], duration: float, lead_sec: float = 0.045) -> list[dict]:
    """Guarantee 100% monotonic non-overlapping timestamps + subtle pre-attack lead so typing never lags behind voice."""
    flat = [w for ln in lines for w in ln["words"]]
    prev_end = 0.08
    for idx, w in enumerate(flat):
        s = max(prev_end, round(float(w["start"]) - lead_sec, 3))
        e = max(round(s + 0.06, 3), round(float(w["end"]), 3))
        if idx + 1 < len(flat):
            next_s = float(flat[idx + 1]["start"]) - lead_sec
            if next_s > s + 0.06:
                e = min(e, round(next_s, 3))
        e = min(round(duration - 0.10, 3), max(round(s + 0.06, 3), e))
        w["start"] = s
        w["end"] = e
        prev_end = e

    for ln in lines:
        if ln["words"]:
            ln["start"] = ln["words"][0]["start"]
            ln["end"] = ln["words"][-1]["end"]
    return lines


def align_to_lrc_anchors(whisper_words: list[dict], lrc_anchors: list[dict], duration: float) -> list[dict]:
    """
    Align each official LRC line strictly inside its own [start, end] time window!
    Eliminates multi-second cross-line drift, vocal lag, and backwards time jumps.
    """
    aligned_lines: list[dict] = []
    line_idx = 0

    for anc in lrc_anchors:
        raw_text = anc.get("text", "").strip()
        tokens = [tok for tok in re.split(r"\s+", raw_text) if normalize_token(tok)]
        if not tokens:
            continue
        win_s = max(0.08, float(anc["start"]))
        win_e = min(duration - 0.12, max(win_s + 0.35, float(anc["end"])))

        # Gather Whisper words whose midpoint falls near [win_s - 0.45, win_e + 0.40]
        local_w = [
            w for w in whisper_words
            if (win_s - 0.45) <= ((w["start"] + w["end"]) * 0.5) <= (win_e + 0.40)
        ]

        if local_w:
            sub_lines = align_to_reference(local_w, [tokens], win_e)
            words = sub_lines[0]["words"]
            # Clamp strictly to [win_s - 0.25, win_e + 0.25] so no word escapes its line window
            lo = max(0.08, win_s - 0.25)
            hi = min(duration - 0.12, win_e + 0.25)
            for w in words:
                w["start"] = round(min(hi - 0.06, max(lo, float(w["start"]))), 3)
                w["end"] = round(min(hi, max(w["start"] + 0.06, float(w["end"]))), 3)
        else:
            # Distribute evenly across the LRC line's singing span (~78% of window)
            span = max(0.25, (win_e - win_s) * 0.78)
            cnt = len(tokens)
            words = []
            for k, tok in enumerate(tokens):
                s = round(win_s + span * (k / cnt), 3)
                e = round(win_s + span * ((k + 1) / cnt), 3)
                words.append({
                    "word": tok,
                    "clean": normalize_token(tok),
                    "start": s,
                    "end": max(round(s + 0.06, 3), e),
                })

        # Split long lines (>6 words) into balanced <=6-word clauses keeping exact word timings
        max_w = 6
        idx = 0
        while idx < len(words):
            rem = len(words) - idx
            if rem <= max_w:
                chunk = words[idx:]
                idx = len(words)
            else:
                split_at = min(max_w, max(3, (rem + 1) // 2))
                for p in range(2, min(max_w, rem - 1)):
                    if words[idx + p - 1]["word"].endswith((",", ";", ":")):
                        split_at = p
                        break
                chunk = words[idx : idx + split_at]
                idx += split_at

            aligned_lines.append({
                "line_index": line_idx,
                "text": " ".join(x["word"] for x in chunk),
                "start": chunk[0]["start"],
                "end": chunk[-1]["end"],
                "words": chunk,
            })
            line_idx += 1

    return aligned_lines


def align_to_reference(whisper_words: list[dict], ref_lines: list[list[str]], duration: float) -> list[dict]:
    flat_ref: list[tuple[int, int, str]] = []
    for line_idx, tokens in enumerate(ref_lines):
        for tok_idx, tok in enumerate(tokens):
            flat_ref.append((line_idx, tok_idx, tok))

    w_norm = [normalize_token(w["word"]) for w in whisper_words]
    r_norm = [normalize_token(item[2]) for item in flat_ref]

    matcher = difflib.SequenceMatcher(None, r_norm, w_norm, autojunk=False)
    mapped: list[dict | None] = [None] * len(flat_ref)

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            for offset in range(i2 - i1):
                w = whisper_words[j1 + offset]
                mapped[i1 + offset] = {"start": w["start"], "end": w["end"]}
        elif tag == "replace" and (i2 - i1) > 0 and (j2 - j1) > 0:
            t_start = whisper_words[j1]["start"]
            t_end = whisper_words[j2 - 1]["end"]
            span = max(0.08, t_end - t_start)
            count = i2 - i1
            for k in range(count):
                s = round(t_start + (span * k / count), 3)
                e = round(t_start + (span * (k + 1) / count), 3)
                mapped[i1 + k] = {"start": s, "end": max(round(s + 0.05, 3), e)}

    n = len(flat_ref)
    idx = 0
    while idx < n:
        if mapped[idx] is not None:
            idx += 1
            continue
        end_missing = idx
        while end_missing < n and mapped[end_missing] is None:
            end_missing += 1
        prev_end = mapped[idx - 1]["end"] if idx > 0 and mapped[idx - 1] else (whisper_words[0]["start"] if whisper_words else 0.5)
        next_start = mapped[end_missing]["start"] if end_missing < n and mapped[end_missing] else (whisper_words[-1]["end"] if whisper_words else max(1.0, duration - 1.0))
        if next_start <= prev_end:
            next_start = prev_end + 0.18 * (end_missing - idx)
        gap = next_start - prev_end
        count = end_missing - idx
        for k in range(count):
            s = round(prev_end + gap * (k / count), 3)
            e = round(prev_end + gap * ((k + 1) / count), 3)
            mapped[idx + k] = {"start": s, "end": max(round(s + 0.05, 3), e)}
        idx = end_missing

    aligned_lines: list[dict] = []
    cursor = 0
    for line_idx, tokens in enumerate(ref_lines):
        line_words = []
        for tok in tokens:
            slot = mapped[cursor]
            line_words.append({
                "word": tok,
                "clean": normalize_token(tok),
                "start": slot["start"],
                "end": slot["end"],
            })
            cursor += 1
        aligned_lines.append({
            "line_index": line_idx,
            "text": " ".join(tokens),
            "start": line_words[0]["start"],
            "end": line_words[-1]["end"],
            "words": line_words,
        })
    return aligned_lines


def group_whisper_lines(whisper_words: list[dict], pause_threshold: float = 0.42, max_words_per_line: int = 7) -> list[dict]:
    if not whisper_words:
        return []
    lines: list[list[dict]] = []
    current: list[dict] = []
    for w in whisper_words:
        if current:
            gap = w["start"] - current[-1]["end"]
            if gap >= pause_threshold or len(current) >= max_words_per_line:
                lines.append(current)
                current = []
        current.append({
            "word": w["word"],
            "clean": normalize_token(w["word"]),
            "start": w["start"],
            "end": w["end"],
        })
    if current:
        lines.append(current)

    return [
        {
            "line_index": idx,
            "text": " ".join(x["word"] for x in grp),
            "start": grp[0]["start"],
            "end": grp[-1]["end"],
            "words": grp,
        }
        for idx, grp in enumerate(lines)
    ]


def score_hook_candidates(lines: list[dict], rms: np.ndarray, hop_sec: float, duration: float, window_sec: float = 48.0) -> list[dict]:
    """Rank the top 3 chorus / hook / emotional climax segments across a full song."""
    if not lines:
        return []

    # Count repeated n-grams across lines to detect Chorus / Reff
    trigrams: collections.Counter[str] = collections.Counter()
    line_ngrams: list[set[str]] = []
    for ln in lines:
        toks = [w["clean"] for w in ln["words"] if w["clean"]]
        ng = {" ".join(toks[k : k + 3]) for k in range(max(0, len(toks) - 2))}
        if not ng and toks:
            ng = {" ".join(toks)}
        line_ngrams.append(ng)
        for g in ng:
            trigrams[g] += 1

    candidates = []
    for i, ln in enumerate(lines):
        t0 = max(0.0, ln["start"] - 0.5)
        if t0 + 28.0 > duration:
            break
        t1 = min(duration, t0 + window_sec)
        win_lines = [lines[j] for j in range(i, len(lines)) if lines[j]["end"] <= t1]
        if len(win_lines) < 3:
            continue

        rep_score = sum(
            sum(1.0 for g in line_ngrams[j] if trigrams[g] >= 2)
            for j in range(i, i + len(win_lines))
        )
        r0 = max(0, int(t0 / hop_sec))
        r1 = min(len(rms), int(t1 / hop_sec))
        energy = float(np.mean(rms[r0:r1])) if r1 > r0 else 0.0
        word_density = sum(len(x["words"]) for x in win_lines) / max(1.0, t1 - t0)

        total_score = rep_score * 2.2 + energy * 18.0 + min(3.2, word_density) * 0.9
        candidates.append({
            "start": round(t0, 2),
            "end": round(t1, 2),
            "duration": round(t1 - t0, 2),
            "score": round(total_score, 3),
            "preview_lyrics": " / ".join(x["text"] for x in win_lines[:5]),
        })

    candidates.sort(key=lambda c: c["score"], reverse=True)
    top: list[dict] = []
    for c in candidates:
        if all(abs(c["start"] - prev["start"]) >= 22.0 for prev in top):
            top.append(c)
            if len(top) >= 3:
                break
    return top


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract word-level song timestamps with Whisper + vocal onset lock + hook finder.")
    parser.add_argument("audio", help="Path to input song audio (.mp3/.wav/.m4a/.mp4)")
    parser.add_argument("--lyrics", default=None, help="Optional ground-truth lyrics .txt file (one lyric phrase per line)")
    parser.add_argument("--lrc-anchors", default=None, help="Optional JSON file of [{text, start, end}] LRC line time windows")
    parser.add_argument("--model", default="turbo", help="Whisper model name (default: turbo)")
    parser.add_argument("--language", default=None, help="Language code e.g. en, id (default: auto-detect)")
    parser.add_argument("--discover-hooks", action="store_true", help="Rank top 3 chorus/hook/climax 48s windows across full song")
    parser.add_argument("--output", required=True, help="Output timing.json path")
    args = parser.parse_args()

    audio_path = Path(args.audio).resolve()
    if not audio_path.exists():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    duration = probe_duration(audio_path)
    rms, hop_sec = compute_vocal_rms_envelope(audio_path)

    import whisper
    print(f"[1/3] Loading Whisper model '{args.model}'...", flush=True)
    model = whisper.load_model(args.model)

    decode_opts = {
        "word_timestamps": True,
        "condition_on_previous_text": False,
        "compression_ratio_threshold": None,
        "logprob_threshold": None,
        "no_speech_threshold": 0.90,
    }
    if args.language:
        decode_opts["language"] = args.language

    print(f"[2/3] Transcribing '{audio_path.name}' ({duration:.2f}s)...", flush=True)
    result = model.transcribe(str(audio_path), **decode_opts)

    raw_words: list[dict] = []
    for seg in result.get("segments", []):
        for w in seg.get("words", []):
            txt = w.get("word", "").strip()
            if not txt or not normalize_token(txt):
                continue
            s = round(max(0.0, float(w["start"])), 3)
            e = round(max(s + 0.04, float(w["end"])), 3)
            raw_words.append({"word": txt, "start": s, "end": e})

    raw_words = tighten_post_pause_onsets(raw_words, rms, hop_sec)
    print(f"[3/3] Extracted & onset-locked {len(raw_words)} vocal words.", flush=True)

    if args.lrc_anchors and Path(args.lrc_anchors).exists():
        anchors = json.loads(Path(args.lrc_anchors).read_text(encoding="utf-8"))
        lines = align_to_lrc_anchors(raw_words, anchors, duration)
        flat_aligned = [w for ln in lines for w in ln["words"]]
        tighten_post_pause_onsets(flat_aligned, rms, hop_sec)
        lines = enforce_strict_monotonic_and_lead(lines, duration)
    elif args.lyrics:
        ref_lines = parse_reference_lyrics(Path(args.lyrics).resolve())
        lines = align_to_reference(raw_words, ref_lines, duration)
        flat_aligned = [w for ln in lines for w in ln["words"]]
        tighten_post_pause_onsets(flat_aligned, rms, hop_sec)
        lines = enforce_strict_monotonic_and_lead(lines, duration)
    else:
        lines = group_whisper_lines(raw_words)
        lines = enforce_strict_monotonic_and_lead(lines, duration)

    hook_candidates = score_hook_candidates(lines, rms, hop_sec, duration) if args.discover_hooks else []

    payload = {
        "audio_file": str(audio_path),
        "duration": duration,
        "detected_language": result.get("language", args.language or "unknown"),
        "raw_word_count": len(raw_words),
        "recommended_hooks": hook_candidates,
        "lines": lines,
        "raw_words": raw_words,
    }

    out_path = Path(args.output).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved timing manifest -> {out_path}", flush=True)


if __name__ == "__main__":
    main()
