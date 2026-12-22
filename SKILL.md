---
name: nhan-vat-chibi
description: Vẽ nhân vật chibi 2D bằng code (Python → SVG → PNG) theo một bộ quy tắc có số đo, rồi làm hoạt ảnh — đi bộ, lướt, nhào lộn, gật đầu, lắc đầu, giật mình, run rẩy, tung khói biến/hiện, đấm, vung vũ khí, gọi sét, dựng cảnh đánh nhau có camera, hiệu ứng và âm thanh, xuất MP4. Dùng khi người dùng muốn tạo hoặc sửa nhân vật hoạt hình chibi, thêm biểu cảm, cho nhân vật cử động, hoặc gõ kiểu "làm cảnh A đấu với B", "vẽ thêm nhân vật X theo bộ quy tắc", "cho nhân vật nhảy qua đầu Y". Làm cả phim ngắn dọc 9:16 có lồng tiếng từ file ghi âm, phụ đề, nhạc theo cảnh có tiếng nhấn hài. Có sẵn dàn Marvel (Thor, Loki, Hulk, Iron Man, Captain America, Spider-Man, Black Widow, Thanos, Doctor Strange, Doctor Doom, Deadpool, Groot, Ant-Man, Bruce Banner, Shang-Chi, Gambit; Hulk đeo găng vô cực) và DC (Superman, Batman, Wonder Woman), mỗi nhân vật có chiêu riêng kèm hiệu ứng và tiếng (ném búa, bắn tơ, tia repulsor, khiên phép, cổng không gian, búng tay...).
---

# Nhân vật chibi + hoạt ảnh

Claude không vẽ tay: mọi nhân vật là code đọc số đo từ `scripts/chibi/style.py`
rồi sinh SVG. Bộ phận dùng chung (thân, đầu, mặt, bàn tay) nằm trong `parts.py`:
**sửa một hàm, cả dàn đổi theo.**

Đường dẫn trong file này tính từ thư mục skill. Lệnh chạy từ `scripts/`.
Cần: Python 3.10+, `pip install cairosvg pillow numpy`, `brew install cairo`, `ffmpeg`.

## Quy trình 1 — Tạo hoặc sửa nhân vật

1. Đọc `references/quy-tac-ve.md` (tỉ lệ theo D, luật chơi, 6 biểu cảm).
2. Đọc `references/tao-nhan-vat-moi.md`, rồi viết `Look` mới trong
   `scripts/chibi/cast/<nhom>.py` và gộp vào `cast/__init__.py`.
   Nhận diện bằng 1–2 dấu hiệu ai cũng biết (tóc, mũ, màu áo, món đồ cầm tay).
3. Xuất ảnh: `python3 xuat_nhan_vat.py --out <thu-muc> <key>`
   → `bieu-cam_<key>.png` (6 biểu cảm) và `dan-nhan-vat.png`.
   Lệnh tự kiểm tra trước khi xuất (`chibi/kiem_tra.py`): đủ 6 biểu cảm, đạo cụ
   nằm trên bàn tay, cao 2.0–2.3D, tóc/mũ không che mắt.
4. **Tự mở ảnh ra soi** từng ô. Đặt cạnh nhân vật cũ để so: cùng độ dày viền, cùng cỡ đầu?
5. Người dùng chê → sửa đúng chỗ, ưu tiên sửa hàm dùng chung nếu lỗi chung.
   Từ mơ hồ ("cải thiện", "đẹp hơn") → hỏi lại hoặc xin ảnh mẫu cắt sát; KHÔNG tự thêm chi tiết.

## Quy trình 2 — Làm hoạt ảnh / cảnh đánh nhau

1. Đọc `references/hoat-anh.md`: danh mục động tác, camera, hiệu ứng, âm thanh.
2. Chia cảnh thành 3–4 nhịp rõ ràng (đối đầu → ra chiêu → phản công → kết).
   Viết `scripts/scenes/<ten>.py` có hàm `build() -> Scene`, theo mẫu
   `scenes/mau_thor_loki.py`. Mỗi nhân vật: `Actor(...).do(<động tác>...)`.
3. Camera bám hành động: đẩy cận lúc lấy đà, lia theo cú lao, giật vào lúc va chạm
   rồi lùi ra, mở rộng khi bật nhảy. Rung khung tự có khi va chạm / tiếp đất.
4. Soi khung TRƯỚC khi render:
   `python3 dung_canh.py scenes/<ten>.py --hits --stills 1.0,4.5 --out-dir <check>`
   (`--hits` xuất mọi khung va chạm). Mở từng ảnh: tay có bị che? vũ khí có trúng đích?
   chữ tiếng Việt có lỗi ô vuông? nhân vật có đứng sai chỗ?
5. Render: `python3 dung_canh.py scenes/<ten>.py --out <file>.mp4`
   (`--scale 0.5` để xem nháp). Kiểm tra cảnh tự chạy trước: vị trí liền mạch giữa
   các nhịp, thứ tự lớp đúng.
6. Xem lại cả đoạn liền mạch (tạo bảng khung bằng ffmpeg `tile`) rồi mới bàn giao.
   Lỗi logic thị giác giữa các nhịp chỉ mắt mới thấy.

## Quy trình 3 — Phim ngắn có thoại (dọc 9:16, lồng tiếng)

