# Bản Thiết Kế 6 Nhóm Môi Trường Sống & Kho Tài Nguyên 3D Dùng Chung

Để giữ **100% nhận diện hình ảnh Sil 3D** trên mọi loài vật mà **không phải dựng lại từ đầu**, toàn bộ video đều xoay quanh **1 căn phòng chuẩn** (bàn gỗ mật ong `#D5985B` + tường kem lá sage `#A6A08D` + cửa sổ hàng rào gỗ trắng `#C3BEA8`), chỉ thay đổi module chuồng/bể đặt ở giữa bàn (**Sân khấu B**) và bối cảnh tự nhiên (**Sân khấu A**).

---

## 1. Visual DNA khóa cứng (áp dụng chung cho cả 6 nhóm loài)

Lấy từ bảng màu chuẩn [sil3d_palette.json](../resources/sil3d_palette.json):
- **Nét mực (Ink Outline):** `#140703` (nâu than đậm), độ dày **`3.0 px`** đồng đều ở `1080×1920`.
- **Ánh sáng & Màu:** `BLENDER_EEVEE`, `View Transform = Standard`, `Look = None`, ánh nắng ban ngày êm từ cửa sổ phía trên-trái, 2–3 bậc cel-shading phẳng.
- **Mặt bàn cố định (`Z = 0.000 m`):** ván gỗ mật ong (`#D5985B` / `#AA6C33` / khe `#582B0A`).
- **Tường & cửa sổ sau:** `#A6A08D` hoa văn nhánh lá nhạt, cửa sổ sáng `#DECEB8`, cây xanh `#497A30`, hàng rào `#C3BEA8`.
- **Bàn tay hoạt hình 4 ngón & watermark nội cảnh:** tay áo xanh ngọc (`#2D6E6B`) + cổ tay kem; watermark đặt gọn trên mép khung trước-phải của chuồng/bể.

---

## 2. Bản thiết kế 6 Archetype Môi Trường Sống

### Archetype 1 — `terrestrial_invert` (Isopod, kiến, bọ cánh cứng, nhện, ốc cạn, cuốn chiếu)
- **Sân khấu A (Tự nhiên):** Đất vườn nâu (`#6D4C35`), chậu đất nung hoa hồng, lá khô gân sáng, gỗ mục rêu, nấm đỏ/cam.
- **Sân khấu B (Hộp nuôi):** Hộp mica khung xanh (`#5483A3`), `34 × 24 × 17 cm`, nắp bản lề mở sau **6 lỗ thông hơi tròn** + 2 chốt cam (`#F9983C`), mặt kính có 2 dải bóng chéo `#F4E4CD`.
- **Đạo cụ mô-đun:** Khăn giấy lưới `+`, bình xịt nước, máy khoan, bao **`ĐẤT`** + thước `7 cm`, lớp nền cắt ngang lộ hang, mai mực, thảm rêu `30%` / lá khô `70%`, gỗ mục.
- **Sân khấu C (Đĩa sứ):** Lật bụng soi mang/túi trứng, đếm số chân (`12 → 14`), so sánh loài dễ nhầm.

### Archetype 2 — `aquatic` (Cá Betta, cá vàng, tép cảnh, ốc nước, axolotl)
- **Sân khấu A (Tự nhiên):** Mặt cắt đầm nước/ruộng lúa hoặc suối mát — lớp đáy cát/sỏi, lá rụng ngâm, rong rêu xanh và bèo nổi.
- **Sân khấu B (Bể kính):** Bể kính khung xanh/rimless trên bàn gỗ (`40 × 25 × 28 cm` đại diện tỷ lệ `≥ 20L`), mặt nước phẳng có viền sóng cel-shaded trắng xanh (`#719FA9` / `#E3F4FA`) + **bọt khí tròn viền mực**, **tuyệt đối tách lớp nước & kính vào collection `Glass`**.
- **Đạo cụ mô-đun:** Bình tròn nhỏ (cảnh sai lầm), lọc mút vi sinh, thanh sưởi + nhiệt kế dán kính, cây thủy sinh lá to, ống/que test nước (màu đỏ amoniac → xanh lá an toàn), chai khử clo, nhíp gắp.
- **Sân khấu C (Đĩa/Khay kính trắng):** Phóng to cơ quan mê cung (labyrinth) / mang ngoài (axolotl) / dải màu que thử pH & NH₃.

