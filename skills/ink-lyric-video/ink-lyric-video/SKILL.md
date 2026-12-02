---
name: ink-lyric-video
description: Use when the user invokes /ink-lyric-video, asks for the "Ink" or handwritten book/paper lyric video style ("style Ink", "tulis tangan di buku/kertas dengan tinta"), or provides a YouTube link or MP3/audio file to turn into a smooth 60fps 3D fountain-pen open journal lyric video. Automatically selects the best hook/chorus/emotional peak and renders the 9:16 60fps MP4.
argument-hint: "<youtube-url-or-audio-file> [optional timestamp or lyric preference]"
---

# Style: Ink — 3D Fountain-Pen Book Lyric Video (`ink-lyric-video`)

Turns any **YouTube / Music URL** or **uploaded audio file (`.mp3`/`.wav`/`.m4a`/`.mp4`)** into a vertical `1080×1920` (`9:16`, `60 fps`) 3D Fountain-Pen Open Book Lyric Video. Lyrics are written continuously onto a warm cream cotton ruled journal page using embedded open-licensed authentic human cursive handwriting (`La Belle Aurore` & `Nothing You Could Do`, 100% offline, zero AI-slop fonts), complete with wet-to-dry ink sheen, a live 18k gold fountain-pen nib whose cast shadow lifts between words, organic ink underlines/circles/watercolor washes, smooth `"Coding"`-style 120Hz 3D spring camera tracking, shallow `f/1.4` tilt-shift DoF, and a calligraphic signature + wide 3D book pull-back finale.

## Default Autonomous Trigger Behavior (`/ink-lyric-video <link-or-mp3>`)

Whenever the user invokes `/ink-lyric-video` with a YouTube URL or audio file — **even without any extra prompt** — ALWAYS execute this complete end-to-end flow automatically:

1. **Auto-Select Best Hook / Reff / Most Touching Climax (`45–56s`):**
   - Unless exact timestamps were requested, analyze `full_song.mp3` (`fetch_audio.py` YouTube *Most Replayed* heatmap + `align_lyrics.py --discover-hooks` + lyrical hook/chorus structure) and **automatically pick the #1 best segment** (the most iconic chorus/reff or emotional peak, ending with `3–5s` of room for the fountain-pen signature flourish + wide 3D book pull-back).
   - Explain briefly in the final reply why that lyric section was chosen (+ 1–2 alternate sections).
2. **Build & Render End-to-End (`1080×1920` @ `60 fps`):**
   - Slice `clip.mp3` cleanly (`0.2s` fade-in, `1.2s` fade-out), lock word-level timestamps + 20ms vocal-band onset timing against verified lyrics, compile `index.html`, verify preview stills, and render the `60 fps` MP4.

---

## Bundled Files (Relative to Skill Directory)

| Path | Purpose |
| :--- | :--- |
| `assets/template.html` | Self-contained WebGL2 + supersampled Canvas2D (`1240px` bound cotton journal page) 3D engine with embedded OFL cursive fonts (`La Belle Aurore` + `Nothing You Could Do`), live gold nib + lifting shadow, 120Hz spring camera, and `?debug=1` scrubber. |
| `scripts/fetch_audio.py` | Downloads high-quality MP3 + YouTube *Most Replayed* heatmap via `yt-dlp`, or prepares local audio. |
| `scripts/align_lyrics.py` | Extracts word-level timestamps with OpenAI Whisper, tightens post-pause vocal onsets (`320–3400 Hz`), aligns to `--lyrics`, and ranks top hook/chorus windows (`--discover-hooks`). |
| `scripts/render_ink.py` | Cross-platform parallel GPU WebGL2 renderer (`Direct3D11` / `Metal` / `EGL`) outputting `1080×1920` `60 fps` `BT.709` MP4 + subtle fountain-pen nib paper foley on the outro signature + `_verify_sheet.jpg`. |

---

## Non-Negotiable Quality Rules

1. **Authentic Human Penmanship (Zero Digital Slop):**
   - Keep the embedded `InkDiary` (`La Belle Aurore`) and `InkNote` (`Nothing You Could Do`) typefaces intact — never replace them with Comic Sans, Ink Free, or stiff sans-serifs.
2. **Continuous Single-Page Flow (`16–24` Lines):**
   - Size lines to `4–7` words per row so every line fits comfortably inside the ruled cotton page (`MARGIN_LEFT` to right margin) without cramped wrapping, and insert `{ blank: true }` between stanzas (`I.`, `II.`, `III.`).
3. **Curated Fountain-Pen Accents:**
   - Default ink is `"midnight"` (`#1B2536` Prussian blue-black). Use `ink: "crimson"` (`#8B231E` oxblood) selectively on twist/emotional words (`1–2` words per stanza).
   - Use `underline: true`, `wash: true` (soft watercolor swipe), `circle: true`, or `strike: true` sparingly (`4–8` total marks across the page) + `doodle: "heart" | "spark"` in stanza margins.
4. **Untouched Singing Audio:**
   - Never layer pen-scratch noise over vocals. Subtle cotton-paper nib foley runs **only** during `outro` (`signStart` to `signEnd`).

---

## Step-by-Step Production Workflow

1. **Fetch Audio & Discover Best Hook / Chorus:**
   ```bash
   python "<SKILL_DIR>/scripts/fetch_audio.py" "<youtube_url_or_audio_path>" --project-dir "<PROJECT_DIR>"
   python "<SKILL_DIR>/scripts/align_lyrics.py" "<PROJECT_DIR>/full_song.mp3" --model turbo --discover-hooks --output "<PROJECT_DIR>/full_probe.json"
   ```
   Slice the best `45–56s` segment into `<PROJECT_DIR>/clip.mp3` with `0.2s` fade-in and `1.2s` fade-out, and delete `full_probe.json`.
2. **Align Verified Lyrics (`timing.json`):**
   Save clean stanza clauses to `<PROJECT_DIR>/lyrics.txt` and run:
   ```bash
   python "<SKILL_DIR>/scripts/align_lyrics.py" "<PROJECT_DIR>/clip.mp3" --lyrics "<PROJECT_DIR>/lyrics.txt" --model turbo --output "<PROJECT_DIR>/timing.json"
   ```
3. **Compile `index.html` (`window.INK_DATA`) & Check Look Stills:**
   Copy `assets/template.html` to `<PROJECT_DIR>/index.html`, populate `window.INK_DATA` (`outro.signStart = lastWordEnd + 0.30`, `signEnd = signStart + 1.55`, `pullbackStart = signEnd + 0.40`), and inspect 4 preview stills via `scripts/render_ink.py --stills`.
4. **Full 60fps Parallel GPU Render & Verification:**
   ```bash
   python -u "<SKILL_DIR>/scripts/render_ink.py" --html "<PROJECT_DIR>/index.html" --audio "<PROJECT_DIR>/clip.mp3" --out "<PROJECT_DIR>/<slug>_ink_60fps.mp4" --fps 60 --workers 4
   ```
   Inspect `_verify_sheet.jpg` visually and verify `1080×1920`, `60/1 fps` via `ffprobe`.
