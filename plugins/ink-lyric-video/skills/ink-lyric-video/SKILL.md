---
name: ink-lyric-video
description: Use when the user invokes /ink-lyric-video, asks for the "Ink" or realistic notebook/paper handwriting lyric video style ("style Ink", "kertas buku tulis asli", "tulisan tinta asli tanpa pulpen"), or provides a YouTube link or MP3/audio file to turn into a smooth 60fps 3D spiral-notebook gel-pen lyric video.
argument-hint: "<youtube-url-or-audio-file> [optional timestamp or lyric preference]"
---

# Style: Ink — Realistic Spiral Notebook & Gel-Pen Lyric Video (`ink-lyric-video`)

Turns any **YouTube / Music URL** or **uploaded audio file (`.mp3`/`.wav`/`.m4a`/`.mp4`)** into a vertical `1080×1920` (`9:16`, `60 fps`) Photorealistic Spiral Notebook Handwriting Lyric Video. Lyrics appear directly onto bright natural-daylight spiral-bound notebook paper (`TGL,  /  /   S□ S□` printed header, twin glossy black metal wire rings, charcoal-grey ruled lines) written in neat, ultra-legible upright human print (`Shadows Into Light Two`, embedded offline) with realistic `0.5mm` dark blue-black gel-pen ink physics — **zero pen graphic, zero cheesy stickers** — tracked by a butter-smooth `"Coding"`-style 120Hz 3D spring macro camera and wide finale pull-back.

## Default Autonomous Trigger Behavior (`/ink-lyric-video <link-or-mp3>`)

Whenever the user invokes `/ink-lyric-video` with a YouTube URL or audio file — **even without any extra prompt** — ALWAYS execute this complete end-to-end flow automatically:

1. **Fetch Verified Official Lyrics (`fetch_lyrics.py` via LRCLIB):**
   - NEVER guess lyrics from Whisper alone. Always run `scripts/fetch_lyrics.py --query "<Artist - Title>"` first (falling back to `search_web` only if an obscure indie/local track is absent from LRCLIB) so 100% of the words match official credible lyrics.
2. **Auto-Select Best Hook / Reff / Most Replayed Peak (`42–55s`):**
   - Combine YouTube's *Most Replayed* heatmap (`source_info.json`), LRCLIB's synced chorus timestamps (`verified_lyrics.json`), and `align_lyrics.py --discover-hooks` to pick the #1 strongest chorus/hook/emotional peak (ending with `3–4s` of instrumental room for the wide notebook pull-back), and explain briefly why that part was chosen.
3. **Build & Render End-to-End (`1080×1920` @ `60 fps`):**
   - Slice `clip.mp3` cleanly (`0.2s` fade-in, `1.2s` fade-out), lock word-level timestamps against the verified official lyrics, compile `index.html`, verify preview stills, and render the `60 fps` MP4.

---

## Bundled Files (Relative to Skill Directory)

| Path | Purpose |
| :--- | :--- |
| `assets/template.html` | Self-contained WebGL2 + supersampled Canvas2D (`1220px` photorealistic spiral notebook sheet) 3D engine with embedded OFL upright human print fonts (`Shadows Into Light Two` + `Handlee`), `0.5mm` gel-pen ink feathering, 120Hz spring camera, and `?debug=1` scrubber. |
| `scripts/fetch_audio.py` | Downloads high-quality MP3 + YouTube *Most Replayed* heatmap via `yt-dlp`, or prepares local audio. |
| `scripts/fetch_lyrics.py` | Fetches 100% credible official plain + synced LRC lyrics from `lrclib.net`. |
| `scripts/align_lyrics.py` | Extracts word-level timestamps with OpenAI Whisper, tightens post-pause vocal onsets (`320–3400 Hz`), and aligns 1:1 to verified official `--lyrics`. |
| `scripts/render_ink.py` | Cross-platform parallel GPU WebGL2 renderer (`Direct3D11` / `Metal` / `EGL`) outputting `1080×1920` `60 fps` `BT.709` MP4 + `_verify_sheet.jpg`. |

---

## Non-Negotiable Quality Rules

1. **Credible Official Lyrics Only:**
   - Always verify lyrics via `scripts/fetch_lyrics.py` (`lrclib.net`) or credible web search before alignment. Never ship Whisper hallucinations.
2. **Pure Photorealistic Notebook & Ink (Zero Clutter):**
   - **No pen/nib graphic on screen.** Words emerge directly onto the ruled paper with a smooth feathered ink-flow mask.
   - Keep uniform realistic dark blue-black `0.5mm` gel-pen ink (`#171B4A`), upright readable human print font (`RealHandPrint`), twin black wire spiral binding on the left, and `{ blank: true }` single-line stanza breaks.
3. **100% Untouched Song Audio:**
   - Keep the song audio completely clean (`outroSignWindow: null`).

---

## Step-by-Step Production Workflow

1. **Fetch Audio & Credible Official Lyrics:**
   ```bash
   python "<SKILL_DIR>/scripts/fetch_audio.py" "<youtube_url_or_audio_path>" --project-dir "<PROJECT_DIR>"
   python "<SKILL_DIR>/scripts/fetch_lyrics.py" --query "<Artist - Song Title>" --output "<PROJECT_DIR>/verified_lyrics.json"
   ```
2. **Slice Best Hook / Chorus (`42–55s`) & Align Word Timestamps:**
   Use `source_info.json` (`most_replayed_windows`) + `verified_lyrics.json` (`synced_lines`) to slice `clip.mp3`, save the exact verified stanza lines to `<PROJECT_DIR>/lyrics.txt`, and run:
   ```bash
   python "<SKILL_DIR>/scripts/align_lyrics.py" "<PROJECT_DIR>/clip.mp3" --lyrics "<PROJECT_DIR>/lyrics.txt" --model turbo --output "<PROJECT_DIR>/timing.json"
   ```
   Cross-check post-pause line starts against LRCLIB's `synced_lines` (`time - slice_start`) so every stanza starts on the exact millisecond.
3. **Compile `index.html` (`window.INK_DATA`) & Check Look Stills:**
   Copy `assets/template.html` to `<PROJECT_DIR>/index.html`, populate `window.INK_DATA` (`pullbackStart` set `~3.5s` before `duration`), and inspect 4 preview stills via `scripts/render_ink.py --stills`.
4. **Full 60fps Parallel GPU Render & Verification:**
   ```bash
   python -u "<SKILL_DIR>/scripts/render_ink.py" --html "<PROJECT_DIR>/index.html" --audio "<PROJECT_DIR>/clip.mp3" --out "<PROJECT_DIR>/<slug>_ink_60fps.mp4" --fps 60 --workers 4
   ```
   Inspect `_verify_sheet.jpg` visually and verify `1080×1920`, `60/1 fps` via `ffprobe`.
