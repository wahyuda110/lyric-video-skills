# 3D Lyric Video Skills (`Coding` & `Polaroid` — 60fps WebGL2)

Koleksi **AI Agent Skills & Plugins Open-Source** untuk mengubah **link YouTube** atau **file MP3/audio** menjadi video lirik vertikal **`1080×1920` (`9:16`, `60 fps`)** sinematik 3D secara otomatis — lengkap dengan pemilihan otomatis bagian **Reff / Hook / Puncak Emosional** paling menyentuh, sinkronisasi vokal presisi milidetik (*Whisper + 20ms Vocal-Band Onset Lock*), dan akselerasi GPU (*Direct3D11 / Metal / EGL*).

Kompatibel untuk **Google Antigravity**, **Claude Code**, **Cursor**, **Codex**, dan **Gemini CLI**.

---

## Preview Hasil Style (`1080×1920` · `60 FPS`)

| Style 1: `"Coding"` (`/code-lyric-video`) | Style 2: `"Polaroid"` (`/polaroid-lyric-video`) |
| :---: | :---: |
| <img src="examples/coding_demo.gif" width="300" alt="Coding Style Demo" /> | <img src="examples/polaroid_demo.gif" width="300" alt="Polaroid Style Demo" /> |
| **3D Glowing VS Code / TypeScript IDE**<br/>*IntelliSense Autocomplete, Cyan Highlight Pills, Shallow DoF + Chromatic Aberration, Terminal `bun run` Outro + Wide 3D Pull-Back* | **3D Analog Polaroid & Scrapbook Journal**<br/>*Developing Instant Photos, Fountain-Pen Circles & Amber Highlighter, Crimson Memory Threads, Tungsten Dust Bokeh + 35mm Grain* |

<details>
<summary><b>Lihat 12-Panel Contact Sheet Resolusi Penuh</b></summary>

### Style 1 — `Coding` (`scaredToBeLonely.ts`)
![Coding Contact Sheet](examples/coding_contact_sheet.jpg)

### Style 2 — `Polaroid` (`SESI POTRET`)
![Polaroid Contact Sheet](examples/polaroid_contact_sheet.jpg)

</details>

---

## Fitur Utama

- **1-Prompt Otomatis Pilih Hook / Reff Terbaik**: Cukup kirim `/code-lyric-video <link-youtube-atau-mp3>` atau `/polaroid-lyric-video <link-youtube-atau-mp3>`. Agent otomatis mengunduh audio (`yt-dlp`), membaca kurva *Most Replayed* YouTube + transkripsi lagu penuh untuk memilih potongan `45–59 detik` paling viral/menyentuh (Reff/Klimaks), menjelaskan alasannya, lalu langsung merender video sampai selesai.
- **Word-Level Vocal Sync + 20ms Onset Tightening**: Menggabungkan OpenAI Whisper (`--model turbo`), *SequenceMatcher* lirik resmi (bebas salah eja), dan deteksi energi frekuensi vokal (`320–3400 Hz`) agar setiap kata muncul tepat di milidetik penyanyi mulai bernyanyi.
- **True 3D Perspective + 120Hz Spring Camera**: Bukan *slide* presentasi datar — seluruh adegan dirender di ruang 3D WebGL2 dengan kamera *critically-damped spring* yang halus pada `60 fps` serta ditutup *wide 3D pull-back*.
- **Multi-Worker Hardware GPU Render**: Merender paralel 4 worker memakai GPU lokal (`Direct3D11` di Windows, `Metal` di macOS, `EGL` di Linux) langsung menjadi H.264 `BT.709` siap upload ke TikTok, Instagram Reels, dan YouTube Shorts.

---

## Prasyarat Sistem

1. **Python 3.10+**
2. **FFmpeg** tersedia di `PATH`:
   - Windows: `winget install Gyan.FFmpeg`
   - macOS: `brew install ffmpeg`
   - Ubuntu/Debian: `sudo apt install ffmpeg`

---

## Cara Instalasi Cepat (1 Perintah)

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

Script installer otomatis memasang dependensi Python (`openai-whisper`, `playwright`, `yt-dlp`, `numpy`, `scipy`, `opencv-python`, `pillow`), mengunduh browser Chromium headless untuk WebGL2, dan menyalin skill ke:
- `~/.gemini/config/plugins/` (**Google Antigravity**)
- `~/.claude/skills/` (**Claude Code**)
- `~/.agents/skills/` (**Codex / Cursor / Gemini CLI**)

---

## Cara Penggunaan di Chat AI Agent

Setelah terpasang, cukup panggil *slash command* dengan **Link YouTube** atau **file MP3**:

### 1. Pakai Link YouTube (Otomatis Cari Reff / Hook Paling Menyentuh)
```text
/code-lyric-video https://www.youtube.com/watch?v=gOsM-DYAEhY
```
atau untuk lagu galau / akustik / indie:
```text
/polaroid-lyric-video https://www.youtube.com/watch?v=xxxx
```

### 2. Upload File MP3 / Audio Langsung di Chat
Upload file `.mp3` / `.wav` / `.m4a` ke chat, lalu ketik:
```text
/code-lyric-video
```
atau:
```text
/polaroid-lyric-video
```

### 3. Request Menit Spesifik (Opsional)
Kalau ingin memilih bagian sendiri:
```text
/polaroid-lyric-video https://youtu.be/xxxx ambil bagian menit 02:36 sampai 03:35
```

---

## Struktur Repositori

```text
lyric-video-skills/
├── plugins/
│   ├── code-lyric-video/          # Plugin bundle Style "Coding" (Antigravity)
│   └── polaroid-lyric-video/      # Plugin bundle Style "Polaroid" (Antigravity)
├── skills/
│   ├── code-lyric-video/          # Standalone Agent Skill (/code-lyric-video)
│   │   ├── SKILL.md
│   │   ├── assets/template.html
│   │   └── scripts/{fetch_audio.py, align_lyrics.py, render_video.py}
│   └── polaroid-lyric-video/      # Standalone Agent Skill (/polaroid-lyric-video)
│       ├── SKILL.md
│       ├── assets/template.html
│       └── scripts/{fetch_audio.py, align_lyrics.py, render_polaroid.py}
├── examples/                      # GIF animasi & 12-panel contact sheet contoh hasil
├── install.ps1                    # Installer otomatis Windows
├── install.sh                     # Installer otomatis macOS / Linux
├── requirements.txt
└── LICENSE                        # MIT License
```

---

## Lisensi

Dirilis secara terbuka di bawah [MIT License](LICENSE) — bebas dipakai, dimodifikasi, dan dikembangkan untuk membuat style video lirik baru lainnya.
