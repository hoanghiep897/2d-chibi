# nhan-vat-chibi

Claude Code skill: vẽ nhân vật chibi 2D bằng code (Python → SVG → PNG) theo bộ quy tắc
có số đo, làm hoạt ảnh và cảnh đánh nhau có camera, hiệu ứng, âm thanh, xuất MP4.

- Cách dùng cho Claude: [SKILL.md](SKILL.md)
- Quy tắc vẽ: [references/quy-tac-ve.md](references/quy-tac-ve.md)
- Sổ lỗi đã gặp: [references/so-loi.md](references/so-loi.md)

Cài: clone repo này thành `~/.claude/skills/nhan-vat-chibi`, rồi
`python3 -m pip install cairosvg pillow numpy` và `brew install cairo ffmpeg`.

Kiểm tra: `cd scripts && DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib python3 -m pytest tests -q`
