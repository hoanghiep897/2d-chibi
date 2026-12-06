# Sổ lỗi đã gặp và cách sửa

Phần quý nhất của skill. Mỗi lần Claude làm sai: sửa xong thì **ghi thêm vào đây**,
và nếu kiểm tra tự động được thì thêm một hàm vào `chibi/kiem_tra.py`.

Các lỗi đánh dấu [video] là bài học từ video gốc; [demo] là lỗi gặp khi dựng skill này.

---

### 1. "Cải thiện" bị hiểu thành "thêm chi tiết" [video]
- **Triệu chứng:** hỏi chung "cải thiện bàn tay" → Claude vẽ nắm đấm đủ khớp ngón, lạc phong cách.
- **Sửa:** bàn tay là đĩa tròn đơn giản (`parts.hand`). Gặp từ mơ hồ → hỏi lại hoặc
  xin một ảnh mẫu cắt sát đúng chi tiết. Một ảnh giá trị hơn một đoạn mô tả.

### 2. Vũ khí bị bàn tay / thân che [video]
- **Sửa:** `character.draw` vẽ tay trước rồi mới vẽ đạo cụ, cả hai ở lớp `front`.
- **Kiểm tra:** `check_prop_above_hand`.

### 3. Nhân vật nhảy về chỗ cũ khi chuyển nhịp [video]
- **Triệu chứng:** nhịp 3 Ngộ Không đã lao tới, sang nhịp 4 lại đứng chỗ cũ. Xét từng
  đoạn thì đúng, chỉ xem liền mạch mới thấy.
- **Sửa:** vị trí cộng dồn qua `Actor.state_at`; động tác không bao giờ đặt x tuyệt đối
  (trừ `PoofIn`).
- **Kiểm tra:** `check_scene` so vị trí ngay trước và sau mọi ranh giới động tác.

### 3b. Khung cuối của cú nhảy còn lơ lửng rồi giật xuống [demo]
- **Triệu chứng:** `check_scene` báo Loki "nhảy 0,63D" đúng lúc tiếp đất.
- **Nguyên nhân:** vẽ on twos `on_twos(lt) / dur` không bao giờ chạm 1 trước khi động tác
  kết thúc, nên hình cuối vẫn ở trên không.
- **Sửa:** `held_u(lt, dur)`: hình giữ cuối cùng chính là tư thế kết thúc.

### 4. Tóc hoặc mũ che mắt [demo, phòng ngừa]
- **Sửa:** mép mái tóc luôn cao hơn −0,2D (tâm đầu); mắt ở +0,02D.
- **Kiểm tra:** `check_eyes_visible` so vùng mắt khi có và không có tóc/mũ.

### 5. Bàn tay biến mất đúng lúc chạm má [video]
- **Nguyên nhân:** sao va chạm vẽ đè lên tay.
- **Sửa:** thứ tự lớp cố định: thân < sao < tay < chữ (`kiem_tra.LAYER_ORDER`).
- **Soi:** `dung_canh.py --hits` xuất mọi khung va chạm để mở ra xem.

### 6. Âm thanh miễn phí không phải dùng tuỳ tiện [video]
- Nhiều bản thu (CC BY) yêu cầu ghi nguồn. Mặc định skill dùng tiếng tổng hợp nên
  không cần. Dùng `--sfx-dir` với file tải về → lập danh sách ghi nguồn cho mô tả video.

### 7. Chữ tiếng Việt hiện ô vuông [demo]
- **Triệu chứng:** "Ở đây cơ!", "RẦM!" hiện □ trong khung hình.
- **Nguyên nhân:** font Arial Black / Arial Rounded thiếu dấu tiếng Việt.
- **Sửa:** `svg.text` mặc định `Avenir Next, Arial`. Đổi font → kiểm bằng
  `fc-list :lang=vi family` và soi một khung có chữ.

### 8. Tia sét đánh lệch phía trên đạo cụ 1,6D [demo]
- **Nguyên nhân:** hiệu ứng tính vị trí tay từ trạng thái *đã áp* tư thế của chính
  động tác, rồi cộng thêm độ lệch đó lần nữa.
- **Sửa:** `Actor.events` truyền trạng thái ngay **trước** khi động tác bắt đầu.

### 9. Render treo, tiến trình con 0% CPU [demo]
- **Nguyên nhân:** `multiprocessing` kiểu `fork` sau khi đã nạp cairo/CoreText → deadlock trên macOS.
- **Sửa:** `dung_canh.py` dùng `spawn`; mỗi tiến trình con tự nạp lại cảnh. Không đổi lại thành fork.

### 10. cairo không tìm thấy trên macOS [demo]
- **Triệu chứng:** `OSError: no library called "cairo-2" was found`.
- **Sửa:** `render.ensure_ready()` tự chạy lại với `DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib`.
  Vì vậy mọi lệnh phải là file script (không chạy `python3 -c`), và gọi `ensure_ready()` đầu tiên.