### Archetype 3 — `reptile_amphibian` (Leopard gecko, rồng Úc, tắc kè hoa, rùa cạn, ếch)
- **Sân khấu A (Tự nhiên):** Bán sa mạc đá ấm / rừng ẩm nhiệt đới có hốc đá, cành cây leo và vũng sương sớm.
- **Sân khấu B (Terrarium mở trước):** Hộp kính/lưới thoáng khung xanh xám đậm có 2 cửa trượt trước, **chao đèn UVB + sưởi kẹp góc nóng** (tách rõ vùng nóng/lạnh!), đồng hồ nhiệt-ẩm kế kim tròn, hang trú bằng đất/vỏ cây.
- **Đạo cụ mô-đun:** Đá sưởi phẳng, chén nước nông, hộp ẩm có rêu, lọ bột canxi + D3, bình xịt tạo sương, cát sai (nhắc tắc ruột) vs lót thảm/đất chuẩn.
- **Sân khấu C (Đĩa sứ):** So sánh xương bình thường vs xương cong MBD (phác thảo X-quang đơn giản trên sổ tay!), ngón chân bám kính, lớp da lột.

### Archetype 4 — `small_mammal` (Hamster, nhím kiểng, chuột lang, thỏ)
- **Sân khấu A (Tự nhiên):** Thảo nguyên đất cát khô với lát cắt **hang ngầm nhiều ngăn** (phòng ngủ, kho hạt, lối đi).
- **Sân khấu B (Chuồng sâu):** Thùng mica/kính rộng trong suốt khung xanh (`60 × 35 × 32 cm` thu nhỏ theo tỷ lệ diorama) lộ **mặt cắt lớp lót giấy dày 20 cm** với đường hầm bên trong!
- **Đạo cụ mô-đun:** Lồng sắt mini nhiều màu (cảnh sai lầm), bịch mùn cưa thông (gạch chéo đỏ!) vs bịch giấy lót không bụi, bánh xe đặc yên tĩnh cỡ lớn (đối chiếu bánh xe nhỏ/nan hở), khay cát tắm sứ, bát nước nặng, nhà gỗ ẩn nấp.
- **Sân khấu C (Đĩa sứ + sổ tay):** So sánh góc cong cột sống khi chạy bánh xe nhỏ vs lớn; túi má phồng chứa hạt; phân biệt sợi gỗ bụi vs sợi giấy mềm.

### Archetype 5 — `bird` (Vẹt yến phụng, cockatiel, finch, chào mào)
- **Sân khấu A (Tự nhiên):** Tán cây rừng rộng có cành nhiều đường kính và quả/hạt tự nhiên.
- **Sân khấu B (Lồng bay ngang):** Lồng thép/xanh chữ nhật ngang rộng đặt trên bàn (tránh lồng tròn đứng), song lồng mảnh nét đều (`Freestyle` tắt góc quá dày để tránh đen đặc!).
- **Đạo cụ mô-đun:** Lồng tròn nhỏ (sai lầm), cầu đứng nhựa trơn vs **cành gỗ tự nhiên nhiều cỡ**, chén inox thức ăn/nước, đồ chơi mài mỏ & kiếm ăn, khói chảo chống dính (cảnh cảnh báo độc tố).
- **Sân khấu C (Đĩa sứ):** Bàn chân chim bám cầu đều vs loét bàn chân; so sánh khẩu phần 100% hạt béo vs viên + rau xanh.

### Archetype 6 — `large_pet_wildlife` (Chó, mèo, động vật hoang dã / biển sâu)
- **Sân khấu A (Tự nhiên):** Lát cắt diorama địa hình (bờ biển, rừng rậm, phòng khách nhỏ hoặc sân nhà) **đặt gọn trên mặt bàn gỗ mật ong** như mô hình kiến trúc thu nhỏ!
- **Sân khấu B (Góc sinh hoạt mô phỏng):** Diorama 1 góc phòng (bát nước, bát ăn, khay vệ sinh / thảm nằm / ổ trú / cửa sổ lưới an toàn).
- **Sân khấu C (Đĩa sứ + sổ tay):** Các loại thực phẩm/cây cảnh an toàn vs độc hại (có dấu `X` đỏ viền trắng), biểu đồ cơ thể/dạ dày/giấc ngủ đơn giản.

