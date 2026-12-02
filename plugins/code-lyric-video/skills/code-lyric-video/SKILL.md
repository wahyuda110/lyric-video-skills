---
name: code-lyric-video
description: Use when the user invokes /code-lyric-video, asks for the "Coding" lyric video style ("style Coding", "model Coding"), or provides a YouTube link or MP3/audio file to turn into a 60fps 3D glowing VS Code / TypeScript lyric video. Automatically finds the best hook/chorus/emotional peak and renders the 9:16 60fps MP4.
argument-hint: "<youtube-url-or-audio-file> [optional timestamp or lyric preference]"
---

# Style: Coding — 3D IDE Lyric Video (`code-lyric-video`)

Turns any **YouTube / Music URL** or **uploaded audio file (`.mp3`/`.wav`/`.m4a`/`.mp4`)** into a vertical `1080×1920` (`9:16`, `60 fps`) 3D VS Code / TypeScript Lyric Video. Every sung word types character-by-character in millisecond vocal sync inside a floating 3D dark IDE card with critically-damped 120Hz spring camera tracking, warm incandescent caret bloom, VS Code IntelliSense autocomplete popups, cyan-teal emphasis word pills, optical depth-of-field + RGB chromatic aberration, and an integrated `TERMINAL` (`bun run <song>.ts` → `✓ selesai — 0 galat`) wide pull-back finale.

## Default Autonomous Trigger Behavior (`/code-lyric-video <link-or-mp3>`)

Whenever the user invokes `/code-lyric-video` with a YouTube URL or audio file — **even without any extra prompt** — ALWAYS execute this complete end-to-end flow automatically:

1. **Auto-Select Best Hook / Reff / Emotional Climax (`45–55s`):**
   - Unless the user explicitly specifies exact start/end timestamps, ALWAYS analyze the full song first (`fetch_audio.py` YouTube *Most Replayed* heatmap + `align_lyrics.py --discover-hooks` + lyrical meaning) and **automatically choose the #1 best segment** (the most touching emotional climax, viral hook, or main chorus/reff, ideally ending on a `3–5s` instrumental drop/swell for the terminal execution + wide pull-back).
   - Always include a brief **"Bagian Lirik Terbaik yang Dipilih"** summary in your final response explaining why that timestamp range wins (plus 1–2 alternative sections if they want a Part 2).
2. **Build & Render End-to-End (`1080×1920` @ `60 fps`):**
   - Slice the chosen segment cleanly (`0.2s` fade-in, `1.2s` fade-out), lock word-level timestamps to verified lyrics, compile `index.html`, run look-stills visual QC, and render the `60 fps` MP4.

---

## Bundled Files (Relative to Skill Directory)

| Path | Purpose |
| :--- | :--- |
| `assets/template.html` | Self-contained WebGL2 + supersampled Canvas2D (`1180px` portrait IDE) 3D lyric engine with pre-baked 120Hz spring camera (`window.renderFrame(t)`), live browser player, and `?debug=1` timeline scrubber. |
| `scripts/fetch_audio.py` | Downloads high-quality MP3 + YouTube *Most Replayed* heatmap from any URL via `yt-dlp`, or prepares local `.mp3`/`.wav`/`.m4a`/`.mp4`. |
| `scripts/fetch_lyrics.py` | Fetches credible official plain + synced LRC lyrics from `LRCLIB.net` (`--artist`, `--track`, or `--query`) so zero sung words are misheard by Whisper. |
| `scripts/align_lyrics.py` | Extracts word-level timestamps with OpenAI Whisper, tightens post-pause vocal onsets via 20ms vocal-band (`320–3400 Hz`) RMS detection, aligns to ground-truth `--lyrics`, and ranks top hook/chorus windows (`--discover-hooks`). |
| `scripts/render_video.py` | Cross-platform parallel GPU WebGL2 renderer (`Direct3D11` on Windows, `Metal` on macOS, `EGL` on Linux) outputting `1080×1920` `60 fps` `BT.709` MP4 + terminal switch SFX + `_verify_sheet.jpg`. |

---

## Non-Negotiable Quality Rules

1. **Strict Left-to-Right Vocal Order (Never Scramble Lyrics):**
   - Every sung word in a lyric phrase MUST appear left-to-right on its code line in exact chronological vocal order.
   - Structural code tokens (`async `, `function `, `while (`, `if (`, `return `, `.`, `, `, `);`, `}`) omit `start`/`end` in `SONG_DATA` so the engine automatically schedules leading syntax right before the first sung word and trailing punctuation right after the last sung word.
2. **Untouched Song Audio During Singing:**
   - Never layer keyboard clatter over vocals. Mechanical switch SFX is synthesized **exclusively** during the `terminal` outro (`bun run <songSlug>.ts`) after the final lyric ends.
3. **Balanced Portrait Code Width (`≤ 44` chars per line):**
   - Keep each TypeScript line between `18` and `44` characters (including 2-space indentation per block depth) so zero characters clip off the right edge of the `1180px` portrait IDE card.
