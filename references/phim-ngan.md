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
- `music` là mức nhạc (khoảng 0,3–0,4). Nhạc tự hạ còn 40% dưới mỗi câu thoại.

### Nhạc: mặc định không có

Với phim thoại hài, người dùng đã chê cả vòng nhạc chạy suốt lẫn nhạc theo cảnh, và chọn
**bỏ nhạc nền**: chỉ giữ giọng nói và tiếng động (`music=0`, không `score`). Chỉ thêm nhạc khi
người dùng yêu cầu, và hỏi trước họ muốn kiểu gì (hoặc xin file mp3 của họ).

### Nhạc theo cảnh (chỉ khi được yêu cầu): `chibi/nhac.py`

Viết bảng nhạc `SCORE` bám từng nhịp truyện, rồi truyền `Scene(..., music=0.35, score=SCORE)`:

```python
from chibi.nhac import Cue, Sting
SCORE = [Cue(0.0, 2.7, "mystery"), Sting(2.4, "reveal"),   # cổng mở, tháo mặt nạ
         Cue(3.1, 5.2, "sneaky"), Sting(7.0, "boing"),      # sau câu "It's Iron Man!"
         Sting(23.9, "crickets", 0.45),                     # khoảng lặng ngượng
         Sting(46.6, "comic_drop"), Sting(57.35, "button")]
```

| Kiểu nhạc (`Cue`) | Dùng khi |
|---|---|
| `mystery` | mở đầu bí ẩn, cổng không gian, nhân vật lạ xuất hiện |
| `sneaky` | rón rén, khó xử, nhân vật đang tính toán |
| `bouncy` | vui nhộn kiểu sitcom, đi lại, cảnh chuyển |
| `tension` | dồn dập trước một cú (Doom với lấy điện thoại) |
| `heroic` | siêu anh hùng đáp xuống; đặt Cue sớm 0,36 s để hợp âm rơi đúng lúc chạm đất |

| Tiếng nhấn (`Sting`) | Dùng khi |
|---|---|
| `reveal` | "dun dun DUNNN" lộ mặt; nốt dài vào ở 0,62 s |
| `hit` | câu tự xưng oai, cú chốt mạnh |
| `boing` | ngớ người, nhầm lẫn |
| `rimshot` | "ba-dum-tss" sau câu đùa |
| `comic_drop` | kèn buồn khi ai đó bị quê |
| `crickets` | khoảng lặng ngượng ngùng, không có nhạc |
| `riser` | dồn lên trong 0,8 s, đặt trước cú đáp đất |
| `button` | "ta-da" kết phim |

Luật dựng:
- Câu chốt nói trên nền im lặng: không đặt Cue đè lên câu chốt. Đặt Sting ngay SAU câu, cách 0,1 s.
- Sting không bị hạ dưới thoại. Đừng đặt Sting trong lúc đang có người nói.
- Phải có vài nhịp không nhạc. Nhưng đừng để im lặng tuyệt đối quá 2 s: trên điện thoại nghe
  như lỗi tiếng, nên lấp bằng `crickets` hoặc SFX.
- Các Cue tự cân theo độ to trung bình (RMS), nên `level` chỉ dùng để chỉnh nhẹ (0,6–1,2).
- Sửa nhạc không cần vẽ lại hình: `dung_canh.py <cảnh> --out <video.mp4> --audio-only` (khoảng 5 s).
- Không nghe được thì đo: `volumedetect` từng đoạn. Thoại cao hơn nhạc ít nhất 5 dB, và không
  có giây nào -91 dB ngoài chủ ý.

### Bỏ khoảng chờ: `chibi/nhip.py`

Phim dựng thoáng tay dễ có những đoạn 1–3 s hai nhân vật đứng nhìn nhau (người dùng đã chê).
Viết thời gian thoáng, rồi cuối `build()`:

```python
draft = Scene(...)
return tighten_auto(draft, lead=0.4, min_len=0.8)
```
- "Bận" là khi: có thoại, có nhân vật đổi trạng thái (đi, quay, đổi mặt, giơ tay), có hiệu ứng
  hoặc rung khung, hoặc camera lia/zoom rõ. Thở nhẹ và camera trôi chậm thì không tính.
- Mỗi khoảng lặng từ `min_len` trở lên bị cắt, giữ `lead` giây sau thay đổi cuối (để kịp thấy
  phản ứng) và 0,17 s trước việc tiếp theo. Cuối phim giữ `end_hold` = 1,2 s sau việc cuối.
- Không bao giờ cắt giữa câu thoại (báo lỗi). Decor vẫn nhận thời gian cũ, nên hoạt ảnh riêng
  của nó không lệch.
