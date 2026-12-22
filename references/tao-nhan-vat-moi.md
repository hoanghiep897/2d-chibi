# Dựng nhân vật mới

Một nhân vật là một `Look` (trang phục) trong `scripts/chibi/cast/<nhom>.py`.
Thân, đầu, mặt, tay đã có sẵn: chỉ thay phần riêng.

## Các trường của Look

| Trường | Toạ độ | Vẽ gì |
|---|---|---|
| `body_fill`, `hem` | — | màu thân, màu gấu |
| `body_details(uid, pose)` | gốc = giữa đáy thân, cắt theo hình thân | cổ áo, thắt lưng, sọc, logo |
| `hair_back` | tâm đầu, sau hình tròn đầu | tóc dài xõa vai |
| `face_extra` | tâm đầu, sau mặt | râu, ria, nếp cằm, hoa văn mặt nạ |
| `hair_front` | tâm đầu, đè lên mặt | mái tóc (giữ mép mái **cao hơn −0,2D** để không che mắt) |
| `headwear` | tâm đầu, trên cùng | mũ, sừng, vương miện |
| `cape` | gốc thân, sau thân | áo choàng |
| `prop(uid, pose)` | tâm bàn tay trước, vẽ **trên** bàn tay | búa, khiên, gậy, bóng đèn |
| `mask_eyes` | tâm đầu | thay mắt hạt đậu cho nhân vật đeo mặt nạ |
| `skin`, `head_fill`, `hand_fill` | — | da khác màu (Hulk xanh), mặt nạ, găng tay |
| `scale`, `hand_scale` | — | nhân vật to |

Mảnh dùng chung trong `cast/common.py`: `hair_cap(color, "side"|"spiky"|"slick")`,
`long_hair_back`, `full_beard`, `goatee`, `chest_star`, `belt`, `glow`, `cape`, `lens`.
Mảnh nào dùng được cho từ 2 nhân vật trở lên → đưa vào `common.py`.

## Mẫu

```python
def _newton_body(uid: str, p: Pose) -> str:
    return C.belt(-0.44, "#3a2a22") + path("M 0.06 -1.1 L 0.06 -0.44", sw=S.DETAIL_LINE)

def _apple(uid: str, p: Pose) -> str:
    return circle(0.0, -0.06, 0.09, "#d9443a") + path("M 0 -0.15 l 0.03 -0.06", sw=S.DETAIL_LINE)

NEWTON = Look(
    key="newton", name="Newton", body_fill="#5a3b2a",
    body_details=_newton_body,
    hair_back=lambda u, p: C.long_hair_back("#e8e4dc", 0.6),
    hair_front=lambda u, p: C.hair_cap("#e8e4dc", "side"),
    prop=_apple,
)
```

Thêm vào dict `CAST` của file, rồi gộp vào `cast/__init__.py`.

## Kiểm tra

```bash
python3 xuat_nhan_vat.py --out ../out newton
```

Lệnh dừng nếu: thiếu biểu cảm, đạo cụ dưới tay, cao ngoài 2,0–2,3D, tóc che mắt.
Sau đó **mở ảnh ra soi**, đặt cạnh `dan-nhan-vat.png` của dàn cũ.

## Nhận diện nhân vật nổi tiếng

Chọn 1–2 dấu hiệu ai cũng nhận ra, đúng như cách dàn Marvel đang làm:

