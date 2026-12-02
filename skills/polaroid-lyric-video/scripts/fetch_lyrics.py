#!/usr/bin/env python
"""Fetch credible official song lyrics (plain + synced LRC timestamps) from LRCLIB API."""

import argparse
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def clean_query(raw: str) -> str:
    # Strip common YouTube noise like (Official Video), (Audio), [Lyrics], ft., etc.
    s = re.sub(r"[\(\[\{].*?[\)\]\}]", " ", raw)
    s = re.sub(r"\b(official|video|audio|lyrics|lyric|mv|hd|4k|visualizer|live)\b", " ", s, flags=re.I)
    s = re.sub(r"\b(ft\.?|feat\.?)\b", " ", s, flags=re.I)
    s = re.sub(r"[@|—–\-]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def parse_lrc(synced_text: str) -> list[dict]:
    rows = []
    for line in synced_text.splitlines():
        m = re.match(r"^\[(\d+):(\d+(?:\.\d+)?)\]\s*(.*)$", line.strip())
        if not m:
            continue
        sec = int(m.group(1)) * 60.0 + float(m.group(2))
        txt = m.group(3).strip()
        if txt:
            rows.append({"time": round(sec, 2), "text": txt})
    return rows


def search_lrclib(q: str) -> list[dict]:
    url = f"https://lrclib.net/api/search?q={urllib.parse.quote(q)}"
    req = urllib.request.Request(url, headers={"User-Agent": "LyricVideoSkills/1.3 (+https://github.com/wahyuda110/lyric-video-skills)"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8")) or []


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch verified song lyrics from LRCLIB.")
    parser.add_argument("--query", required=True, help="Song title + artist query")
    parser.add_argument("--artist", default=None, help="Optional artist name for smart duet fallback")
    parser.add_argument("--track", default=None, help="Optional track title for smart duet fallback")
    parser.add_argument("--duration", type=float, default=None, help="Optional target track duration (seconds) to pick exact match")
    parser.add_argument("--output", required=True, help="Output JSON path for verified lyrics")
    args = parser.parse_args()

    queries = [clean_query(args.query)]
    if args.artist and args.track:
        first_artist = re.split(r"[&/,]|\b(?:feat|ft|with|x)\b", args.artist, flags=re.I)[0].strip()
        t_clean = clean_query(args.track)
        if first_artist and t_clean:
            queries.append(clean_query(f"{first_artist} {t_clean}"))
            queries.append(clean_query(f"{t_clean} {first_artist}"))

    items: list[dict] = []
    seen_q: set[str] = set()
    for q in queries:
        if not q or q in seen_q:
            continue
        seen_q.add(q)
        items = search_lrclib(q)
        if items:
            break

    if not items:
        raise RuntimeError(f"No verified lyrics found on LRCLIB for queries: {queries}")

    # Prefer entries with syncedLyrics and closest duration match
    def rank_item(it: dict) -> tuple[int, float]:
        has_sync = 1 if it.get("syncedLyrics") else 0
        has_plain = 1 if it.get("plainLyrics") else 0
        dur = float(it.get("duration") or 0.0)
        diff = abs(dur - args.duration) if (args.duration and dur > 0) else 0.0
        return (-(has_sync * 2 + has_plain), diff)

    items.sort(key=rank_item)
    best = items[0]

    synced_rows = parse_lrc(best.get("syncedLyrics") or "")
    plain_text = (best.get("plainLyrics") or "").strip()
    if not plain_text and synced_rows:
        plain_text = "\n".join(r["text"] for r in synced_rows)

    payload = {
        "source": "lrclib.net",
        "track_name": best.get("trackName"),
        "artist_name": best.get("artistName"),
        "album_name": best.get("albumName"),
        "duration": best.get("duration"),
        "plain_lyrics": plain_text,
        "synced_lines": synced_rows,
    }

    out_path = Path(args.output).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Fetched verified lyrics: {payload['artist_name']} - {payload['track_name']} ({len(synced_rows)} synced lines) -> {out_path}", flush=True)


if __name__ == "__main__":
    main()
