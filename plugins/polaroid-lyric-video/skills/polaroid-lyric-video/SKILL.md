---
name: polaroid-lyric-video
description: Use when the user invokes /polaroid-lyric-video, asks for the "Polaroid" lyric video style ("style Polaroid", "model Polaroid"), or provides a YouTube link or MP3/audio file to turn into a 60fps 3D Analog Polaroid & handwritten scrapbook journal lyric video. Automatically finds the most touching hook/chorus/climax and renders the 9:16 60fps MP4.
argument-hint: "<youtube-url-or-audio-file> [optional timestamp or lyric preference]"
---

# Style: Polaroid — 3D Analog Scrapbook Lyric Video (`polaroid-lyric-video`)

Turns any **YouTube / Music URL** or **uploaded audio file (`.mp3`/`.wav`/`.m4a`/`.mp4`)** into a vertical `1080×1920` (`9:16`, `60 fps`) 3D Analog Polaroid & Darkroom Journal Lyric Video. Stanzas unfold on a warm walnut darkroom desk with developing instant Polaroid gouache illustrations, pinned cream/kraft paper notes, a wide ruled climax journal sheet, crimson memory threads, spinning 45-RPM vinyl disc, 35mm Portra film strip, word-synced fountain-pen circles/underlines & amber marker highlights, 120Hz 3D spring camera glides, shallow `f/1.4` DoF, tungsten dust bokeh, and 35mm film grain.

## Default Autonomous Trigger Behavior (`/polaroid-lyric-video <link-or-mp3>`) — Quota-Saving 1-Turn Fast Path

Whenever the user invokes `/polaroid-lyric-video` with a YouTube URL or audio file — **even without any extra prompt** — ALWAYS execute the **One-Shot Fast Generator (`scripts/make_lyric_video.py`)** in a **SINGLE command** first so you save ~85–90% of AI context/vision quota (never read huge JSON files or multiple PNG stills into context unless debugging a custom edit!):

```bash
python -u "<SKILL_DIR>/scripts/make_lyric_video.py" "<youtube_url_or_audio_path>" --style polaroid --fps 60 --workers 4
```

*(Optional flags if requested by user: `--start <sec> --end <sec>`, `--title "Artist - Title"`, `--workspace "<DIR>"`.)*

Once that single command finishes, read its printed summary from stdout and immediately present:
1. **"Bagian Lirik Terbaik yang Dipilih"** (selected timestamp range, why it won, + alternate sections printed by the script).
2. Clickable links to `<slug>_polaroid_60fps.mp4`, `index.html`, and `_verify_sheet.jpg`.

*(Use the manual step-by-step workflow below ONLY if the user asks for custom card layouts or custom stamp text.)*

---

## Bundled Files (Relative to Skill Directory)

| Path | Purpose |
| :--- | :--- |
| `assets/template.html` | Self-contained WebGL2 + supersampled Canvas2D (`1600px` walnut darkroom board) 3D engine with developing Polaroids (`grave_dusk`, `empty_chair`, `unopened_letter`), zig-zag pinned notes, lined climax journal, 120Hz spring camera, and `?debug=1` scrubber. |
| `scripts/fetch_audio.py` | Downloads high-quality MP3 + YouTube *Most Replayed* heatmap from any URL via `yt-dlp`, or prepares local `.mp3`/`.wav`/`.m4a`/`.mp4`. |
| `scripts/fetch_lyrics.py` | Fetches credible official plain + synced LRC lyrics from `LRCLIB.net` (`--artist`, `--track`, or `--query`) so zero sung words are misheard by Whisper. |
| `scripts/align_lyrics.py` | Extracts word-level timestamps with OpenAI Whisper, tightens post-pause vocal onsets via 20ms vocal-band (`320–3400 Hz`) RMS detection, aligns to ground-truth `--lyrics`, and ranks top hook/chorus windows (`--discover-hooks`). |
| `scripts/render_polaroid.py` | Cross-platform parallel GPU WebGL2 renderer (`Direct3D11` on Windows, `Metal` on macOS, `EGL` on Linux) outputting `1080×1920` `60 fps` MP4 + subtle opening 35mm SLR shutter click + `_verify_sheet.jpg`. |

---

## Non-Negotiable Quality Rules

1. **Exact Vocal Word Sync + Post-Pause Onset Lock:**
   - Always pass ground-truth `--lyrics lyrics.txt` to `align_lyrics.py` so zero words are misspelled and post-pause words snap cleanly onto vocal attacks.
2. **Untouched Singing Audio:**
   - Never layer typewriter clatter over vocals. Only a subtle 35mm SLR shutter click at the opening viewfinder flash (`shutterFlashTime: 0.36`) is mixed.
