# 3D Lyric Video Skills (`Coding` & `Polaroid` — 60fps WebGL2)

Koleksi **AI Agent Skills & Plugins Open-Source** untuk mengubah **link YouTube** atau **file MP3/audio** menjadi video lirik vertikal **`1080×1920` (`9:16`, `60 fps`)** sinematik 3D secara otomatis — lengkap dengan pemilihan otomatis bagian **Reff / Hook / Puncak Emosional** paling menyentuh, sinkronisasi vokal presisi milidetik (*Whisper + 20ms Vocal-Band Onset Lock*), dan akselerasi GPU (*Direct3D11 / Metal / EGL*).

Mendukung penuh **Claude Code**, **Gemini CLI**, dan **Google Antigravity**.

---

## Preview Hasil Style (`1080×1920` · `60 FPS`)

| Style 1: `"Coding"` (`/code-lyric-video`) | Style 2: `"Polaroid"` (`/polaroid-lyric-video`) |
| :---: | :---: |
| <img src="examples/coding_demo.gif" width="320" alt="Coding Style Demo" /> | <img src="examples/polaroid_demo.gif" width="320" alt="Polaroid Style Demo" /> |
| **3D Glowing VS Code / TypeScript IDE**<br/>*IntelliSense Autocomplete, Cyan Highlight Pills, Shallow DoF + Chromatic Aberration, Terminal `bun run` Outro + Wide 3D Pull-Back* | **3D Analog Polaroid & Scrapbook Journal**<br/>*Developing Instant Photos, Fountain-Pen Circles & Amber Highlighter, Crimson Memory Threads, Tungsten Dust Bokeh + 35mm Grain* |

---

## Fitur Utama

- **1-Prompt Otomatis Pilih Hook / Reff Terbaik**: Cukup kirim `/code-lyric-video <link-youtube-atau-mp3>` atau `/polaroid-lyric-video <link-youtube-atau-mp3>`. Agent otomatis mengunduh audio (`yt-dlp`), membaca kurva *Most Replayed* YouTube + transkripsi lagu penuh untuk memilih potongan `45–59 detik` paling viral/menyentuh (Reff/Klimaks), menjelaskan alasannya, lalu langsung merender video sampai selesai.
- **Word-Level Vocal Sync + 20ms Onset Tightening**: Menggabungkan OpenAI Whisper (`--model turbo`), *SequenceMatcher* lirik resmi (bebas salah eja), dan deteksi energi frekuensi vokal (`320–3400 Hz`) agar setiap kata muncul tepat di milidetik penyanyi mulai bernyanyi.
- **True 3D Perspective + 120Hz Spring Camera**: Seluruh adegan dirender di ruang 3D WebGL2 dengan kamera *critically-damped spring* halus `60 fps` serta ditutup *wide 3D pull-back*.
- **Multi-Worker Hardware GPU Render**: Merender paralel 4 worker memakai GPU lokal (`Direct3D11` di Windows, `Metal` di macOS, `EGL` di Linux) langsung menjadi H.264 `BT.709` siap upload ke TikTok, Instagram Reels, dan YouTube Shorts.

---

## Prasyarat Sistem

Pastikan **Python 3.10+** dan **FFmpeg** sudah terpasang di perangkat:

```powershell
# Windows (PowerShell)
winget install Gyan.FFmpeg
```
```bash
# macOS
brew install ffmpeg

# Ubuntu / Debian
sudo apt update && sudo apt install -y ffmpeg
```

---

## Cara Install Skill (Otomatis Semua Platform)

Jalankan installer otomatis untuk memasang dependensi Python, Chromium WebGL2, sekaligus mendaftarkan skill ke **Claude Code**, **Gemini CLI**, dan **Google Antigravity** sekaligus:

### Windows (PowerShell)
```powershell
git clone https://github.com/wahyuda110/lyric-video-skills.git
cd lyric-video-skills
.\install.ps1
```

### macOS / Linux
```bash
git clone https://github.com/wahyuda110/lyric-video-skills.git
cd lyric-video-skills
chmod +x install.sh && ./install.sh
```

---

## Cara Install Manual per Platform (Claude Code, Gemini CLI, Antigravity)

Jika ingin memasang secara spesifik ke salah satu AI Agent saja, pasang dulu dependensi Python sekali:

```bash
pip install -r requirements.txt
python -m playwright install chromium
```

Lalu ikuti panduan platform yang kamu gunakan di bawah ini:

### 1. Claude Code (`~/.claude/skills/`)

Claude Code membaca skill personal dari folder `~/.claude/skills/`.

**Windows (PowerShell):**
```powershell
New-Item -ItemType Directory -Force -Path "$HOME\.claude\skills" | Out-Null
Copy-Item ".\skills\code-lyric-video" "$HOME\.claude\skills\code-lyric-video" -Recurse -Force
Copy-Item ".\skills\polaroid-lyric-video" "$HOME\.claude\skills\polaroid-lyric-video" -Recurse -Force
```