- Xem trước sẽ cắt gì: `find_idle(draft)` và `plan_cuts(draft, lead=0.4, min_len=0.8)`.
- Sau khi cắt, thời gian trong file cảnh là thời gian nháp; thời gian thật trong video ngắn hơn.
  Soi khung ở các chỗ nối (`TimeMap(cuts)(a)` cho biết chỗ nối nằm ở giây nào trong video).
- Phim mẫu: 60 s nháp → 50,2 s, bỏ 9,8 s chờ ở 10 chỗ.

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
| `MaskOn(t)` | ngược với `Unmask`: đưa mặt nạ lên đội, tiếng "cạch" |
| `SwingIn(t, dx=-3.0, rope=5.0)` | đu dây tơ từ ngoài khung vào rồi đáp xuống (chỉ dùng dấu của `dx`: âm là vào từ trái). Đặt `x` của Actor ở chỗ đáp |
| `Hug(t, dur)` | ôm người đứng trước mặt (tới sát trước bằng `Walk`/`Dash`), nhắm mắt, siết nhẹ |
| `Brace(t, dur, front_hand=False)` | đứng cứng đờ, hai tay giang ra. Khi bị ôm từ phía trước phải tắt `front_hand`, nếu không bàn tay sẽ vẽ đè lên mặt người ôm |
| `Puzzle(t)` | dấu "?" xanh hiện trên đầu, đi theo nhân vật |
| `Shapeshift(t, into=<Look>)` | biến hình trong ánh xanh lấp lánh: người co lại, đổi bộ đồ ở giữa động tác rồi bật ra. Muốn trở lại thì `into=` bộ đồ gốc. Đổi cả cỡ người theo `into.scale` |
| `Fart(t, big=False, word="PFFRT!")` (`chibi/hai.py`) | ngả người, xì hơi: mây xanh bốc ra phía sau, tiếng `fart`; `big=True` là phát "sấm": tiếng `fart_big`, rung khung, chớp. Chữ hiện ra phía trước mặt |
| `Gag(t, dur)` | ngửi thấy mùi: người lắc lư, vệt mùi xanh ngoằn ngoèo quanh đầu |
| `PeeDance(t, dur)` | mót tè: khép gối, nhún từ chân này sang chân kia, hai tay ôm phía trước |
| `Strain(t, dur, at=(dx, dy))` | gồng nhấc thứ không nhấc nổi: tay với xuống chỗ `at` (lệch so với chỗ tay mặc định), ngả người, run, mồ hôi bay. Tính `at` cho tay chạm đúng vật: `x_tay = x + (0.58 + dx) * scale * facing`, `y_tay = (-0.66 + dy) * scale` |
| `Bellyache(t, dur, sweat=False)` | đau bụng: hai tay ôm bụng, khom người, lắc lư, tiếng `gurgle` (bụng sôi). `sweat=True` thêm mồ hôi bay |

Đám mây đánh nhau kiểu hoạt hình: ẩn các nhân vật (`Vanish`), rồi `Effect(t, name="brawl", x=..., y=-1.0, life=2.5, params=(("size", 0.95),))`; thêm vài `Effect(name="word", sound="punch")` (POW!, BAM!) quanh mây. Màu tay chân đổi bằng `("colors", "#c8312e,#2f5fb3,#6bab3d")`.

Cuộn giấy vệ sinh: `toilet_roll(x, y, k)` để vẽ trong cảnh, `replace(HULK, prop=toilet_roll_prop)` để cầm trên tay.

Thanh che kiểu TV (cảnh "nhạy cảm" ngoài khung): `Effect(t, name="censor", x=..., y=-0.6, life=..., params=(("w", 2.4), ("h", 0.5)))`.
Tiếng `pee` (nước chảy róc rách 2.6 s, trầm và nhỏ; phát MỘT lần, đừng nối nhiều lần đè lên thoại) `drip` (tí tách) và `gurgle` (bụng sôi ùng ục, 1.3 s).

Xì hơi mà không lộ thủ phạm: `Effect(t, name="stink", x=..., y=-0.5, life=3.0, sound="fart")`.
Chửi thề bị bíp: thu đủ chữ, rồi `audio.bleep_span(clip, t0, t1)` đè tiếng bíp 1 kHz lên đúng
chữ đó (tìm giờ bằng tai hoặc faster-whisper `word_timestamps=True` chạy trên máy); phụ đề ghi
`f***`. Mẫu: `chibi-skill-demo/going-down/voice/tts/cat-cau.py`.

