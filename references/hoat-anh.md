# Hoạt ảnh: động tác, camera, hiệu ứng, âm thanh

Nhịp lấy theo các nút preset của Adobe Animate, chạy ở **24 khung/giây**, vẽ "on twos"
(mỗi hình giữ 2 khung, giữ cứng chứ không trượt mượt). Vì nhân vật không có tay chân,
các preset được biến tấu: đi bộ = thân nhún + nghiêng + trượt ngang, tay và vũ khí đung đưa nhẹ.

## Động tác (`chibi/motion.py`)

| Động tác | Tham số | Nhịp | Giữ lại sau khi xong |
|---|---|---|---|
| `Walk(start, dur, dx)` | quãng đường D | chu kỳ 20 khung, thân nhún 2 lần/chu kỳ, nghiêng 4° | vị trí |
| `Dash(start, dx, dur=0.35)` | | nghiêng 14°, vệt tốc độ + bóng mờ, tiếng vút | vị trí |
| `JumpFlip(start, dx, dur, height, flips)` | | 15% đầu ngồi lấy đà, lộn 360°, bụi + rung khi tiếp đất | vị trí |
| `Knockback(start, dx, dur, height, spin)` | | văng theo vòng cung, xoay, tiếp đất có bụi | vị trí |
| `Shake(start, dur)` | run rẩy | 5 khoá cách 2 khung, lệch ngẫu nhiên, giữ cứng | — |
| `Nod(start, times)` | gật đầu | xoay 20° quanh cổ, mỗi khoá giữ 3 khung | — |
| `HeadShake(start, times)` | lắc đầu | ±10°, mỗi khoá 3 khung | — |
| `Startle(start)` | giật mình | bật lên 3 khung, lửng 3 khung, đáp; dấu "!" | — |
| `Turn(start)` | quay mặt | bóp ngang 2 khung | hướng mặt |
| `Expr(start, expr)` | đổi biểu cảm | tức thì | biểu cảm |
| `PoofOut(start)` / `PoofIn(start, x)` | biến / hiện | khói 0,6 s | ẩn / vị trí mới |
| `Punch(start, dist, word)` | đấm | lấy đà 15% → vung 20% → giữ → thu | — |
| `Swing(start, reach, word)` | vung vũ khí | giơ ra sau đầu 40% → đập 15% → giữ | — |
| `Summon(start)` | gọi sét | giơ đạo cụ, sét đánh xuống ở 25%, đạo cụ sáng | — |
| `Hold(start, dur, pose=(("show_back_hand", True),))` | giữ một tư thế | | — |
| `Say(start, words, dur)` | bong bóng thoại | | — |

`Actor.state_at(t)` cộng dồn các động tác theo thứ tự: động tác sau **luôn** bắt đầu
từ chỗ động tác trước kết thúc. Chỉ `PoofIn` được đặt vị trí tuyệt đối.

Phim ngắn có thoại còn có thêm `Talk`, `Unmask`, `MaskOn`, `SetAlt`, `SetPose`, `DropIn`,
`LiftOff`, `Reach`, `Scribble`, `Effect` và các động tác hai người trong `chibi/tuong_tac.py`
(`Hug`, `Brace`, `SwingIn`, `Puzzle`, `Shapeshift`), hài tục trong `chibi/hai.py`
(`Fart`, `Gag`, `PeeDance`, `Strain`, `Bellyache`, thanh `censor`, mây đánh nhau `brawl`, cuộn giấy): xem `phim-ngan.md`.

## Bố cục cảnh

- Đơn vị thế giới là D, mặt đất y = 0. Khung 1920×1080 với `d_px=165` rộng ≈ 11,6D.
- Nhân vật có `x` ban đầu và `facing` (+1 phải, −1 trái).
- 3–4 nhịp, mỗi nhịp 2–4 giây. Cảnh 10–15 giây là vừa.

## Camera (`CamKey(t, cx, cy, zoom)`)

`cx/cy=None` = khung mặc định. Giữa hai khoá camera đi mượt (ease in-out).

| Lúc | Camera |
|---|---|
| nhân vật lấy đà | đẩy cận, zoom 1,3–1,4 |
| nhân vật lao tới | lia ngang theo |
| va chạm | giật vào nhanh (hai khoá cách nhau 0,15 s), zoom 1,45 |
| sau va chạm | lùi ra zoom 1,0 |
| bật nhảy | mở rộng, zoom 0,9 |

Rung khung, chớp trắng đã gắn sẵn vào động tác va chạm / tiếp đất.

## Thứ tự lớp (cố định, đã kiểm tra)

