# Phim ngắn có thoại (dọc 9:16, lồng tiếng, phụ đề)

Mẫu đầy đủ: một phim 60 giây gồm 7 cảnh, 8 câu thoại, có cắt cảnh và cảnh cận ảnh.
Cấu trúc như dưới đây; tham khảo `scenes/mau_phim_doc.py`.

## 1. Tách thoại

Người dùng thường thu nhiều câu chung một file, mỗi câu cách nhau khoảng 1 giây.

```bash
ffmpeg -i child.mp3 -af silencedetect=noise=-35dB:d=0.45 -f null - 2>&1 | grep silence_
```

Cắt mỗi câu ra một file wav 48 kHz mono, chừa 0,05 s đầu và 0,1 s cuối, fade 20–40 ms.
Câu có quãng ngừng ngắn bên trong ("I am… Doctor Doom") thì giữ nguyên thành một câu.
Đối chiếu số câu và độ dài với kịch bản trước khi dựng.

Cắt bằng bộ lọc trên âm đã giải mã, KHÔNG dùng `-ss` sau `-i` (gần cuối mp3 ra toàn im lặng, so-loi #21):

```bash
ffmpeg -i child.mp3 -af "atrim=start=5.78:end=8.2,asetpts=PTS-STARTPTS,afade=t=in:d=0.02" \
  -ar 48000 -ac 1 -c:a pcm_s16le voice/08.wav
```

Đo đỉnh từng file (`-af volumedetect`): mọi câu phải gần nhau, khoảng -2 dB. `add_line` báo lỗi nếu clip im lặng.

## 2. Khung dọc

```python
Scene(..., width=1080, height=1920, d_px=240, ground_at=0.68, caption_y=0.83)
```
- `d_px=240` cho khung rộng 4,5D. Cảnh rộng có 3 người thì đặt camera zoom khoảng 0,8.
- Giữ đường đất ở 68% chiều cao: `cy = -(ground - 0.5) * world_h / zoom`.
- Tiêu đề dài thì xuống dòng bằng `"\n"` (`"THAT'S NOT\nIRON MAN"`), nếu không chữ bị thu rất nhỏ.

## 3. Thoại: `chibi/loi_thoai.add_line`

```python
voices, caps = [], []
add_line(kid, 5.48, VOICE / "01.wav", "Mom! It's Iron Man!", voices, caps, wide=True)
add_line(None, 54.9, VOICE / "08.wav", "...", voices, caps)   # nói ngoài khung hình
Scene(..., voices=voices, captions=caps, music=0.35)
```
Một lệnh làm ba việc:
- Thêm `Talk`: miệng mấp máy theo độ to của chính file thoại, tính trên từng hình on twos.
- Đặt file vào nhạc nền.
- Hiện phụ đề suốt câu.

Mặt nạ kín (Doom, Iron Man đội mũ) thì không thấy miệng, chỉ có đầu nhún nhẹ.

Âm thanh khi có thoại:
- SFX giảm còn 60%.
- `music` là mức nhạc nền tổng hợp (khoảng 0,3–0,4). Nhạc tự hạ còn 40% dưới mỗi câu thoại.

## 4. Cắt cảnh, bàn ghế, cảnh cận

- **Cắt cứng:** hai `CamKey` cách nhau một khung (`cut()` trong phim mẫu). Diễn viên cảnh cũ
  `Vanish(t)`, diễn viên cảnh mới là `Actor` khác, `Appear(t)` ... `Vanish(t2)`.
- **Bàn, biển, phông phòng:** dùng `Decor(t0, t1, draw, layer=..., screen=False)`.
  - Bàn che thân nhưng không che tay thì đặt `layer="fx_under"`.
  - Phông phòng đặt `layer="background"`.
- **Cảnh cận ảnh / vật** (toàn màn hình): dùng `Decor(..., screen=True)`, vẽ theo pixel.
  Có thể dán nhân vật vào bằng `draw(look, Pose(...))`.

## 5. Trang phục thứ hai, đạo cụ đổi trạng thái

- `Look.alt`: bộ trang phục thứ hai, mặc khi `Pose.alt` bật.
  - `Unmask(t)` tự đưa tay lên mặt, đổi trang phục ở giữa động tác, rồi hạ tay cầm mặt nạ.
  - `SetAlt(t)` đổi ngay lập tức.
- Đạo cụ đọc `p.alt` để đổi trạng thái, ví dụ điện thoại sáng → cháy đen (`THOR_PHONE`).
- `SetPose(t, pose=(("show_prop", False),))`: cất đạo cụ từ lúc t. Đạo cụ cầm trên tay sẽ che
  mất bàn tay khi nhân vật với tay ra.

## 6. Động tác hay dùng trong phim

| Động tác | Việc |
|---|---|
| `Walk(t, dur, dx, steps=True)` | đi/chạy kèm tiếng bước chân |
| `DropIn(t)` / `LiftOff(t)` | đáp từ trời xuống (bụi, rung) / bay vút đi |
| `Reach(t, dur, to=(dx, dy))` | đưa tay ra (chỉ, chìa điện thoại, với lấy) rồi thu về |
| `Scribble(t, dur, at=...)` | cúi đầu ký tên / viết |
| `Effect(t, name=..., x=..., y=..., life=..., sound=..., params=...)` | bắn một hiệu ứng bất kỳ: `portal`, `arcs`, `bracelet_burst`, `star`, `smoke` (`size`), `word` (`word`, `size`) |

`Effect` luôn truyền tham số bằng tên (`name=`, `x=`): tham số vị trí thứ hai là `dur`.

## 7. Soi trước khi render

Dựng xong, xuất 12–16 ảnh tĩnh ở mỗi nhịp và câu thoại, ghép thành một bảng rồi xem.
Hay sai nhất:
- hiệu ứng quá to trong cảnh cận (chỉnh `size`);
- đạo cụ che tay;
- người đứng chồng lên nhau khi người mới bước vào.

Render 60 giây dọc mất vài phút; dùng `--scale 0.5` để xem nháp.