Loki giả làm người khác: `loki_disguise(CAPTAIN)` (trong `cast/marvel.py`) giữ nguyên bộ đồ
nhưng thêm cặp sừng vàng và bỏ đạo cụ; `loki_disguise(HULK, scale=0.85)` là Hulk bé xíu.
Phim mẫu: `chibi-skill-demo/free-coffee/canh.py`.

`Effect` luôn truyền tham số bằng tên (`name=`, `x=`): tham số vị trí thứ hai là `dur`.
Xem tất cả các động tác tương tác: `python3 dung_canh.py scenes/trinh_dien_tuong_tac.py --out x.mp4`.

### Cảnh giữ khung, rồi cắt

Hai `CamKey` cách xa nhau thì camera trôi chậm suốt cả đoạn giữa chúng. Muốn mỗi cảnh đứng yên
rồi cắt hẳn, mỗi lần cắt đặt ba khóa: giữ khung cũ đến ngay trước lúc cắt, rồi khung mới:

```python
def cut(t, before, after):
    return [CamKey(t - 1 / 24, *before), CamKey(t, *after)]
```
(phim mẫu: `chibi-skill-demo/not-your-mr-stark/canh.py`).

### Cảnh chèn chỉ có Decor chuyển động: `busy=True`

`tighten_auto` chỉ thấy thoại, hiệu ứng, nhân vật và camera. Một cảnh chèn toàn màn hình
(toà nhà phụt khói, cận tờ báo...) chỉ có Decor chuyển động thì sẽ bị cắt mất. Đặt
`Decor(..., screen=True, busy=True)`. Tiêu đề (`Title`) đang hiện cũng được tính là bận.

### Thoại nối nhau nhanh: `trim_overlaps`

Phụ đề kéo dài thêm 0,35 s sau câu. Câu sau bắt đầu sớm hơn thế thì hai phụ đề chồng lên nhau.
`Scene(captions=trim_overlaps(caps))` (`chibi/loi_thoai.py`) cho phụ đề cũ tắt đúng lúc câu mới bắt đầu.

### Decor đọc vị trí nhân vật: `live_time`

Sau `tighten_auto`, Decor nhận thời gian nháp, còn nhân vật đã chạy theo thời gian phim. Decor
nào vẽ theo nhân vật (hình phản chiếu trong tủ kính, bóng...) phải đổi thời gian trước:
`st = actor.state_at(live_time(sc, t))`. Không đổi thì hình phản chiếu chạy trước nhân vật.

## 7. Soi trước khi render

Dựng xong, xuất 12–16 ảnh tĩnh ở mỗi nhịp và câu thoại, ghép thành một bảng rồi xem.
Hay sai nhất:
- hiệu ứng quá to trong cảnh cận (chỉnh `size`);
- đạo cụ che tay;
- người đứng chồng lên nhau khi người mới bước vào.

Render 60 giây dọc mất vài phút; dùng `--scale 0.5` để xem nháp.

## Phim gần như không lời

Mẫu: `chibi-skill-demo/nice-rings` (Shang-Chi đấu Gambit). Chỉ có tiếng đánh, tiếng vòng và vài tiếng phản ứng ngắn "huh? / ooh / whoa".

- Không chạy `tighten_auto`: khoảng lặng chính là chỗ gây cười, nó sẽ cắt mất. Đặt giờ bằng tay, mỗi nhịp là một hàm trả về giờ kết thúc.
- Mỗi tiếng kêu vẫn dùng `add_line`, nhưng đừng đưa danh sách phụ đề vào `Scene`.
- Động tác dùng cho kiểu này: `Run(t, dx, dur, rattle="jingle")` chạy nghiêng người, `Place(t, x, facing)` nhảy chỗ giữa hai cảnh không có khói, `Wear(t, look=)` thay đồ giữ luôn (mặt lem khói, thêm một vòng trên gậy).
- Khung dọc zoom 1 chỉ rộng 4.5D. Hai người đứng cách nhau 4D cần zoom khoảng 0.78.
- Đừng dùng giọng AI cho tiếng hét ra đòn ("hyah", "hah", "hey") và tiếng cười: nghe giả. Để miệng cử động câm bằng
  `Talk(t, clip=..., wide=True)` mà không thêm `Voice`, tiếng va chạm lo phần còn lại.
- Đồ dùng chung nằm trong `chibi/khong_loi.py`: `Sound`, `Flash`, `Slide`, `Camera` (cắt cứng / lia), `word`, `twinkles`, `dizzy`,
  `garden`, `stall_back` / `stall_front` (sạp hàng có biển). Mẫu dùng: `chibi-skill-demo/nice-mask`.
- Đạo cụ để lại trên sàn (`Decor` tới hết phim) phải cắt `t1` ở lúc đổi bối cảnh, không thì nó lọt sang cảnh sau.