nền → bóng, vệt tốc độ, bóng mờ → áo choàng, tay sau → thân + đầu → khói, bụi
→ sao va chạm, sét → **tay trước + vũ khí** → chữ, bong bóng, tiêu đề → chớp trắng.

## Hiệu ứng (`chibi/fx.py`)

- Khói: 4 hình lặp, mỗi hình giữ 2 khung; mặt xám nhạt, viền sau xám đậm, viền mực,
  vài vệt đen, cụm khói nhỏ văng ra. Tự vẽ lại, không dùng file gốc.
- Sao va chạm vàng 8 cánh, chữ tượng thanh bật lên rồi biến (BỐP!, RẦM!).
- Sét zig-zag vẽ lại mỗi 2 khung. Bụi tiếp đất trượt ra hai bên.
- Tiêu đề `Title(t, dur, words, sub)` đập vào màn hình rồi rơi ra.

## Âm thanh (`chibi/audio.py`)

Tổng hợp bằng numpy: `whoosh punch smash thud land jump poof thunder startle pop`,
thêm cho chiêu riêng: `laser charge zap clang thwip snap magic portal rumble crumble whip heat step scribble`, hài tục `fart fart_big bleep ding pee drip gurgle`, `ting0`…`ting9` (vòng rơi vào gậy, mỗi số cao hơn một nốt) `jingle kaching`, `cork0`…`cork7` (tiếng póc lột mặt nạ, cao dần) `stretch boing crickets`,
cùng `music_bed` (vòng nhạc nền đơn giản, tự hạ dưới thoại). Phim có cốt truyện thì dùng
nhạc theo cảnh `chibi/nhac.py` (`Cue`/`Sting`, xem `phim-ngan.md`).
Động tác tự đặt tiếng đúng khung va chạm. Muốn tiếng thật: để `<tên>.wav` vào một thư mục
và chạy `dung_canh.py ... --sfx-dir <thư-mục>`, nhớ ghi nguồn nếu giấy phép yêu cầu.
Âm thanh tổng hợp nghe khá "game"; cần tiếng đã tai hơn thì tự tuyển thêm.

## Chiêu riêng từng nhân vật (`chibi/chieu.py`)

Mỗi chiêu là một `Action` như động tác thường, tự gắn hiệu ứng + tiếng + rung khung.
Mỗi chiêu có thuộc tính **`.hit`** = giây trúng đích: cho đối thủ phản ứng đúng khung đó
(`Startle(move.hit)`, `Knockback(move.hit, ...)`), không tự đoán giờ.