**macOS / Linux:**
```bash
mkdir -p ~/.claude/skills
cp -R ./skills/code-lyric-video ~/.claude/skills/
cp -R ./skills/polaroid-lyric-video ~/.claude/skills/
```

**Cara Pakai di Claude Code:**
Buka `claude` di terminal proyek mana pun, lalu ketik langsung:
```text
/code-lyric-video https://youtu.be/gOsM-DYAEhY
/polaroid-lyric-video ./lagu.mp3
```

---

### 2. Gemini CLI (`~/.gemini/skills/`)

Gemini CLI membaca skill pengguna secara global dari `~/.gemini/skills/` (atau alias lintas-agent `~/.agents/skills/`).

**Windows (PowerShell):**
```powershell
New-Item -ItemType Directory -Force -Path "$HOME\.gemini\skills" | Out-Null
Copy-Item ".\skills\code-lyric-video" "$HOME\.gemini\skills\code-lyric-video" -Recurse -Force
Copy-Item ".\skills\polaroid-lyric-video" "$HOME\.gemini\skills\polaroid-lyric-video" -Recurse -Force
```

**macOS / Linux:**
```bash
mkdir -p ~/.gemini/skills
cp -R ./skills/code-lyric-video ~/.gemini/skills/
cp -R ./skills/polaroid-lyric-video ~/.gemini/skills/
```

**Cara Pakai di Gemini CLI:**
Jalankan `gemini` di terminal (cek daftar skill aktif dengan `/skills`), lalu kirim prompt:
```text
Gunakan skill code-lyric-video untuk membuat video dari https://youtu.be/gOsM-DYAEhY
```
atau:
```text
Gunakan skill polaroid-lyric-video untuk file ./lagu.mp3
```

---

### 3. Google Antigravity (`~/.gemini/config/plugins/`)

Di **Google Antigravity**, kedua style ini dikemas sebagai **Plugin penuh** (lengkap dengan ikon SVG, kartu Customizations *on/off*, dan *slash command* langsung di chat).

**Windows (PowerShell):**
```powershell
New-Item -ItemType Directory -Force -Path "$HOME\.gemini\config\plugins" | Out-Null
Copy-Item ".\plugins\code-lyric-video" "$HOME\.gemini\config\plugins\code-lyric-video" -Recurse -Force
Copy-Item ".\plugins\polaroid-lyric-video" "$HOME\.gemini\config\plugins\polaroid-lyric-video" -Recurse -Force
```

**macOS / Linux:**
```bash
mkdir -p ~/.gemini/config/plugins
cp -R ./plugins/code-lyric-video ~/.gemini/config/plugins/
cp -R ./plugins/polaroid-lyric-video ~/.gemini/config/plugins/
```

**Cara Pakai di Google Antigravity:**
1. Plugin langsung terdeteksi otomatis di menu **Customizations -> Plugins** (`Coding (3D IDE Lyric Video)` & `Polaroid (3D Analog Scrapbook Lyric Video)`).
2. Di kolom chat Antigravity, ketik `/code-lyric-video` atau `/polaroid-lyric-video` diikuti link YouTube, atau lampirkan file MP3 langsung ke chat:
```text
/code-lyric-video https://www.youtube.com/watch?v=gOsM-DYAEhY
```
```text
/polaroid-lyric-video
(sambil upload file .mp3 di chat)
```

---

## Struktur Repositori

```text
lyric-video-skills/
├── plugins/
│   ├── code-lyric-video/          # Plugin bundle Style "Coding" (Google Antigravity)
│   └── polaroid-lyric-video/      # Plugin bundle Style "Polaroid" (Google Antigravity)
├── skills/
│   ├── code-lyric-video/          # Skill standalone (/code-lyric-video — Claude Code & Gemini CLI)
│   │   ├── SKILL.md
│   │   ├── assets/template.html
│   │   └── scripts/{fetch_audio.py, align_lyrics.py, render_video.py}
│   └── polaroid-lyric-video/      # Skill standalone (/polaroid-lyric-video — Claude Code & Gemini CLI)
│       ├── SKILL.md
│       ├── assets/template.html
│       └── scripts/{fetch_audio.py, align_lyrics.py, render_polaroid.py}
├── examples/
│   ├── coding_demo.gif            # Animasi preview Style "Coding"
│   └── polaroid_demo.gif          # Animasi preview Style "Polaroid"
├── install.ps1                    # Installer otomatis Windows
├── install.sh                     # Installer otomatis macOS / Linux
├── requirements.txt
└── LICENSE                        # MIT License
```

---

## Lisensi

Dirilis secara terbuka di bawah [MIT License](LICENSE).