### 11. Râu quai nón khép kín thành vòng "O", nhìn như miệng há [demo]
- **Triệu chứng:** Doctor Strange ở biểu cảm bình thường trông như đang há hốc mồm.
- **Nguyên nhân:** ria và chòm râu vẽ thành một vòng liền quanh miệng; ở cỡ chibi
  mắt người đọc vòng tròn tối dưới mũi là miệng mở.
- **Sửa:** ria một khối riêng trên miệng, chòm râu nhọn riêng dưới cằm, hở hai bên.
  Râu không bao giờ khép kín quanh miệng.

### 12. Mảng tóc bạc tô đặc hiện thành ô vuông [demo]
- **Triệu chứng:** tóc mai bạc của Strange trông như miếng băng dán vuông trên thái dương.
- **Nguyên nhân:** tô một mảng xám đặc có cạnh thẳng cắt ngang mũ tóc.
- **Sửa:** điểm màu tóc phụ bằng 2–3 nét vẽ (stroke) theo hướng tóc, không tô mảng.

### 13. Phản ứng của đối thủ lệch khung trúng đòn [demo, phòng ngừa]
- **Sửa:** mọi chiêu có `.hit`; cảnh lấy `move.hit` làm giờ cho `Startle`/`Knockback`
  của đối thủ thay vì tự cộng số.

### 14. Đạo cụ tối màu cầm trên găng tối thành một cục đen [demo]
- **Triệu chứng:** phi tiêu dơi trên găng xám đen của Batman không nhận ra hình.
- **Sửa:** đạo cụ phải tương phản với màu tay. Không tương phản được thì không cho cầm sẵn;
  chỉ hiện khi ra chiêu (`batarang_svg` chỉ dùng lúc ném).

### 15. Nhân vật đeo mặt nạ mất miệng [demo, phòng ngừa]
- **Nguyên nhân:** `mask_eyes` bỏ cả mắt lẫn miệng của `parts.face`.
- **Sửa:** mặt nạ hở cằm (Batman) tự vẽ miệng trong `mask_eyes` bằng `parts.mouth(...)`.

### 16. Cú bay/nhảy có thời lượng lẻ khung, hình cuối lơ lửng 0,001D [demo]
- **Nguyên nhân:** 1,2 s = 28,8 khung; vẽ on twos nên hình giữ cuối không rơi đúng lúc kết thúc.
- **Sửa:** thời lượng chiêu có nhảy/bay là bội của 1/12 s (1,25 s). Test `test_flying_punch_*` bắt lỗi này.

### 17. Hiệu ứng chiêu không hiện trong cảnh phim [demo]
- **Triệu chứng:** cổng không gian, tia điện gọi bằng `Effect(name="portal")` không vẽ gì.
- **Nguyên nhân:** hiệu ứng chiêu chỉ được đăng ký khi `chibi.chieu` được import; file phim không import.
- **Sửa:** `scene.py` tự import `chieu` ở cuối file. Thêm file chiêu mới thì import nó trong `chieu.py`.

### 18. `Effect(23.4, "arcs", ...)` báo lỗi cộng float với str [demo]
- **Nguyên nhân:** mọi Action có `dur` là tham số thứ hai; "arcs" bị gán vào `dur`.
- **Sửa:** gọi `Effect` bằng tên tham số: `Effect(t, name="arcs", x=..., y=...)`.

### 19. Khói và chữ tượng thanh to tràn khung trong cảnh cận [demo]
- **Sửa:** `smoke` nhận `size` (mặc định 1,3), `word` nhận `size` (mặc định 0,7). Ở zoom 2 trở lên
  dùng khoảng 0,3. Luôn soi khung cận trước khi render.

### 20. Đạo cụ cầm tay che mất bàn tay khi với ra [demo]
- **Triệu chứng:** Doom với tay về phía điện thoại, nhưng chỉ thấy chiếc mặt nạ, không thấy tay.
- **Sửa:** cất đạo cụ trước nhịp đó: `SetPose(t, pose=(("show_prop", False),))`.

### 21. Câu thoại im lặng trong phim, miệng vẫn mấp máy theo phụ đề [phim]
- **Triệu chứng:** 4/8 file cắt từ ghi âm có đỉnh -91 dB; phim vẫn render, nhạc nền che mất chỗ trống.
- **Nguyên nhân:** cắt mp3 bằng `-ss` đặt sau `-i` gần cuối file cho ra toàn số 0.
- **Sửa:** cắt bằng bộ lọc đã giải mã: `-af "atrim=start=S:end=E,asetpts=PTS-STARTPTS"`.
  `add_line` giờ báo lỗi nếu clip có đỉnh dưới khoảng -40 dBFS. Sau khi render, đo
  `volumedetect` từng câu, đừng chỉ đo cả bài.

