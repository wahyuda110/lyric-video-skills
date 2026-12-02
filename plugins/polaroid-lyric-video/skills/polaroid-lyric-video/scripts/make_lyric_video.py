#!/usr/bin/env python
"""
One-Shot Zero-AI-Quota 60fps 3D Lyric Video Generator (Coding, Ink, Polaroid).
Runs the entire pipeline in ONE command on your PC (0% AI tokens when run from CLI,
or ~90% fewer AI tokens when invoked in 1 turn from Claude Code / Gemini CLI / Antigravity):
  1. Download audio + YouTube Most-Replayed heatmap (yt-dlp)
  2. Fetch credible official lyrics + synced LRC (LRCLIB.net)
  3. Auto-select the #1 Hook / Chorus / Emotional Climax (or custom --start/--end)
  4. Lock millisecond word-level vocal timestamps (Whisper + 20ms RMS onset)
  5. Compile guaranteed-fit 3D WebGL2 scene (Coding <=42 chars/line, Ink spiral notebook, Polaroid)
  6. Render 1080x1920 60fps MP4 across parallel GPU workers
"""

import argparse
import difflib
import json
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


AUTOCOMPLETE_SIBLINGS = {
    "forever": ["forever", "forgive", "forget"],
    "together": ["together", "tonight", "touch"],
    "whenever": ["whenever", "wherever", "whisper"],
    "wherever": ["wherever", "whenever", "wander"],
    "another": ["another", "anywhere", "always"],
    "already": ["already", "always", "alone"],
    "someone": ["someone", "someday", "somewhere"],
    "stronger": ["stronger", "stranger", "staying"],
    "explain": ["explain", "escape", "embrace"],
    "complicated": ["complicated", "connected", "confessed"],
    "things": ["things", "thoughts", "thrill"],
    "lonely": ["lonely", "longing", "loving"],
    "scared": ["scared", "scarred", "staying"],
    "memories": ["memories", "moments", "midnight"],
    "heart": ["heart", "healing", "holding"],
    "always": ["always", "already", "another"],
    "nothing": ["nothing", "nowhere", "never"],
    "everything": ["everything", "everyone", "everywhere"],
    "everywhere": ["everywhere", "everything", "eternal"],
    "window": ["window", "whisper", "wonder"],
    "shadow": ["shadow", "shimmer", "silence"],
    "broken": ["broken", "breathing", "burning"],
    "falling": ["falling", "fading", "finding"],
}

JS_KEYWORDS = {
    "if", "in", "do", "for", "new", "try", "let", "var", "not", "and", "but",
    "so", "no", "dont", "cant", "wont", "never", "even", "while", "with", "from",
}


def clean_song_metadata(raw_title: str | None, raw_artist: str | None) -> tuple[str, str]:
    title = (raw_title or "Untitled Song").replace("â€“", "-").replace("—", "-").replace("–", "-")
    artist = (raw_artist or "").replace(" - Topic", "").strip()

    # Remove bracketed noise like (Official Video), [Lyrics], etc., while keeping Acoustic if useful
    is_acoustic = bool(re.search(r"\bacoustic\b", title, flags=re.I))
    title_clean = re.sub(r"[\(\[][^\)\]]*(official|video|audio|lyric|visualizer|hd|4k|mv)[^\)\]]*[\)\]]", "", title, flags=re.I)
    title_clean = re.sub(r"\s+", " ", title_clean).strip(" -|")

    if " - " in title_clean:
        parts = title_clean.split(" - ", 1)
        # Always prefer "Artist - Track" from video title over YouTube uploader/record-label channel name
        artist = parts[0].strip()
        track = parts[1].strip()
    else:
        track = title_clean

    # Strip feat/ft from track name for cleaner lookup, keep main artist
    feat_m = re.search(r"[\(\[]?(?:feat\.?|ft\.?)\s+([^\)\]]+)[\)\]]?", track, flags=re.I)
    if feat_m and feat_m.group(1).strip().lower() not in artist.lower():
        feat_artist = feat_m.group(1).strip()
        if len(artist) + len(feat_artist) < 32:
            artist = f"{artist} & {feat_artist}" if artist else feat_artist
    track_core = re.sub(r"[\(\[]?(?:feat\.?|ft\.?)\s+[^\)\]]+[\)\]]?", "", track, flags=re.I)
    track_core = re.sub(r"[\(\[]\s*acoustic(?:\s+version)?\s*[\)\]]", "", track_core, flags=re.I).strip(" -")
    if is_acoustic and "acoustic" not in track_core.lower():
        track_query = f"{track_core} Acoustic"
    else:
        track_query = track_core

    return (artist or "Unknown Artist", track_core or "Song"), track_query


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:42].strip("-") or "lyric-video"


def to_camel_case(text: str) -> str:
    words = [w for w in re.findall(r"[a-zA-Z0-9]+", text) if w]
    if not words:
        return "playSong"
    first = words[0].lower()
    if first[0].isdigit():
        first = "song" + first
    rest = [w.capitalize() for w in words[1:4]]
    out = first + "".join(rest)
    return out[:22]


def clean_code_ident(word: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9]", "", word).lower()
    return cleaned or "x"