4. **Curated Micro-Interactions:**
   - **`autocomplete`**: Add `autocomplete: ["targetWord", "alt1", "alt2"]` to **1 word every 4–6 lines** (`≥ 6` chars and `≥ 0.28s` vocal duration).
   - **`highlight`**: Add `highlight: true` to **1 emotional payoff word per stanza** (4–6 words total) for the translucent cyan-teal selection pill.

---

## Step-by-Step Production Workflow

### Step 1: Fetch Audio & Discover the Best Hook / Chorus

Create `<workspace>/<project-slug>/` (e.g. `./<song-slug>/` in the active workspace) and run:

```bash
python "<SKILL_DIR>/scripts/fetch_audio.py" "<youtube_url_or_audio_path>" --project-dir "<PROJECT_DIR>"
```

If `full_song.mp3` is longer than `65s` and the user did not specify timestamps, discover the best `45–55s` hook/chorus window:

```bash
python "<SKILL_DIR>/scripts/align_lyrics.py" "<PROJECT_DIR>/full_song.mp3" --model turbo --discover-hooks --output "<PROJECT_DIR>/full_probe.json"
```

Combine `source_info.json` (`most_replayed_windows`) + `full_probe.json` (`recommended_hooks`) + lyric structure to pick the strongest `45–55s` window (`<START>` to `<END>`), then slice `clip.mp3` cleanly and remove `full_probe.json`:

```bash
ffmpeg -y -ss <START> -to <END> -i "<PROJECT_DIR>/full_song.mp3" \
  -af "afade=t=in:st=0:d=0.20,afade=t=out:st=<DUR_MINUS_1.2>:d=1.20" \
  -c:a libmp3lame -q:a 2 "<PROJECT_DIR>/clip.mp3"
```

### Step 2: Fetch Credible Official Lyrics & Lock Word-Level Timestamps

ALWAYS fetch official verified lyrics first via `fetch_lyrics.py` (`LRCLIB.net`, or cross-check via web search if needed) so Whisper never hallucinates or mishears sung words:

```bash
python "<SKILL_DIR>/scripts/fetch_lyrics.py" --artist "<ARTIST>" --track "<TRACK>" --output "<PROJECT_DIR>/verified_lyrics.json"
```

Write the exact verified lyrics of the chosen slice to `<PROJECT_DIR>/lyrics.txt` (one short clause per line, `4–7` words per line), then align:

```bash
python "<SKILL_DIR>/scripts/align_lyrics.py" "<PROJECT_DIR>/clip.mp3" \
  --lyrics "<PROJECT_DIR>/lyrics.txt" \
  --model turbo \
  --output "<PROJECT_DIR>/timing.json"
```

### Step 3: Compile `index.html` (`window.SONG_DATA`) & Check Look Stills

Copy `<SKILL_DIR>/assets/template.html` to `<PROJECT_DIR>/index.html` and populate `window.SONG_DATA`:
- Token kinds: `"kw"` (`#FF7043` Coral), `"fn"` (`#FFD54F` Gold), `"prop"` (`#4DD0E1` Cyan), `"str"` (`#FF8A9E` Rose with `quote: true`), `"id"` (`#F4F6FB` White), `"punc"` (`#CBD5E1` Silver).
- Wrap stanzas in `async function <fnName>() { while (...) { ... } if (...) { ... } return ...; }` (`20–28` total lines).
- Set `terminal` (`typeStart = lastWordEnd + 0.30`, `typeEnd = typeStart + 1.45`, `outputTime = typeEnd + 0.25`) and `pullbackStart = outputTime + 0.45`.

Render 4 preview stills first and inspect every image visually:

```bash
python "<SKILL_DIR>/scripts/render_video.py" \
  --html "<PROJECT_DIR>/index.html" \
  --out "<PROJECT_DIR>/<slug>_coding_60fps.mp4" \
  --stills "0.6,5.0,<termTime>,<pullbackTime>"
```

### Step 4: Full 60fps Parallel GPU Render & Verification

Remove `<PROJECT_DIR>/stills/` and render the final `1080×1920` `60 fps` MP4:

```bash
python -u "<SKILL_DIR>/scripts/render_video.py" \
  --html "<PROJECT_DIR>/index.html" \
  --audio "<PROJECT_DIR>/clip.mp3" \
  --out "<PROJECT_DIR>/<slug>_coding_60fps.mp4" \
  --fps 60 --workers 4
```

Inspect `<PROJECT_DIR>/_verify_sheet.jpg` visually and verify `1080×1920`, `60/1 fps` with `ffprobe`, then present:
1. Why the chosen lyric section (Reff / Hook / Climax) is the strongest part of the song (+ 1–2 alternate timestamps).
2. Clickable links to `<slug>_coding_60fps.mp4`, `index.html`, and `_verify_sheet.jpg`.
