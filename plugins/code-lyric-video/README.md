# 3D Code Lyric Video (`code-lyric-video`)

Plugin Antigravity untuk membuat video lirik koding bergaya **VS Code / TypeScript 3D Glowing 60fps (`1080×1920` 9:16)** yang sinkron kata demi kata dengan lagu/MP3:

- **Word-Level Vocal Sync**: Transkripsi & perataan kata presisi milidetik dengan OpenAI Whisper (`scripts/align_lyrics.py`).
- **60fps 3D Spring Camera**: Kamera perspektif 3D dengan *critically-damped spring* yang mengikuti kursor ketikan secara mulus, lengkap dengan rotasi perspektif dan *wide pull-back* di akhir lagu.
- **WebGL2 Optical Lens Shader**: Efek *shallow depth-of-field (tilt-shift)*, *radial RGB chromatic aberration*, *warm incandescent caret torch bloom*, serta latar kosmik berbintang.
- **IDE Micro-Interactions**: Popup *IntelliSense Autocomplete* (`[ƒ]`, `[A]`, `[□]`), *cyan-teal word highlight pill*, status bar `Brs/Kol` dinamis, dan panel `TERMINAL` (`bun run <lagu>.ts` → `✓ selesai — 0 galat`) dengan suara *mechanical switch* di outro.
