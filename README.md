# 3D Lyric Video Skills (`Coding`, `Polaroid` & `Ink` — 60fps WebGL2)

Koleksi **AI Agent Skills & Plugins Open-Source** untuk mengubah **link YouTube** atau **file MP3/audio** menjadi video lirik vertikal **`1080×1920` (`9:16`, `60 fps`)** sinematik 3D secara otomatis — lengkap dengan pemilihan otomatis bagian **Reff / Hook / Puncak Emosional** paling menyentuh, sinkronisasi vokal presisi milidetik (*Whisper + 20ms Vocal-Band Onset Lock*), dan akselerasi GPU (*Direct3D11 / Metal / EGL*).

Mendukung penuh **Claude Code**, **Gemini CLI**, dan **Google Antigravity**.

---

## Preview Hasil Style (`1080×1920` · `60 FPS`)

| Style 1: `"Coding"`<br/>(`/code-lyric-video`) | Style 2: `"Polaroid"`<br/>(`/polaroid-lyric-video`) | Style 3: `"Ink"`<br/>(`/ink-lyric-video`) |
| :---: | :---: | :---: |
| <img src="examples/coding_demo.gif" width="245" alt="Coding Style Demo" /> | <img src="examples/polaroid_demo.gif" width="245" alt="Polaroid Style Demo" /> | <img src="examples/ink_demo.gif" width="245" alt="Ink Style Demo" /> |
| **3D Glowing VS Code IDE**<br/>*IntelliSense Autocomplete, Cyan Pills, Shallow DoF, Terminal `bun run` + Wide 3D Pull-Back* | **3D Analog Polaroid & Scrapbook**<br/>*Developing Photos, Fountain-Pen Circles, Crimson Memory Threads + 35mm Grain* | **Realistic Spiral Notebook & Gel-Pen Ink**<br/>*Real White Spiral Paper (`TGL, / /`), Easy-to-Read Upright Gel-Pen Ink (No Pen Graphic), Credible LRCLIB Lyrics + 3D Pull-Back* |

---

## Fitur Utama

- **1-Prompt Otomatis Pilih Hook / Reff Terbaik**: Cukup kirim `/code-lyric-video <link-youtube/mp3>`, `/polaroid-lyric-video <link-youtube/mp3>`, atau `/ink-lyric-video <link-youtube/mp3>`. Agent otomatis mengunduh audio (`yt-dlp`), membaca kurva *Most Replayed* YouTube + transkripsi lagu penuh untuk memilih potongan `45–59 detik` paling viral/menyentuh (Reff/Klimaks), menjelaskan alasannya, lalu langsung merender video sampai selesai.
- **Lirik Resmi Kredibel (`LRCLIB.net`) + Word-Level Vocal Sync**: Mengambil lirik resmi + *synced LRC* dari `LRCLIB.net` (`fetch_lyrics.py`) sebelum digabungkan dengan OpenAI Whisper (`--model turbo`) dan deteksi energi frekuensi vokal (`320–3400 Hz`), sehingga **0% kata salah dengar/typo** dan setiap kata muncul tepat di milidetik penyanyi mulai bernyanyi.
- **True 3D Perspective + 120Hz Spring Camera**: Seluruh adegan dirender di ruang 3D WebGL2 dengan kamera *critically-damped spring* halus `60 fps` serta ditutup *wide 3D pull-back*.
- **Multi-Worker Hardware GPU Render**: Merender paralel 4 worker memakai GPU lokal (`Direct3D11` di Windows, `Metal` di macOS, `EGL` di Linux) langsung menjadi H.264 `BT.709` siap upload ke TikTok, Instagram Reels, dan YouTube Shorts.
- **Mode *One-Shot Zero-Quota CLI* (`make_video.py`)**: Bisa dijalankan langsung dari Terminal/PowerShell **tanpa memakan kuota token AI sama sekali (0% kuota)**, atau dijalankan dalam **1 putaran (*1-Turn Fast Path*)** di dalam AI Agent untuk menghemat ~85–90% token!

---

## Mode Cepat *Zero-Quota* (Langsung dari Terminal Tanpa Kuota AI)

Kalau ingin membuat video 100% lokal tanpa memakai kuota Claude / Gemini / Antigravity sama sekali, jalankan `make_video.py`:

```powershell
# Style Coding (3D VS Code TypeScript IDE)
python make_video.py "https://youtu.be/4cauU2IpFyA" --style coding

# Style Ink (Buku Tulis Spiral & Tinta Gel Asli)
python make_video.py "https://youtu.be/lEi_XBg2Fpk" --style ink

# Style Polaroid (3D Analog Scrapbook & Darkroom)
python make_video.py "./lagu.mp3" --title "Enau - Sesi Potret" --style polaroid
```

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