3. **Zig-Zag Scrapbook Rhythm (`4` Cards Ideal for `45–60s`):**
   - Card 0: `layout: "polaroid_left"`, `photoScene: "grave_dusk"`
   - Card 1: `layout: "polaroid_right"`, `photoScene: "empty_chair"`
   - Card 2: `layout: "polaroid_left"`, `photoScene: "unopened_letter"`, `paperTone: "kraft"`
   - Card 3 (Emotional Climax): `layout: "journal_wide"`, `paperTone: "journal"`, `stampText: "CATATAN RINDU"` (or song-matched stamp).
4. **Curated Hand-Drawn Ink Marks (`mark`):**
   - `"highlight"`: warm golden-amber marker swipe (`1–2` evocative words per card).
   - `"underline"`: crimson fountain-pen curve on anchor nouns/verbs.
   - `"circle"`: hand-drawn crimson oval loop reserved for the `2–4` strongest emotional words in the clip.

---

## Step-by-Step Production Workflow

### Step 1: Fetch Audio & Discover the Best Emotional Climax / Reff

Create `<workspace>/<project-slug>/` and run:

```bash
python "<SKILL_DIR>/scripts/fetch_audio.py" "<youtube_url_or_audio_path>" --project-dir "<PROJECT_DIR>"
```

If `full_song.mp3` is longer than `65s` and no timestamp was specified, run hook/chorus discovery:

```bash
python "<SKILL_DIR>/scripts/align_lyrics.py" "<PROJECT_DIR>/full_song.mp3" --model turbo --discover-hooks --output "<PROJECT_DIR>/full_probe.json"
```

Pick the strongest `45–59s` emotional arc (`<START>` to `<END>`), slice `clip.mp3` with smooth fades, and remove `full_probe.json`:

```bash
ffmpeg -y -ss <START> -to <END> -i "<PROJECT_DIR>/full_song.mp3" \
  -af "afade=t=in:st=0:d=0.25,afade=t=out:st=<DUR_MINUS_1.35>:d=1.35" \
  -c:a libmp3lame -q:a 2 "<PROJECT_DIR>/clip.mp3"
```

### Step 2: Fetch Credible Official Lyrics & Lock Word-Level Timestamps

ALWAYS fetch official verified lyrics first via `fetch_lyrics.py` (`LRCLIB.net`, or cross-check via web search if needed) so Whisper never hallucinates or mishears sung words:

```bash
python "<SKILL_DIR>/scripts/fetch_lyrics.py" --artist "<ARTIST>" --track "<TRACK>" --output "<PROJECT_DIR>/verified_lyrics.json"
```

Save clean verified stanza lines to `<PROJECT_DIR>/lyrics.txt` (`3–7` words per line) and run:

```bash
python "<SKILL_DIR>/scripts/align_lyrics.py" "<PROJECT_DIR>/clip.mp3" \
  --lyrics "<PROJECT_DIR>/lyrics.txt" \
  --model turbo \
  --output "<PROJECT_DIR>/timing.json"
```

### Step 3: Author `index.html` (`window.POLAROID_DATA`) & Check Look Stills

Copy `<SKILL_DIR>/assets/template.html` to `<PROJECT_DIR>/index.html`, populate `window.POLAROID_DATA` (`pullbackStart` set `~4.0–4.5s` before `duration`), and render 4 preview stills:

```bash
python "<SKILL_DIR>/scripts/render_polaroid.py" \
  --html "<PROJECT_DIR>/index.html" \
  --out "<PROJECT_DIR>/<slug>_polaroid_60fps.mp4" \
  --stills "0.6,10.0,25.0,<pullbackTime>"
```

Inspect every still visually to confirm zero edge clipping and clean full-board finale framing.

### Step 4: Full 60fps Parallel GPU Render & Verification

Remove `<PROJECT_DIR>/stills/` and render the final `1080×1920` `60 fps` MP4:

```bash
python -u "<SKILL_DIR>/scripts/render_polaroid.py" \
  --html "<PROJECT_DIR>/index.html" \
  --audio "<PROJECT_DIR>/clip.mp3" \
  --out "<PROJECT_DIR>/<slug>_polaroid_60fps.mp4" \
  --fps 60 --workers 4
```

Inspect `<PROJECT_DIR>/_verify_sheet.jpg` visually, verify `1080×1920`, `60/1 fps` via `ffprobe`, and share clickable links to `<slug>_polaroid_60fps.mp4`, `index.html`, and `_verify_sheet.jpg`.
