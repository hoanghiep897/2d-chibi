# Bản quy tắc vẽ (có số đo)

Nguồn đo: khung hình video "Claude Làm Nhân Vật 2D?" (dàn danh nhân và Tây Du Ký),
đo bằng script đếm điểm ảnh màu da và nét đen. Đây là học **cách dựng hình**,
không chép nhân vật.

## Đơn vị D

**D = bề rộng cái đầu.** Mọi kích thước tính theo D, nên xuất ở cỡ nào cũng giữ tỉ lệ.
Đầu rộng 200 px → viền 8,4 px.

| Thông số | Giá trị | Đo được |
|---|---|---|
| Đầu | hình tròn, đường kính 1D | mặt rộng 0,9–1,0D (tóc chiếm phần trên) |
| Toàn thân (không tóc/mũ) | 2,12D | 1,9–2,2D (Curie 2,14, Napoleon 2,12) |
| Thân | ống hình thang bo góc, cao 1,22D (lộ ra ≈1,1D) | 1,0–1,15D |
| Thân rộng | 0,80D ở trên → 0,94D ở gấu | 0,9–1,0D |
| Đầu đè lên thân | 0,10D | không có cổ |
| Viền ngoài | 0,042D, màu `#1d1b20` | 0,03–0,042D (video gốc ghi 0,045D) |
| Nét chi tiết bên trong | 0,028D | |
| Gấu áo / giày | dải tối 0,13D ở đáy thân | |
| Bóng thân | dải tối 0,13D bên trái (phía sau) | |
| Da | `#f8e0d8` | (248, 224, 216) đo trực tiếp |
| Nền giấy | `#f7f5f1` | (247, 245, 241) |

## Mặt (gốc toạ độ = tâm đầu)

- Góc 3/4 hướng phải: mắt, mũi, miệng dịch sang phải **0,06D**.
- Mắt hạt đậu: elip đen 0,047 × 0,068D, cách tâm mặt ±0,165D, có chấm sáng trắng.
  Đo được: mắt nằm trong khoảng ±0,40D tính cả viền.
- Lông mày: nét ngắn 0,12D, dày 0,03D, ở độ cao −0,115D.
- Chỉ thấy **một tai** ở phía sau (trái), bán kính 0,085D.
- Mặc định **không vẽ miệng.** Miệng chỉ hiện khi biểu cảm lên cao, và luôn rất nhỏ.

## Luật chơi riêng

1. Mọi nhân vật đứng góc 3/4, mặt hướng phải (quay trái = lật ngang cả nhân vật).
2. **Không vẽ cánh tay, không vẽ chân.** Bàn tay là đĩa tròn lơ lửng cạnh thân
   (kiểu tay Doraemon), bán kính 0,105D, chỉ hiện khi cần thao tác.
3. Đạo cụ luôn nằm **trên** bàn tay (lớp trước).
4. Nhân vật dạng người nào cũng có đủ 6 biểu cảm.
5. Vẽ người thật / nhân vật nổi tiếng: hài hước nhưng không bôi xấu. Nhận diện bằng
   biểu tượng ai cũng biết, không cường điệu khuyết điểm ngoại hình.

## 6 biểu cảm (chủ yếu qua mắt + lông mày)

| Biểu cảm | Mắt | Lông mày | Miệng | Ký hiệu |
|---|---|---|---|---|
| Bình thường | hạt đậu | ngang | không | — |
| Vui | cung ^ ^ | hơi nhướng | mở nhỏ hình chữ D | má hồng |
| Giận | hạt đậu thấp hơn | đầu trong cụp xuống | mím | gân đỏ trên trán |
| Buồn | hạt đậu | đầu trong nhướng lên | cong xuống | giọt nước mắt |
| Ngạc nhiên | vòng trắng, đồng tử nhỏ | nhướng cao | chữ o | 3 vạch bật ra |
| Sợ | vòng trắng, đồng tử rất nhỏ | nhướng, cụp | lượn sóng | 3 vạch tím, giọt mồ hôi, mặt tái |

Nhân vật đeo mặt nạ (Spider-Man) đổi biểu cảm bằng **hình dạng tròng kính**:
giận = dẹt và nghiêng vào trong, vui = hình vòm, ngạc nhiên = tròn to.

## Nhân vật to

Hulk `scale=1.25, hand_scale=1.35`, Thanos `scale=1.15`. Chỉ phóng cả nhân vật,
không đổi tỉ lệ bên trong.