def find_plugin_root(script_path: Path, style: str) -> Path:
    """Locate the target style's skill folder whether called from repo root, plugin dir, or ~/.gemini/skills."""
    style_to_pkg = {
        "coding": "code-lyric-video",
        "ink": "ink-lyric-video",
        "polaroid": "polaroid-lyric-video",
    }
    pkg = style_to_pkg[style]
    here = script_path.resolve().parent

    candidates = [
        here.parent,  # if inside <skill>/scripts/make_lyric_video.py and pkg matches
        here.parent.parent.parent / pkg / "skills" / pkg,  # plugins/<pkg>/skills/<pkg>
        here.parent.parent / pkg,  # skills/<pkg>
        here / "plugins" / pkg / "skills" / pkg,  # repo root
        here / "skills" / pkg,  # repo root
        Path.home() / ".gemini" / "config" / "plugins" / pkg / "skills" / pkg,
        Path.home() / ".gemini" / "skills" / pkg,
        Path.home() / ".claude" / "skills" / pkg,
        Path.home() / ".agents" / "skills" / pkg,
    ]
    for c in candidates:
        if (c / "assets" / "template.html").exists() and pkg in str(c).replace("_", "-"):
            return c
    raise FileNotFoundError(f"Could not find skill directory for style '{style}' ({pkg}).")