### 22. Nhạc nền "không hợp" phim hài [phim]
- **Triệu chứng:** người dùng chê nhạc. Một vòng gảy đàn vui chạy suốt 60 s, không đổi theo cảnh.
- **Nguyên nhân:** nhạc không bám nhịp truyện; câu chốt bị nhạc đè, không có chỗ lặng.
- **Sửa (lần 1):** dùng `chibi/nhac.py`: Cue theo từng nhịp, Sting sau câu chốt. Cân Cue theo RMS
  chứ không theo đỉnh (chuẩn theo đỉnh làm nhạc gảy nhỏ hơn tiếng trầm ~8 dB).
- **Kết quả:** người dùng vẫn thấy không hay và chọn bỏ hẳn nhạc. Phim thoại mặc định `music=0`.

### 23. Nhiều đoạn hai nhân vật đứng nhìn nhau 1–3 s [phim]
- **Triệu chứng:** người dùng thấy phim chậm, chờ đợi giữa các câu.
- **Nguyên nhân:** dựng thời gian bằng tay theo kịch bản 60 s, chừa khoảng trống quanh mỗi câu.
- **Sửa:** `tighten_auto(draft, lead=0.4, min_len=0.8)` (`chibi/nhip.py`). Camera trôi chậm
  không được tính là "bận", nếu không các khoảng chờ trong cảnh rộng không bị phát hiện.

### 24. Nhân vật phóng to cho cảnh cận bị báo "chiều cao 1,82D" [phim]
- **Nguyên nhân:** `check_proportion` vẽ vào khung ảnh cố định; `scale=1.9` bị cắt mất phần trên.
- **Sửa:** đo ở `scale=1.0` (tỉ lệ không phụ thuộc kích cỡ). Cảnh cận dùng
  `replace(KID, key="kid_cu", scale=1.9)` thoải mái.

### 25. File cảnh có `@dataclass` riêng: `AttributeError: 'NoneType' object has no attribute '__dict__'` [phim]
- **Nguyên nhân:** `dung_canh.py` nạp file cảnh bằng `importlib` nhưng không ghi module vào
  `sys.modules`; `dataclasses` tìm module theo tên để đọc chú thích kiểu (nhất là khi có
  `from __future__ import annotations`).
- **Sửa:** `load_scene` ghi `sys.modules[spec.name] = mod` trước khi chạy file. Động tác riêng
  của một tập (như `OnCeiling`, `Sound` trong `going-down/canh.py`) cứ viết thẳng vào file cảnh.

### 26. Tiêu đề 7 chữ cái to tràn ra hai mép khung ("WORTHY?") [phim]
- **Nguyên nhân:** `title_card` ước mỗi chữ rộng 0.68 cỡ chữ; chữ hoa rộng như W, M thực tế
  khoảng 0.75.
- **Sửa:** ước 0.78. Tiêu đề 5 chữ trở xuống vẫn giữ cỡ tối đa (h × 0.11). Tiêu đề dài hơn
  10 chữ thì tách dòng bằng `\n`.

### 27. Tiếng kéo dài nghe chói, khó chịu (tiếng tè lúc mở cổng ở cuối "Worthy?") [phim]
- **Triệu chứng:** người xem than đoạn cuối "khó nghe". Đo ra 8 s liền một tiếng xè xè có
  tâm âm sắc ~5 kHz, to ngang giọng thoại (~-11 dB), đè lên hai câu thoại.
- **Nguyên nhân:** `pee()` là nhiễu trắng lọc cao (lọc hộp một lần còn lọt nhiều âm cao), nhân
  1.6; trong cảnh lại phát 3 lần nối nhau. `portal()` có lớp nhiễu `_lowpass(noise, 4)` gần như trắng.
  Tiếng hiệu ứng không bị hạ khi có thoại.
- **Sửa:** `pee()` thành tiếng róc rách trầm (lọc hộp chạy hai lần, dải ~300-1500 Hz, có bọt
  nước), `portal()` thành tiếng vù trầm + chút lấp lánh. Test `test_long_sounds_stay_soft_not_a_harsh_hiss`:
  tiếng dài phải có tâm âm sắc < 1800 Hz và RMS < -14 dB. Tiếng nào dài quá 1 s thì phát
  một lần, tránh đặt trùng câu thoại.

### 28. `from chibi.chieu_dc import LassoBind` báo lỗi import vòng tròn [phim]
- **Triệu chứng:** `ImportError: cannot import name 'CHIEU_DC' from partially initialized module`
  khi file cảnh import thẳng từ `chibi.chieu_dc`. Trong pytest lại không lỗi (vì `chibi.chieu` đã
  được nạp từ test trước).
- **Nguyên nhân:** `chieu_dc` lấy đồ từ `chieu`, còn `chieu` nạp lại `chieu_dc` ở cuối file.
- **Sửa:** luôn import chiêu DC qua `chibi.chieu` (`from chibi.chieu import LassoBind`), giống chiêu
  Marvel.