| Nhân vật | Chiêu | Hiệu ứng / tiếng |
|---|---|---|
| Thor | `Summon` (gọi sét), `Swing`, `HammerThrow(t, to_x)`, `HammerRecall(t, from_x, from_y, flight)` | ném: búa xoay bay đi rồi quay về tay, RẦM! Gọi búa: búa bay từ chỗ khác về tay (tay trống tới lúc `caught`). Muốn Thor tay không trước đó thì dùng Look `prop=None, alt=THOR` rồi `SetAlt(recall.caught)` |
| Loki | `CloneTrick(t)`, `PoofOut`/`PoofIn` | 2 phân thân mờ ánh xanh lùa ra hai bên |
| Hulk | `GroundSmash(t)` | bật lên đập đất: vòng sóng, nứt đất, đá văng, RẦM!! |
| Iron Man | `RepulsorBlast(t, to_x)` | tụ sáng ở tay rồi bắn tia xanh, laser |
| Captain America | `ShieldThrow(t, to_x)` | khiên xoay bay đi rồi bật về, KENG! |
| Spider-Man | `WebShot(t, to_x)` | sợi tơ vươn tới, lưới dính lên đích, thwip |
| Black Widow | `WidowBite(t, to_x)` | tia điện vàng zig-zag, ZZZT! |
| Thanos | `Snap(t, word="TÁCH!")` + mục tiêu `Dissolve(t)` | chữ tượng thanh (phim tiếng Anh: `word="SNAP!"`), chớp trắng; mục tiêu tan thành vảy bay đi |
| Doctor Strange | `MagicShield(t)`, `PortalStep(t, to_x)` | khiên mandala cam xoay; cổng tia lửa, bước qua hiện ra chỗ khác |
| Superman | `HeatVision(t, to_x)`, `FlyingPunch(t, dx)` | hai tia đỏ từ mắt, XÈO!; bay lên lao ngang đấm, BỐP! |
| Batman | `BatarangThrow(t, to_x)`, `PoofOut`/`PoofIn` | phi tiêu dơi xoay bay rồi quay về, CHÁT!; bom khói biến mất |
| Ant-Man | `SizeShift(t, to, frm=None, dur=0.5)` | thu nhỏ / phóng to, hệ số nhân với cỡ **hiện tại** (`to=0.15` thu nhỏ, `to=1/0.15` phóng lại, `frm=0.12, to=1.0` bật ra từ hộp quà); vòng đỏ nét đứt toả ra hoặc co vào, vút + bụp |
| Deadpool | `PoofIn` (máy dịch chuyển ở thắt lưng), Look `deadpool_cushion` | gối xì hơi: ẩn bằng `SetPose(show_prop=False)` tới lúc giơ ra |
| Bruce Banner | `SizeShift(t, to=1.25)` rồi `PoofOut` Bruce + `PoofIn` Hulk cùng lúc | hoá Hulk; ngược lại thì `PoofOut` Hulk + `PoofIn` Bruce. Hulk đeo găng (`hulk_gauntlet`) ghép `Snap(word="SNAP!")` + `Hold(pose=(("hand_front", (-0.05, -0.75)), ("glow", 0.35)))` để giơ găng chờ búng |
| Shang-Chi | `Flurry(t, count=8, gap=1/8)` | đấm liên hoàn hai tay; `.hits` là mọi cú trúng để đối thủ giật theo |
| Shang-Chi | `RingOrbit(t, dur)` rồi `RingBarrage(t, to_x, to_y, orbit_for=<dur của RingOrbit>)` | mười vòng rời tay quay quanh người, rồi lao đi từng chiếc. `quiet=True` = không va chạm (bị bắt hết, hoặc bay ra ngoài khung); sau đó `Wear(look=SHANG_CHI_BARE)` |
| Gambit | `StaffSpin(t, turns, dur)` | xoay gậy thành đĩa hồng |
| Gambit | `CardThrow(t, to_x, to_y, count=3, duds=0)` | ném bài nổ hồng; `duds` = số lá cuối không nổ (dính trán, bị bắt) |
| Wonder Woman | `LassoBind(t, to_x, to_y, dur, word="VÚT!")`, `BraceletBlock(t)` | dây vàng bay tới trói 2 vòng phát sáng suốt `dur` (trói lâu để nhân vật khai: tăng `dur`; `to_y≈-0.72` quanh bụng, cao hơn sẽ che miệng; `word=""` bỏ chữ); giơ vòng tay đỡ đòn, CHOANG! |

`CHIEU_THEO_NHAN_VAT` liệt kê bảng trên trong code. Chiêu Marvel ở `chieu.py` (Ant-Man/Deadpool/Groot/Bruce ở `chieu_marvel2.py`, Shang-Chi/Gambit ở `chieu_marvel3.py`), chiêu DC ở
`chieu_dc.py` (vẫn import được từ `chibi.chieu`). Cảnh mẫu dùng đủ mọi chiêu:
`scenes/trinh_dien_chieu.py` (Marvel) và `scenes/trinh_dien_dc.py` (DC, đánh Thanos).

Thời lượng chiêu có nhảy/bay nên là số khung chẵn on twos (bội của 1/12 s, ví dụ 1,25 s),
không thì hình cuối lệch khỏi mặt đất một chút.

Hiệu ứng năng lượng (phép, tia, điện) phát sáng, viền màu tối cùng tông thay vì mực đen;
vật rắn (đá, khiên, búa, tơ) giữ viền mực như nhân vật. Hàm vẽ nằm trong `chibi/fx_chieu.py`.

### Thêm chiêu mới

1. Viết `@dataclass(frozen=True) class TenChieu(Action)` trong `chieu.py` (hoặc file chiêu
   của nhóm, như `chieu_dc.py`, rồi import ở cuối `chieu.py`):
   `during` (tư thế), `commit` (trạng thái sau chiêu, nếu đổi vị trí), `events` (fx/sfx/shake),
   và `hit`. Đổi chỗ tức thời (dịch chuyển) thì đặt `teleport = True` để `check_scene` bỏ qua.
2. Hiệu ứng mới: vẽ trong `fx_chieu.py` (hàm thuần, đơn vị D), rồi đăng ký bằng
   `@register_fx("ten", "<lớp>")` trong `chieu.py`. Không phải sửa `scene.py`.
   Lớp chọn theo thứ tự cố định ở trên (đất → `fx_under`, nổ/tia → `impact`, vật bay → `front`).
3. Tiếng mới: thêm hàm vào `audio.py` và tên vào bảng `SOUNDS`.
4. Thêm vào `CHIEU_THEO_NHAN_VAT`, bảng trên, và một test trong `tests/test_chieu.py`.