| Nhân vật | Dấu hiệu |
|---|---|
| Thor | tóc vàng dài, râu, áo giáp đĩa bạc, áo choàng đỏ, búa |
| Loki | tóc đen vuốt ngược, mũ sừng vàng, áo xanh cổ chữ V vàng, quyền trượng ngọc xanh |
| Hulk | da xanh, tóc đen dựng, quần tím rách, to 1,25 lần |
| Iron Man | lò phản ứng phát sáng trên ngực, giáp đỏ-vàng, ria + chòm râu |
| Captain America | sao trắng trên ngực, sọc đỏ-trắng, khiên tròn |
| Spider-Man | mặt nạ đỏ có lưới, tròng kính trắng, sườn xanh, con nhện trên ngực |
| Black Widow | tóc đỏ, đồ đen, khoá thắt lưng hình đồng hồ cát đỏ |
| Thanos | da tím, nếp cằm, giáp vàng, găng vô cực có 6 viên đá |
| Doctor Strange | tóc đen vuốt, tóc mai bạc, ria + chòm râu nhọn, áo choàng đỏ cổ dựng, áo xanh, Mắt Agamotto |
| Doctor Doom | mặt nạ sắt (mắt khe, lưới miệng), mũ trùm + áo choàng xanh lá, áo giáp bạc; `alt` = bỏ mặt nạ, mặt giống Tony |
| Iron Man (giáp) | mũ đỏ, tấm che mặt vàng, mắt khe sáng xanh |
| Deadpool (`marvel2.py`) | mặt nạ đỏ có hai mảng đen quanh mắt, tròng trắng đổi hình theo biểu cảm, hai chuôi kiếm sau vai, sườn đen; `deadpool_cushion` cầm gối xì hơi (`alt` = gối xẹp) |
| Groot (`marvel2.py`) | thân gỗ có vân, mặt có nếp vỏ cây, mấy cành non mọc lá trên đầu, `scale=1.15`; `groot_pot` cầm chậu Groot con |
| Ant-Man (`marvel2.py`) | mũ đỏ, hai tròng kính tròn đỏ thẫm (mí đỏ cắt ngang theo biểu cảm), tấm che miệng bạc có khe, sọc bạc trên đỉnh mũ, hai râu kiến |
| Bruce Banner (`marvel2.py`) | tóc đen rối có hai sợi bạc (vẽ nét, không tô mảng), kính gọng chữ nhật chỉ có viền nên mắt vẫn biểu cảm, áo sơ mi tím |
| Shang-Chi (`marvel3.py`) | tóc đen hất ngược, áo đỏ có vảy rồng, vạt chéo và cổ đen, năm vòng vàng xếp sau bàn tay (tay nào cũng tính là đủ mười). `SHANG_CHI_BARE` = mất vòng |
| Mặt nạ, tráo đầu (`mat_na.py`) | `wearing("goat")` đeo mặt nạ (doom, iron, spider, goat, clown); `swap_head(THOR, LOKI)` thân Thor đầu Loki; `mask_prop`, `rubber_head` = món cầm trên tay sau khi lột |
| Gambit (`marvel3.py`) | mũ trùm đen hở mặt (vẽ `fill-rule="evenodd"`), tóc nâu chĩa lên, mắt ánh đỏ, giáp ngực hồng, áo khoác nâu dài, gậy hai đầu hồng. `gambit_with_rings(n)` = n vòng xỏ trên gậy, `Pose.alt` = mắt ngôi sao |
| Hulk đeo găng (`HULK_GAUNTLET`, `marvel2.py`) | bàn tay bạc, dải đỏ ngang đốt tay gắn 5 viên đá + viên cam ở mu tay (`nano_gauntlet(p, k)`); `Pose.glow` làm găng sáng và toé tia, ghép với `Snap` |
| Cậu bé / Mẹ (`doi_thuong.py`) | trẻ con = `scale=0.8`, không đổi tỉ lệ đầu–thân |
| Superman | lọn tóc xoăn trước trán, khiên chữ S vàng-đỏ, áo xanh, áo choàng + ủng đỏ |
| Batman | mũ trùm tai nhọn, mắt trắng hình khe, cằm hở da, logo dơi trong ô vàng, thắt lưng vàng, áo choàng mép lượn sóng |
| Wonder Woman | tóc đen dài, vương miện vàng sao đỏ, chữ W vàng trên ngực, váy xanh sao trắng, cuộn dây vàng |

## Thêm nhóm nhân vật mới (DC, X-Men, cổ trang...)

1. Tạo `scripts/chibi/cast/<nhom>.py` có `CAST = {look.key: look for look in (...)}`
   (xem `dc.py` làm mẫu), rồi gộp vào `cast/__init__.py` (`CAST` và `GROUPS`).
2. Món đồ chung của cả nhóm (tóc búi, áo giao lĩnh cho cổ trang...) đặt trong `common.py`
   nếu nhóm khác cũng dùng được; chỉ riêng nhóm đó thì để trong file nhóm.
3. Chiêu của nhóm đặt trong `chieu_<nhom>.py` và import ở cuối `chieu.py`.

Nhân vật đeo mặt nạ mà vẫn hở miệng (Batman): dùng `mask_eyes` và tự vẽ miệng bằng
`parts.mouth(...)`, vì `mask_eyes` tắt cả mắt lẫn miệng mặc định.

Nhân vật mới nên có ít nhất một chiêu riêng: xem mục "Chiêu riêng từng nhân vật"
trong `hoat-anh.md`.