def split_long_lyric_line(text: str, max_words: int = 6) -> list[str]:
    words = [w for w in text.strip().split() if w]
    if len(words) <= max_words:
        return [" ".join(words)] if words else []
    # Split near comma or midpoint
    for i in range(2, len(words) - 1):
        if words[i - 1].endswith((",", ";", ":")):
            return [" ".join(words[:i])] + split_long_lyric_line(" ".join(words[i:]), max_words)
    mid = max(3, min(max_words, (len(words) + 1) // 2))
    return [" ".join(words[:mid])] + split_long_lyric_line(" ".join(words[mid:]), max_words)


PURE_VOCABLES = {
    "ooh", "ah", "ahh", "oh", "ohh", "whoa", "woah", "la", "na", "mm", "mmm", "uh", "huh", "hey", "yeah",
}


def clean_sung_line(raw_text: str) -> str:
    """Strip backing-vocal parentheticals like '(it's the old love)' and drop pure vocable ad-lib lines."""
    txt = re.sub(r"\([^\)]*\)", " ", raw_text or "")
    txt = re.sub(r"\[[^\]]*\]", " ", txt)
    txt = re.sub(r"\s+", " ", txt).strip()
    if not txt:
        return ""
    alpha_tokens = [w for w in re.split(r"[\s\-]+", re.sub(r"[^a-zA-Z\s\-]", "", txt.lower())) if w]
    if not alpha_tokens:
        return ""
    if all(w in PURE_VOCABLES for w in alpha_tokens):
        return ""
    return txt


def score_lrc_windows(
    synced_lines: list[dict],
    song_dur: float,
    heatmap_wins: list[dict],
    target_sing_dur: float = 44.0,
) -> list[dict]:
    """Rank 42-48s singing windows using YouTube Most-Replayed + Chorus Repetition + Lyrical Density."""
    valid = []
    for ln in synced_lines:
        ct = clean_sung_line(ln.get("text", ""))
        if ct and float(ln["time"]) < song_dur - 4.0:
            valid.append({"time": float(ln["time"]), "text": ct})
    if len(valid) < 4:
        return []

    line_counts: dict[str, int] = {}
    for ln in valid:
        norm = re.sub(r"[^a-z0-9 ]", "", ln["text"].lower()).strip()
        if len(norm) >= 8:
            line_counts[norm] = line_counts.get(norm, 0) + 1

    candidates = []
    for idx, start_ln in enumerate(valid):
        t0 = max(0.0, float(start_ln["time"]) - 0.55)
        if t0 + 28.0 > song_dur:
            break
        # End cleanly after the last line whose start is within t0 + target_sing_dur
        end_idx = idx
        while end_idx + 1 < len(valid) and float(valid[end_idx + 1]["time"]) <= t0 + target_sing_dur - 2.6:
            end_idx += 1
        if end_idx - idx < 4:
            continue

        # Estimate end of end_idx line using next line start or +3.4s
        if end_idx + 1 < len(valid):
            next_t = float(valid[end_idx + 1]["time"])
            t1 = min(song_dur, min(float(valid[end_idx]["time"]) + 4.2, next_t - 0.08))
        else:
            t1 = min(song_dur, float(valid[end_idx]["time"]) + 4.2)

        sing_span = t1 - t0
        if sing_span < 30.0 or sing_span > 53.0:
            continue

        win_lines = valid[idx : end_idx + 1]
        # Skip candidate only if its very first line is followed by a >7.5s multi-bar instrumental gap
        if len(win_lines) >= 2 and (float(win_lines[1]["time"]) - float(win_lines[0]["time"])) > 7.5:
            continue
        words_total = sum(len(x["text"].split()) for x in win_lines)
        if words_total < 32:
            continue

        # Penalize windows with dead >9s instrumental/drop gaps in the middle of lyrics
        max_gap = max(
            (float(win_lines[k + 1]["time"]) - float(win_lines[k]["time"]) for k in range(len(win_lines) - 1)),
            default=0.0,
        )
        gap_penalty = -28.0 if max_gap > 9.5 else 0.0

        rep_score = sum(
            min(3, line_counts.get(re.sub(r"[^a-z0-9 ]", "", x["text"].lower()).strip(), 1)) - 1
            for x in win_lines
            if len(x["text"].split()) >= 4 and "..." not in x["text"]
        )

        # Overlap with YouTube Most Replayed windows (discount 0.0s auto-play start spike)
        hm_bonus = 0.0
        for hw in heatmap_wins:
            hw_s = float(hw["start"])
            weight = 0.45 if hw_s < 4.0 else 1.0
            ov = max(0.0, min(t1, float(hw["end"])) - max(t0, hw_s))
            hm_bonus = max(hm_bonus, (ov / max(1.0, sing_span)) * float(hw.get("score", 0.5)) * 42.0 * weight)

        pos_bonus = 10.0 if 0.14 <= (t0 / max(1.0, song_dur)) <= 0.72 else (-6.0 if t0 < 5.0 else 0.0)
        total_score = hm_bonus + rep_score * 3.6 + min(words_total, 115) * 0.25 + pos_bonus + gap_penalty

        candidates.append({
            "start": round(t0, 2),
            "end": round(t1, 2),
            "score": round(total_score, 3),
            "lines": [x["text"] for x in win_lines],
            "preview": " / ".join(x["text"] for x in win_lines[:4]),
        })

    candidates.sort(key=lambda c: c["score"], reverse=True)
    picked: list[dict] = []
    for c in candidates:
        if all(abs(c["start"] - p["start"]) >= 24.0 for p in picked):
            picked.append(c)
            if len(picked) >= 3:
                break
    return picked


def make_autocomplete_options(word_clean: str) -> list[str]:
    if word_clean in AUTOCOMPLETE_SIBLINGS:
        return AUTOCOMPLETE_SIBLINGS[word_clean]
    prefix = word_clean[: max(3, min(4, len(word_clean) - 2))]
    pool = ["always", "another", "already", "forever", "together", "memories", "tonight", "whisper", "shadow", "staying"]
    alts = [w for w in pool if w != word_clean and w.startswith(prefix[:1])][:2]
    while len(alts) < 2:
        alts.append(pool[len(alts)])
    return [word_clean, alts[0], alts[1]]


def format_clause_to_ts_tokens(words: list[dict], indent: int, mode: str = "call") -> list[dict]:
    """
    Convert chronological sung words into idiomatic TypeScript tokens strictly <= 42 chars!
    Modes: 'while', 'if', 'return', 'call'
    """
    n = len(words)
    tokens: list[dict] = []

    if mode == "while":
        tokens.append({"text": "while ", "kind": "kw"})
        tokens.append({"text": "(", "kind": "punc"})
    elif mode == "if":
        tokens.append({"text": "if ", "kind": "kw"})
        tokens.append({"text": "(", "kind": "punc"})
    elif mode == "return":
        tokens.append({"text": "return ", "kind": "kw"})

    if n == 1:
        w0 = words[0]
        tokens.append({"text": clean_code_ident(w0["word"]), "kind": "prop", "start": w0["start"], "end": w0["end"]})
    elif n == 2:
        w0, w1 = words[0], words[1]
        tokens.append({"text": clean_code_ident(w0["word"]), "kind": "fn", "start": w0["start"], "end": w0["end"]})
        tokens.append({"text": "(", "kind": "punc"})
        tokens.append({"text": clean_code_ident(w1["word"]), "kind": "str", "quote": True, "start": w1["start"], "end": w1["end"]})
        tokens.append({"text": ")", "kind": "punc"})
    else:
        w0, w1 = words[0], words[1]
        id0 = clean_code_ident(w0["word"])
        id1 = clean_code_ident(w1["word"])
        tokens.append({"text": id0, "kind": "kw" if id0 in JS_KEYWORDS else "id", "start": w0["start"], "end": w0["end"]})
        tokens.append({"text": ".", "kind": "punc"})
        tokens.append({"text": id1, "kind": "fn", "start": w1["start"], "end": w1["end"]})
        tokens.append({"text": "(", "kind": "punc"})
        args = words[2:]
        for idx, wa in enumerate(args):
            ida = clean_code_ident(wa["word"])
            is_last = idx == len(args) - 1
            if is_last and len(ida) <= 8 and mode not in ("return",):
                tok = {"text": ida, "kind": "prop" if idx % 2 == 0 else "str", "start": wa["start"], "end": wa["end"]}
                if tok["kind"] == "str":
                    tok["quote"] = True
            else:
                tok = {
                    "text": ida,
                    "kind": "kw" if ida in JS_KEYWORDS else ("prop" if is_last else "id"),
                    "start": wa["start"],
                    "end": wa["end"],
                }
            tokens.append(tok)
            if not is_last:
                tokens.append({"text": ", ", "kind": "punc"})
        tokens.append({"text": ")", "kind": "punc"})

    if mode in ("while", "if"):
        tokens.append({"text": ") {", "kind": "punc"})
    else:
        tokens.append({"text": ";", "kind": "punc"})

    return tokens


def measure_ts_line_len(indent: int, tokens: list[dict]) -> int:
    s = "  " * indent + "".join(('"' + t["text"] + '"' if t.get("quote") else t["text"]) for t in tokens)
    return len(s)


def build_coding_html(
    tpl_path: Path,
    out_html: Path,
    artist: str,
    track: str,
    aligned_lines: list[dict],
    total_dur: float,
    last_word_end: float,
) -> None:
    fn_name = to_camel_case(track)
    sec_tab = to_camel_case(artist) + ".ts"
    file_name = f"{fn_name}.ts"
    pkg_slug = slugify(artist)[:18] or "music"

    # Expand any aligned line whose formatted TypeScript width would exceed 42 chars
    clauses: list[list[dict]] = []
    for ln in aligned_lines:
        wlist = [w for w in ln.get("words", []) if clean_code_ident(w["word"])]
        if not wlist:
            continue
        test_toks = format_clause_to_ts_tokens(wlist, indent=2, mode="call")
        if measure_ts_line_len(2, test_toks) <= 42 and len(wlist) <= 6:
            clauses.append(wlist)
        else:
            mid = max(2, len(wlist) // 2)
            clauses.append(wlist[:mid])
            clauses.append(wlist[mid:])

    # Cap at ~22 sung clauses so total lines stay cleanly inside 20-28 lines
    if len(clauses) > 22:
        # Merge shortest adjacent 2-word pairs if needed
        merged: list[list[dict]] = []
        i = 0
        while i < len(clauses):
            if i + 1 < len(clauses) and len(clauses[i]) + len(clauses[i + 1]) <= 5 and len(clauses) - len(merged) > 18:
                cand = clauses[i] + clauses[i + 1]
                if measure_ts_line_len(2, format_clause_to_ts_tokens(cand, 2, "call")) <= 41:
                    merged.append(cand)
                    i += 2
                    continue
            merged.append(clauses[i])
            i += 1
        clauses = merged

    n_c = len(clauses)
    b1_end = max(2, n_c // 3)
    b2_end = max(b1_end + 2, (2 * n_c) // 3)

    first_start = clauses[0][0]["start"] if clauses else 0.5
    hdr_end = max(0.32, min(0.52, first_start - 0.02))

    code_lines: list[dict] = [
        {
            "indent": 0,
            "tokens": [
                {"text": "async ", "kind": "kw", "start": 0.06, "end": round(hdr_end * 0.38, 3)},
                {"text": "function ", "kind": "kw", "start": round(hdr_end * 0.38, 3), "end": round(hdr_end * 0.70, 3)},
                {"text": fn_name, "kind": "fn", "start": round(hdr_end * 0.70, 3), "end": round(hdr_end * 0.90, 3)},
                {"text": "() {", "kind": "punc", "start": round(hdr_end * 0.90, 3), "end": round(hdr_end, 3)},
            ],
        }
    ]

    for idx, wlist in enumerate(clauses):
        if idx == 0:
            indent, mode = 1, "while"
        elif idx < b1_end:
            indent, mode = 2, "call"
        elif idx == b1_end:
            code_lines.append({"indent": 1, "tokens": [{"text": "}", "kind": "punc"}]})
            code_lines.append({"indent": 0, "tokens": []})
            indent, mode = 1, "if"
        elif idx < b2_end:
            indent, mode = 2, "call"
        elif idx == b2_end:
            code_lines.append({"indent": 1, "tokens": [{"text": "}", "kind": "punc"}]})
            code_lines.append({"indent": 0, "tokens": []})
            indent, mode = 1, ("return" if idx == n_c - 1 else "call")
        elif idx == n_c - 1:
            indent, mode = 1, "return"
        else:
            indent, mode = 1, "call"

        toks = format_clause_to_ts_tokens(wlist, indent=indent, mode=mode)
        # Double-check hard 43-char limit; if still >43, drop quotes on strings
        if measure_ts_line_len(indent, toks) > 43:
            for t in toks:
                t.pop("quote", None)
        code_lines.append({"indent": indent, "tokens": toks})

    if n_c <= b1_end:
        code_lines.append({"indent": 1, "tokens": [{"text": "}", "kind": "punc"}]})
    elif n_c <= b2_end:
        code_lines.append({"indent": 1, "tokens": [{"text": "}", "kind": "punc"}]})

    code_lines.append({"indent": 0, "tokens": [{"text": "}", "kind": "punc"}]})

    # Curate 4-5 IntelliSense autocomplete popups + 5-6 cyan-teal highlight pills
    last_ac_line = -5
    ac_count = 0
    hl_count = 0
    for li, cln in enumerate(code_lines):
        sung = [t for t in cln["tokens"] if "start" in t and len(t["text"]) >= 4]
        if not sung:
            continue
        # Autocomplete candidate
        if li - last_ac_line >= 4 and ac_count < 5:
            for t in sung:
                dur = float(t["end"]) - float(t["start"])
                if len(t["text"]) >= 6 and dur >= 0.25:
                    t["autocomplete"] = make_autocomplete_options(t["text"])
                    last_ac_line = li
                    ac_count += 1
                    break
        # Highlight pill on emotional payoff lines (every ~4th sung line + final return line)
        if (li % 4 == 2 or li >= len(code_lines) - 3) and hl_count < 6:
            target_tok = sung[-1]
            target_tok["highlight"] = True
            hl_count += 1

    type_start = round(last_word_end + 0.28, 2)
    type_end = round(type_start + 1.32, 2)
    output_time = round(type_end + 0.22, 2)
    pullback_start = round(output_time + 0.28, 2)

    song_data = {
        "fileName": file_name,
        "secondaryTab": sec_tab,
        "artistTitle": artist.upper()[:28],
        "breadcrumbPkg": to_camel_case(artist),
        "fnName": fn_name,
        "audioSrc": "clip.mp3",
        "duration": round(total_dur, 2),
        "pullbackStart": pullback_start,
        "terminal": {
            "promptPath": f"~/{pkg_slug}",
            "command": f"bun run {file_name}",
            "typeStart": type_start,
            "typeEnd": type_end,
            "outputTime": output_time,
            "outputText": "✓ selesai — 0 galat",
        },
        "lines": code_lines,
    }

    tpl = tpl_path.read_text(encoding="utf-8")
    replacement = "window.SONG_DATA = " + json.dumps(song_data, indent=2, ensure_ascii=False) + ";"
    html_out = re.sub(r"window\.SONG_DATA\s*=\s*window\.SONG_DATA\s*\|\|\s*\{.*?\n    \};", lambda _: replacement, tpl, flags=re.S)
    out_html.write_text(html_out, encoding="utf-8")


def build_ink_html(tpl_path: Path, out_html: Path, aligned_lines: list[dict], total_dur: float) -> None:
    ink_lines: list[dict] = []
    for idx, ln in enumerate(aligned_lines):
        words = [{"text": w["word"], "start": w["start"], "end": w["end"]} for w in ln.get("words", [])]
        if words:
            ink_lines.append({"words": words})
        if idx in (3, 7, 11) and idx < len(aligned_lines) - 2:
            ink_lines.append({"blank": True})

    ink_data = {
        "dateText": "",
        "audioSrc": "clip.mp3",
        "duration": round(total_dur, 2),
        "pullbackStart": round(max(1.0, total_dur - 3.6), 2),
        "inkColor": "#171B4A",
        "lines": ink_lines,
    }
    tpl = tpl_path.read_text(encoding="utf-8")
    replacement = "window.INK_DATA = " + json.dumps(ink_data, indent=2, ensure_ascii=False) + ";"
    html_out = re.sub(r"window\.INK_DATA\s*=\s*window\.INK_DATA\s*\|\|\s*\{.*?\n    \};", lambda _: replacement, tpl, flags=re.S)
    out_html.write_text(html_out, encoding="utf-8")


def build_polaroid_html(
    tpl_path: Path,
    out_html: Path,
    artist: str,
    track: str,
    aligned_lines: list[dict],
    total_dur: float,
) -> None:
    n = max(1, len(aligned_lines))
    c1 = max(1, n // 4)
    c2 = max(c1 + 1, n // 2)
    c3 = max(c2 + 1, (3 * n) // 4)
    groups = [aligned_lines[:c1], aligned_lines[c1:c2], aligned_lines[c2:c3], aligned_lines[c3:]]
    groups = [g for g in groups if g]

    configs = [
        ("polaroid_left", -2.3, "grave_dusk", "01 · AWAL CERITA", "cream"),
        ("polaroid_right", 2.1, "empty_chair", "02 · JEJAK WAKTU", "cream"),
        ("polaroid_left", -1.8, "unopened_letter", "03 · YANG TERSISA", "kraft"),
        ("journal_wide", 0.9, "rain_window", "04 · CATATAN AKHIR", "journal"),
    ]

    cards = []
    for gi, grp in enumerate(groups):
        layout, tilt, scene, cap, tone = configs[min(gi, len(configs) - 1)]
        if gi == len(groups) - 1:
            layout, tone = "journal_wide", "journal"
        t_first = grp[0]["words"][0]["start"]
        card_lines = []
        for li, ln in enumerate(grp):
            w_objs = []
            for wi, w in enumerate(ln["words"]):
                obj = {"text": w["word"], "start": w["start"], "end": w["end"]}
                if wi == len(ln["words"]) - 1 and li == len(grp) - 1:
                    obj["mark"] = "circle" if gi == len(groups) - 1 else "underline"
                elif wi == len(ln["words"]) - 1 and li == 0 and len(w["word"]) >= 4:
                    obj["mark"] = "highlight"
                w_objs.append(obj)
            card_lines.append({"words": w_objs})

        card = {
            "layout": layout,
            "tiltDeg": tilt,
            "photoScene": scene,
            "photoCaption": cap,
            "developStart": round(max(0.1, t_first - 0.35), 2),
            "developEnd": round(t_first + 2.2, 2),
            "paperTone": tone,
            "lines": card_lines,
        }
        if layout == "journal_wide":
            card["stampText"] = track.upper()[:18]
        cards.append(card)

    pol_data = {
        "songTitle": track.upper()[:28],
        "artistTitle": artist.upper()[:30],
        "filmLabel": "KODAK PORTRA 400",
        "audioSrc": "clip.mp3",
        "duration": round(total_dur, 2),
        "shutterFlashTime": 0.36,
        "pullbackStart": round(max(1.0, total_dur - 4.0), 2),
        "cards": cards,
    }
    tpl = tpl_path.read_text(encoding="utf-8")
    replacement = "window.POLAROID_DATA = " + json.dumps(pol_data, indent=2, ensure_ascii=False) + ";"
    html_out = re.sub(r"window\.POLAROID_DATA\s*=\s*window\.POLAROID_DATA\s*\|\|\s*\{.*?\n    \};", lambda _: replacement, tpl, flags=re.S)
    out_html.write_text(html_out, encoding="utf-8")


def fmt_mmss(sec: float) -> str:
    m = int(sec // 60)
    s = sec - m * 60
    return f"{m:02d}:{s:04.1f}"


def main() -> None:
    parser = argparse.ArgumentParser(description="One-Shot Zero-AI-Quota 60fps 3D Lyric Video Generator.")
    parser.add_argument("source", help="YouTube/music URL or path to local .mp3/.wav/.m4a/.mp4")
    parser.add_argument("--style", choices=["coding", "ink", "polaroid"], default="coding", help="Visual lyric style (default: coding)")
    parser.add_argument("--workspace", default=None, help="Parent output folder (default: F:\\Motion if exists, else cwd)")
    parser.add_argument("--title", default=None, help="Optional 'Artist - Song Title' override when using a local MP3 file")
    parser.add_argument("--slug", default=None, help="Optional custom project folder name")
    parser.add_argument("--start", type=float, default=None, help="Optional custom clip start time in seconds")
    parser.add_argument("--end", type=float, default=None, help="Optional custom clip end time in seconds")
    parser.add_argument("--whisper-model", default="turbo", help="Whisper model for word alignment (default: turbo — razor-sharp word sync)")
    parser.add_argument("--fps", type=int, default=60)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()

    skill_dir = find_plugin_root(Path(__file__), args.style)
    scripts_dir = skill_dir / "scripts"
    tpl_path = skill_dir / "assets" / "template.html"

    default_ws = Path(r"F:\Motion") if Path(r"F:\Motion").exists() else Path.cwd()
    ws_root = Path(args.workspace).resolve() if args.workspace else default_ws
    ws_root.mkdir(parents=True, exist_ok=True)

    tmp_dir = ws_root / "_tmp_auto_fetch"
    subprocess.run(
        [sys.executable, "-u", str(scripts_dir / "fetch_audio.py"), args.source, "--project-dir", str(tmp_dir)],
        check=True,
    )
    src_info = json.loads((tmp_dir / "source_info.json").read_text(encoding="utf-8"))
    raw_t = args.title or src_info.get("title")
    raw_a = None if args.title else src_info.get("artist")
    (artist, track), track_query = clean_song_metadata(raw_t, raw_a)
    song_dur = float(src_info.get("duration", 0.0))
    heatmap_wins = src_info.get("most_replayed_windows") or []

    proj_slug = args.slug or slugify(f"{artist}-{track}")
    proj_dir = ws_root / proj_slug
    if proj_dir != tmp_dir:
        proj_dir.mkdir(parents=True, exist_ok=True)
        for item in tmp_dir.iterdir():
            dst = proj_dir / item.name
            if dst.exists():
                dst.unlink()
            item.replace(dst)
        tmp_dir.rmdir()

    full_mp3 = proj_dir / "full_song.mp3"
    verified_json = proj_dir / "verified_lyrics.json"

    # Step 2: Fetch Credible Official Lyrics via LRCLIB (strip '&', '/', 'feat' so search query always hits!)
    lrc_data = {"synced_lines": [], "plain_lyrics": ""}
    fetch_lyrics_py = scripts_dir / "fetch_lyrics.py"
    if fetch_lyrics_py.exists():
        q_clean = re.sub(r"\s+", " ", re.sub(r"[&/,]+|\b(feat|ft)\b\.?", " ", f"{artist} {track_query}", flags=re.I)).strip()
        res = subprocess.run(
            [
                sys.executable, "-u", str(fetch_lyrics_py),
                "--query", q_clean,
                "--artist", artist,
                "--track", track_query,
                "--duration", str(song_dur),
                "--output", str(verified_json),
            ],
            capture_output=True, text=True, encoding="utf-8", errors="replace"
        )
        if res.returncode != 0:
            q_fallback = re.sub(r"\s+", " ", re.sub(r"[&/,]+|\b(feat|ft)\b\.?", " ", f"{artist} {track}", flags=re.I)).strip()
            subprocess.run(
                [
                    sys.executable, "-u", str(fetch_lyrics_py),
                    "--query", q_fallback,
                    "--duration", str(song_dur),
                    "--output", str(verified_json),
                ],
                capture_output=True, text=True, encoding="utf-8", errors="replace"
            )
        if verified_json.exists():
            lrc_data = json.loads(verified_json.read_text(encoding="utf-8"))
            if not args.title and lrc_data.get("artist_name") and lrc_data.get("track_name"):
                artist = lrc_data["artist_name"].strip()
                track = re.sub(r"\s*[\(\[][^\)\]]*[\)\]]", "", lrc_data["track_name"]).strip() or lrc_data["track_name"].strip()

    synced_lines = lrc_data.get("synced_lines") or []
    lrc_dur = float(lrc_data.get("duration") or 0.0)
    synced_matches_audio = len(synced_lines) >= 6 and (lrc_dur <= 0 or abs(lrc_dur - song_dur) <= 8.0)

    # Step 3: Select Best Hook / Chorus Window
    alt_windows: list[dict] = []
    chosen_lyric_lines: list[str] = []

    if args.start is not None and args.end is not None:
        win_start, win_end = float(args.start), float(args.end)
        reason = "Rentang waktu kustom pilihan pengguna."
    elif song_dur <= 60.0:
        win_start, win_end = 0.0, song_dur
        reason = "Lagu berdurasi pendek (<= 60 detik), dipakai penuh."
    elif synced_matches_audio:
        ranked = score_lrc_windows(synced_lines, song_dur, heatmap_wins)
        if ranked:
            best = ranked[0]
            win_start, win_end = best["start"], best["end"]
            chosen_lyric_lines = best["lines"]
            alt_windows = ranked[1:3]
            hm_note = " + puncak YouTube Most Replayed" if heatmap_wins else ""
            reason = f"Kombinasi Reff/Chorus berulang pada lirik resmi LRCLIB{hm_note}."
        else:
            synced_matches_audio = False

    if args.start is None and song_dur > 60.0 and not chosen_lyric_lines and not synced_matches_audio:
        probe_json = proj_dir / "_auto_probe.json"
        subprocess.run(
            [
                sys.executable, "-u", str(scripts_dir / "align_lyrics.py"),
                str(full_mp3), "--model", "base", "--discover-hooks",
                "--output", str(probe_json),
            ],
            check=True,
        )
        pdata = json.loads(probe_json.read_text(encoding="utf-8"))
        probe_json.unlink(missing_ok=True)
        hooks = pdata.get("recommended_hooks") or []
        if heatmap_wins:
            win_start = float(heatmap_wins[0]["start"])
            win_end = min(song_dur, win_start + 46.0)
            reason = f"Puncak #1 YouTube Most Replayed (skor {heatmap_wins[0]['score']*100:.1f}%)."
            alt_windows = [{"start": w["start"], "end": w["end"], "preview": "Bagian favorit penonton"} for w in heatmap_wins[1:3]]
        elif hooks:
            win_start, win_end = float(hooks[0]["start"]), float(hooks[0]["end"])
            reason = "Puncak energi vokal & pengulangan reff tertinggi."
            alt_windows = [{"start": h["start"], "end": h["end"], "preview": h.get("preview_lyrics", "")} for h in hooks[1:3]]
        else:
            win_start = round(song_dur * 0.28, 2)
            win_end = min(song_dur, win_start + 46.0)
            reason = "Bagian inti chorus lagu."

    # Extract exact LRC line time anchors inside [win_start, win_end] if synced LRC matches
    window_lrc_items: list[dict] = []
    if synced_matches_audio:
        cleaned_all = []
        for idx_s, item_s in enumerate(synced_lines):
            ct = clean_sung_line(item_s.get("text", ""))
            if ct:
                next_raw_t = float(synced_lines[idx_s + 1]["time"]) if idx_s + 1 < len(synced_lines) else song_dur
                cleaned_all.append({"time": float(item_s["time"]), "next_time": next_raw_t, "text": ct})

        in_win = [
            x for x in cleaned_all
            if win_start - 0.65 <= x["time"] <= win_end - 1.0
        ]
        # Trim leading orphan tail line only if followed by >= 7.5s multi-bar instrumental gap
        if len(in_win) >= 3 and (in_win[1]["time"] - in_win[0]["time"]) >= 7.5 and args.start is None:
            in_win = in_win[1:]
            win_start = max(0.0, round(in_win[0]["time"] - 0.50, 2))

        window_lrc_items = in_win
        chosen_lyric_lines = [x["text"] for x in in_win]

    # Slice audio cleanly with room at tail for outro / 3D pull-back
    sing_dur = round(win_end - win_start, 2)
    tail_pad = 3.6 if args.style == "coding" else 3.2
    total_clip_dur = round(sing_dur + tail_pad, 2)
    fade_out_start = round(max(0.5, sing_dur - 1.45), 2)

    clip_mp3 = proj_dir / "clip.mp3"
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-ss", f"{win_start:.2f}", "-to", f"{win_end:.2f}",
            "-i", str(full_mp3),
            "-af", f"afade=t=in:st=0:d=0.20,afade=t=out:st={fade_out_start:.2f}:d=1.45,apad=whole_dur={total_clip_dur:.2f}",
            "-c:a", "libmp3lame", "-q:a", "2",
            str(clip_mp3),
        ],
        check=True,
    )

    # Step 4: Prepare verified lyrics.txt + LRC line anchors & run Whisper turbo onset-locked alignment
    lyrics_txt = proj_dir / "lyrics.txt"
    anchors_json = proj_dir / "lrc_anchors.json"
    timing_json = proj_dir / "timing.json"

    align_cmd = [
        sys.executable, "-u", str(scripts_dir / "align_lyrics.py"),
        str(clip_mp3), "--model", args.whisper_model, "--output", str(timing_json),
    ]
    if window_lrc_items:
        anchors_payload = []
        split_clauses: list[str] = []
        for idx_w, w_item in enumerate(window_lrc_items):
            rel_s = max(0.38, round(w_item["time"] - win_start, 3))
            if idx_w + 1 < len(window_lrc_items):
                rel_e = min(sing_dur - 0.12, round(window_lrc_items[idx_w + 1]["time"] - win_start - 0.04, 3))
            else:
                rel_e = min(sing_dur - 0.12, round(min(w_item["next_time"] - win_start, rel_s + 4.2), 3))
            rel_e = max(round(rel_s + 0.35, 3), rel_e)
            anchors_payload.append({"text": w_item["text"], "start": rel_s, "end": rel_e})
            split_clauses.extend(split_long_lyric_line(w_item["text"], max_words=6))
        anchors_json.write_text(json.dumps(anchors_payload, indent=2, ensure_ascii=False), encoding="utf-8")
        lyrics_txt.write_text("\n".join(split_clauses) + "\n", encoding="utf-8")
        align_cmd += ["--lrc-anchors", str(anchors_json)]
    elif chosen_lyric_lines:
        split_clauses = []
        for raw_ln in chosen_lyric_lines:
            ct = clean_sung_line(raw_ln)
            if ct:
                split_clauses.extend(split_long_lyric_line(ct, max_words=6))
        if split_clauses:
            lyrics_txt.write_text("\n".join(split_clauses) + "\n", encoding="utf-8")
            align_cmd += ["--lyrics", str(lyrics_txt)]

    subprocess.run(align_cmd, check=True)
    tdata = json.loads(timing_json.read_text(encoding="utf-8"))

    # Safety check: only fall back if duration was NOT matched to synced LRC and word overlap is tiny
    if chosen_lyric_lines and not synced_matches_audio and tdata.get("raw_words"):
        raw_join = " ".join(re.sub(r"[^a-z0-9]", "", w["word"].lower()) for w in tdata["raw_words"])
        ref_join = " ".join(re.sub(r"[^a-z0-9 ]", "", ln.lower()) for ln in chosen_lyric_lines)
        ref_join = re.sub(r"\s+", " ", ref_join).strip()
        ratio = difflib.SequenceMatcher(None, ref_join[:300], raw_join[:300]).ratio()
        if ratio < 0.38:
            subprocess.run(
                [
                    sys.executable, "-u", str(scripts_dir / "align_lyrics.py"),
                    str(clip_mp3), "--model", args.whisper_model, "--output", str(timing_json),
                ],
                check=True,
            )
            tdata = json.loads(timing_json.read_text(encoding="utf-8"))

    aligned_lines = [ln for ln in tdata.get("lines", []) if ln.get("words")]
    if not aligned_lines:
        raise RuntimeError("No vocal words detected in the selected audio window.")

    # Clamp word end times strictly inside singing window
    last_word_end = 1.0
    for ln in aligned_lines:
        for w in ln["words"]:
            w["start"] = round(min(sing_dur - 0.35, float(w["start"])), 3)
            w["end"] = round(min(sing_dur - 0.10, max(w["start"] + 0.06, float(w["end"]))), 3)
            last_word_end = max(last_word_end, w["end"])

    # Step 5: Build Style Scene HTML
    index_html = proj_dir / "index.html"
    if args.style == "coding":
        build_coding_html(tpl_path, index_html, artist, track, aligned_lines, total_clip_dur, last_word_end)
        renderer_py = scripts_dir / "render_video.py"
    elif args.style == "ink":
        build_ink_html(tpl_path, index_html, aligned_lines, total_clip_dur)
        renderer_py = scripts_dir / "render_ink.py"
    else:
        build_polaroid_html(tpl_path, index_html, artist, track, aligned_lines, total_clip_dur)
        renderer_py = scripts_dir / "render_polaroid.py"

    # Step 6: Render 60fps 1080x1920 MP4 on GPU
    out_mp4 = proj_dir / f"{proj_slug}_{args.style}_{args.fps}fps.mp4"
    verify_jpg = proj_dir / "_verify_sheet.jpg"

    subprocess.run(
        [
            sys.executable, "-u", str(renderer_py),
            "--html", str(index_html),
            "--audio", str(clip_mp3),
            "--out", str(out_mp4),
            "--fps", str(args.fps),
            "--workers", str(args.workers),
            "--sheet", str(verify_jpg),
        ],
        check=True,
    )

    # Print concise summary for terminal user or 1-turn AI response
    print("\n" + "=" * 68)
    print(f"SELESAI — {artist} - {track} [{args.style.upper()} {args.fps}FPS]")
    print("=" * 68)
    print(f"Rentang Terpilih : {fmt_mmss(win_start)} - {fmt_mmss(win_end)} (Durasi Video: {total_clip_dur:.1f}s)")
    print(f"Alasan Pemilihan : {reason}")
    if alt_windows:
        alts_str = " | ".join(f"{fmt_mmss(a['start'])}-{fmt_mmss(a['end'])}" for a in alt_windows)
        print(f"Opsi Bagian Lain : {alts_str}")
    print(f"Video MP4 Final  : {out_mp4}")
    print(f"Player HTML      : {index_html}")
    print(f"Contact Sheet QC : {verify_jpg}")
    print("=" * 68, flush=True)


if __name__ == "__main__":
    main()