### Quy tắc Thiết kế Sân khấu Cho Luật Đa Thông Số (`4–5` Biến Đổi) & Action-Proof (`90–150 s`)
- **Bàn hợp nhất hỗ trợ cải tạo trực tiếp (`Unified Tabletop`):** Đặt `Mistake Box`, `White Plate` và `Ideal Enclosure` trên cùng mặt bàn gỗ mật ong để camera lướt spline thấy rõ **4–5 lớp biến đổi vật lý thực tế** (hơi nước mờ/nấm mốc → khoan lỗ thông gió chéo + đồng hồ nhiệt-ẩm kế `°C/%RH` → đổi nước/xịt sương → gắp mồi thừa → thêm vách ngăn mờ chống đụng độ/eye-rub).
- **Sân khấu Action-Proof & Vòng Đời (Optional Stage D / Insert):** Khi chứng minh siêu năng lực ngoài tự nhiên (VD: bầu trời đêm `NightSky` dơi săn mồi bằng sóng siêu âm `✗` không tai vs `✓` có tai bổ nhào thoát) hoặc **Hồi Vòng Đời (`Life-Cycle Payoff`)** (bọc trứng `ootheca` + đàn con non nở, túi trứng isopod), dựng một diorama tách biệt với ánh sáng nhất quán và chỉ nhảy vào bằng cú cắt có động cơ (`cut_before=True`).
- **Đạo cụ chứng minh đa thông số bắt buộc theo từng Archetype:** luôn chuẩn bị sẵn bộ đạo cụ trạng thái sai vs đúng (`mold_fog` nấm mốc/đọng sương, đồng hồ nhiệt-ẩm kế `hygrometer_dial`, chén nước nguy hiểm vs bình xịt sương, vách ngăn mờ `divider_card`, mồi sống chuyển động, bọc trứng/tổ sinh sản) để không rơi vào lỗi **`P0 ACTION_PROOF_MISSING`**.

---

## 3. Cấu trúc Kho Tài Nguyên Dùng Chung (`assets_library/`)

Tổ chức cố định 1 thư mục duy nhất trên máy (khai báo trong `channel_config.json`) để mọi video sau tái sử dụng ngay trong 5 giây:

```text
assets_library/
├── catalog.json                      # Chỉ mục toàn bộ asset, version, scale, license/origin
├── studio_base/
│   ├── sil3d_room_table_window.blend # Bàn gỗ, tường hoa văn lá, cửa sổ, hàng rào, cây vườn
│   ├── stage_white_plate.blend       # Đĩa sứ trắng 2 viền + sổ tay lò xo + bút chì vàng
│   └── hand_teal_sleeve_rig.blend    # Bàn tay hoạt hình 4 ngón + tay áo xanh ngọc
├── enclosures/
│   ├── box_acrylic_6vents.blend      # Archetype 1 (Isopod/Côn trùng)
│   ├── tank_glass_aquatic.blend      # Archetype 2 (Cá/Tép/Axolotl)
│   ├── terrarium_front_uvb.blend     # Archetype 3 (Bò sát/Lưỡng cư)
│   ├── bin_cage_deep_bedding.blend   # Archetype 4 (Hamster/Thú nhỏ)
│   └── flight_cage_wide.blend        # Archetype 5 (Chim)
├── props_common/
│   ├── spray_bottle.blend            # Bình xịt xanh-kem cò cam
│   ├── thermometer_dial.blend        # Nhiệt-ẩm kế tròn
│   ├── water_droplets_fx.blend       # Giọt nước & vòng gợn toon
│   └── leaves_moss_log_kit.blend     # Bộ lá gân, rêu, gỗ mục
├── animals/
│   └── <species_id>/
│       ├── hero_model.blend          # Đã áp toon shader, origin đáy-giữa, scale chuẩn mét
│       ├── preview_turnaround.png    # Ảnh xem trước 4 góc
│       └── source_meta.json          # Nguồn (procedural / tripo3d / meshy) + polygon count
└── textures/
    ├── wood_table.png                # 2048px ván gỗ mật ong + mắt gỗ
    ├── wallpaper_botanical.png       # Tường kem nhánh lá sage
    └── soil_cutaway.png              # 2048px đất cắt ngang rễ & sỏi
```

### Quy tắc vàng cho mọi asset mới trong `assets_library/`:
1. **Đơn vị mét thực tế**, trục `Z-up`, mặt trước nhìn về **`-Y`** (khớp camera mặc định Blender).
2. **Origin đặt tại tâm-đáy (`Z = 0.000`)** để khi thả lên bàn, đất hay đĩa sứ không bao giờ lơ lửng hoặc lún nửa thân.
3. Ghi rõ 1 dòng vào `catalog.json` (`id`, `archetype`, `path`, `size_m`, `source`, `verified_lookdev: true`).