1. Đọc `references/phim-ngan.md`.
2. Tách từng câu thoại trong file ghi âm (`silencedetect`), đối chiếu với kịch bản.
3. Nhân vật chưa có thì vẽ theo Quy trình 1. Nhân vật tháo mặt nạ / đổi đồ thì dùng `Look.alt`.
4. Viết file cảnh (mẫu `scenes/mau_phim_doc.py`):
   - thoại: `add_line(...)`;
   - bàn, biển, cảnh cận: `Decor`;
   - khung dọc: `width=1080, height=1920`.
5. Mặc định KHÔNG có nhạc nền (người dùng đã chê cả vòng nhạc lẫn nhạc theo cảnh): `music=0`.
   Chỉ thêm `chibi/nhac.py` khi được yêu cầu.
6. Bỏ khoảng chờ: dựng thoáng rồi `return tighten_auto(draft, lead=0.4, min_len=0.8)` (`chibi/nhip.py`)
   để cắt các đoạn nhân vật đứng nhìn nhau, mỗi phản ứng còn 0,4 s.
7. Soi khung từng nhịp và từng chỗ nối, render, kiểm tra bằng `ffprobe` và bảng khung rồi mới bàn giao.

## Bắt buộc

- Đọc `references/so-loi.md` trước khi sửa code. Gặp lỗi mới → **ghi thêm vào sổ lỗi**
  (triệu chứng, nguyên nhân, cách sửa) và nếu được thì thêm một kiểm tra vào `kiem_tra.py`.
- Không sửa `style.py` cho riêng một nhân vật; dùng trường của `Look` (`scale`, `hand_scale`...).
- Âm thanh mặc định là tổng hợp bằng numpy (không cần ghi nguồn). Thay bằng file thật
  qua `--sfx-dir`: phải ghi nguồn tác giả nếu giấy phép yêu cầu.
- Nhân vật có bản quyền (Marvel...) chỉ nên dùng cho fan-art / thử nghiệm; đăng kênh
  kiếm tiền có thể bị khiếu nại bản quyền.

## Tệp

| Tệp | Việc |
|---|---|
| `scripts/chibi/style.py` | mọi số đo (đơn vị D) và màu |
| `scripts/chibi/parts.py` | thân, đầu, tai, mặt 6 biểu cảm, ký hiệu, bàn tay |
| `scripts/chibi/character.py` | `Look` (trang phục) + `Pose` (tư thế) → 3 lớp |
| `scripts/chibi/cast/` | dàn nhân vật theo nhóm (`marvel.py`, `dc.py`, `doi_thuong.py` người thường; `common.py` tóc/râu/áo dùng chung) |
| `scripts/chibi/motion.py` | thư viện động tác |
| `scripts/chibi/tuong_tac.py` | động tác hai người và lối vào: ôm, đứng cứng, đu dây vào cảnh, dấu "?", biến hình (`Shapeshift`) |
| `scripts/chibi/hai.py` | hài tục: `Fart` (xì hơi, mây xanh), `Gag` (ngửi thấy mùi), `PeeDance` (mót tè), `Strain` (gồng nhấc), `Bellyache` (đau bụng), thanh `censor`, mây đánh nhau `brawl`, cuộn giấy vệ sinh |
| `scripts/chibi/chieu.py`, `chieu_dc.py` | chiêu riêng từng nhân vật (ném búa, bắn tơ, mắt nhiệt, dây thừng...), có `.hit` |
| `scripts/chibi/fx_chieu.py` | hiệu ứng của chiêu: mandala, cổng, tia, điện, tơ, sóng đất, tan biến |
| `scripts/chibi/fx_registry.py` | `register_fx`: thêm hiệu ứng mới không phải sửa `scene.py` |
| `scripts/chibi/fx.py` | khói, bụi, sao va chạm, chữ tượng thanh, sét, bong bóng thoại |
| `scripts/chibi/scene.py` | cảnh, camera, ghép lớp; `Caption` phụ đề, `Voice` lồng tiếng, `Decor` bàn ghế / cảnh cận |
| `scripts/chibi/loi_thoai.py` | `add_line`: thoại = miệng mấp máy + giọng + phụ đề |
| `scripts/chibi/audio.py` | tiếng động tổng hợp, nhạc nền, trộn thoại (tự hạ nhạc dưới thoại) |
| `scripts/chibi/nhip.py` | tìm và cắt khoảng chờ (không ai nói, không ai cử động) |
| `scripts/chibi/nhac.py` | nhạc theo cảnh cho phim: đoạn nhạc `Cue` + tiếng nhấn `Sting` (rimshot, kèn buồn...) |
| `scripts/chibi/kiem_tra.py` | tự kiểm tra các lỗi trong sổ lỗi |
| `scripts/xuat_nhan_vat.py` | xuất bảng biểu cảm + dàn nhân vật |
| `scripts/dung_canh.py` | soi khung / render MP4 |
| `scripts/scenes/` | cảnh mẫu: `mau_thor_loki.py`, `trinh_dien_chieu.py` (Marvel), `trinh_dien_dc.py` (DC), `mau_phim_doc.py` (phim dọc có thoại) |
| `scripts/tests/` | `python3 -m pytest scripts/tests` |