Jalankan installer otomatis untuk memasang dependensi Python, Chromium WebGL2, sekaligus mendaftarkan ketiga skill (`Coding`, `Polaroid`, `Ink`) ke **Claude Code**, **Gemini CLI**, dan **Google Antigravity** sekaligus:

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
Copy-Item ".\skills\*" "$HOME\.claude\skills\" -Recurse -Force
```

**macOS / Linux:**
```bash
mkdir -p ~/.claude/skills
cp -R ./skills/* ~/.claude/skills/
```

**Cara Pakai di Claude Code:**
Buka `claude` di terminal proyek mana pun, lalu ketik langsung:
```text
/code-lyric-video https://youtu.be/gOsM-DYAEhY
/polaroid-lyric-video ./lagu.mp3
/ink-lyric-video https://youtu.be/uP_iLS38Tdo
```

---

### 2. Gemini CLI (`~/.gemini/skills/`)

Gemini CLI membaca skill pengguna secara global dari `~/.gemini/skills/` (atau alias lintas-agent `~/.agents/skills/`).

**Windows (PowerShell):**
```powershell
New-Item -ItemType Directory -Force -Path "$HOME\.gemini\skills" | Out-Null
Copy-Item ".\skills\*" "$HOME\.gemini\skills\" -Recurse -Force
```

**macOS / Linux:**
```bash
mkdir -p ~/.gemini/skills
cp -R ./skills/* ~/.gemini/skills/
```

**Cara Pakai di Gemini CLI:**
Jalankan `gemini` di terminal (cek daftar skill aktif dengan `/skills`), lalu kirim prompt:
```text
Gunakan skill ink-lyric-video untuk membuat video dari https://youtu.be/uP_iLS38Tdo
```

---

### 3. Google Antigravity (`~/.gemini/config/plugins/`)

Di **Google Antigravity**, ketiga style ini dikemas sebagai **Plugin penuh** (lengkap dengan ikon SVG, kartu Customizations *on/off*, dan *slash command* langsung di chat).

**Windows (PowerShell):**
```powershell
New-Item -ItemType Directory -Force -Path "$HOME\.gemini\config\plugins" | Out-Null
Copy-Item ".\plugins\*" "$HOME\.gemini\config\plugins\" -Recurse -Force
```

**macOS / Linux:**
```bash
mkdir -p ~/.gemini/config/plugins
cp -R ./plugins/* ~/.gemini/config/plugins/
```

**Cara Pakai di Google Antigravity:**
1. Ketiga plugin langsung aktif otomatis di menu **Customizations -> Plugins** (`Coding`, `Polaroid`, dan `Ink`).
2. Di kolom chat Antigravity, panggil salah satu *slash command* diikuti link YouTube atau file MP3:
```text
/code-lyric-video https://www.youtube.com/watch?v=gOsM-DYAEhY
/polaroid-lyric-video https://www.youtube.com/watch?v=xxxx
/ink-lyric-video https://youtu.be/uP_iLS38Tdo
```

---

## Struktur Repositori

```text
lyric-video-skills/
├── plugins/
│   ├── code-lyric-video/          # Plugin Style "Coding" (Google Antigravity)
│   ├── polaroid-lyric-video/      # Plugin Style "Polaroid" (Google Antigravity)
│   └── ink-lyric-video/           # Plugin Style "Ink" (Google Antigravity)
├── skills/
│   ├── code-lyric-video/          # Skill /code-lyric-video (Claude Code & Gemini CLI)
│   ├── polaroid-lyric-video/      # Skill /polaroid-lyric-video (Claude Code & Gemini CLI)
│   └── ink-lyric-video/           # Skill /ink-lyric-video (Claude Code & Gemini CLI)
├── examples/
│   ├── coding_demo.gif            # Animasi preview Style "Coding"
│   ├── polaroid_demo.gif          # Animasi preview Style "Polaroid"
│   └── ink_demo.gif               # Animasi preview Style "Ink"
├── install.ps1                    # Installer otomatis Windows
├── install.sh                     # Installer otomatis macOS / Linux
├── requirements.txt
└── LICENSE                        # MIT License
```

---

## Lisensi

Dirilis secara terbuka di bawah [MIT License](LICENSE). Font tulisan tangan yang tertanam pada style `Ink` (*Shadows Into Light Two* & *Handlee*) berlisensi terbuka di bawah **SIL Open Font License 1.1**.
