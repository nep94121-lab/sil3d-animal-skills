# Sil 3D Cinematic One-Shot Camera & Visual Retention Grammar

Tài liệu chuẩn hóa ngôn ngữ quay phim, bố cục sân khấu và đồ họa 2D đúc kết từ phân tích thực nghiệm **6 video kênh Sil 3D** (`1.5M`, `684K`, `51K`, `6.1K`, `3.8K`, `2.5K` lượt xem) — áp dụng bắt buộc cho `script-director`, `asset-modeler`, `physics-animator`, `lighting-camera-td` và `audio-sub-engineer`.

---

## 1. Kiến trúc Sân khấu Hợp nhất (Unified Tabletop Staging)

Thay vì tách rời hộp sai, đĩa sứ và hộp chuẩn ra 3 tọa độ cách nhau hàng mét (buộc phải cắt cảnh kiểu slideshow mỗi 4–5 giây), **mọi trạm giải thích trong nhà PHẢI nằm chung trên MỘT mặt bàn gỗ mật ong (`Z = 0.000 m`)**:

| Trạm (Station) | Tọa độ chuẩn trên bàn `(X, Y, Z)` (m) | Vai trò hình ảnh |
| :--- | :---: | :--- |
| **Stage A (Tự nhiên — Ngoài vườn)** | `(-4.00, 0.00, 0.00)` | Dùng **chỉ** cho cú Hook mở đầu (`0–3.5s`) và cầu nối Seamless Loop cuối (`f_end == f1`). |
| **Trạm 1: `Mistake Box` (Hộp/chuồng sai)** | `(-0.34, 0.00, 0.00)` | Đặt cố định bên trái bàn để người xem luôn thấy kích thước chật/lỗi vật lý khi so trực tiếp với hộp chuẩn. |
| **Trạm 2: `White Plate` (Đĩa sứ + Sổ tay)** | `(0.00, 0.00, 0.00)` | Đặt giữa bàn; camera lướt cung tròn từ `Mistake Box` sang `White Plate` trong `0.55–0.75 s` không cần cắt! |
| **Trạm 3: `Ideal Enclosure` (Hộp/bể chuẩn)** | `(+0.34, 0.00, 0.00)` | Đặt bên phải bàn; cho phép cú crane kéo lùi **lộ đồng thời `Mistake Box` trái vs `Ideal Enclosure` phải trong 1 khung hình**! |

**Quy tắc ánh sáng đồng nhất trên bàn hợp nhất:**
- Dùng duy nhất **1 đèn `SUN` chính** (phương vị ổn định ~`38°`, cao độ ~`38°`, `energy ~2.6`) + **1 nền môi trường ấm** (`#FFF5E4`, strength `~0.65–0.78`) phủ trọn `X ∈ [-0.85, +0.85]`. Tuyệt đối không đổi hướng nắng giữa các trạm.
- Khi có 2–3 vị trí hiển thị con vật giữa các trạm, **chỉ đổi trạng thái hiển thị khi trạm đó đã ra hẳn ngoài khung hình** — tuyệt đối cấm con vật biến mất hoặc dịch chuyển tức thời ngay trước ống kính.

---

## 2. Quy luật Lướt Spline Liên tục vs Cắt Cảnh Có Động Cơ

Sil 3D không phải kênh "0 cắt cảnh" tuyệt đối (`15.7–27.7` cắt/phút trên video dài 90–148s), nhưng **tuyệt đối không bao giờ cắt cứng vô cớ trên cùng một chiếc hộp**.

### 2.1. Nhịp Chuyển Cảnh Sắc Gọn (`Snappy Whip-Transition Rhythm`) & Giữ Khung Ổn Định
- Khi nâng cấp hoặc giải thích tuần tự trong cùng không gian bàn, kết hợp **khung giữ ổn định có hành động prop trực tiếp trên cùng hộp nuôi** với **cú whip-glide nhanh sắc `0.30–0.45 s`** (`animate_camera_spline_path()`, `BEZIER` `AUTO_CLAMPED`) khi chuyển trạm (`LowBox ↔ White Plate ↔ TallBox`) và **nhát cắt có động cơ đúng nhịp beat (`avg 3–6 s`/micro-beat)** giống `vid_01` Isopod (`24` cuts / `91.7 s` = `3.67 s` avg beat).
- Tuyệt đối tránh kiểu trôi máy chậm đều lề mề không điểm nhấn: mỗi micro-beat `3–6 s` phải có **hành động quy trình thực trong 3D** (lột xác chui vỏ, săn mồi sống, uống giọt nước, dế cắn, đổi nắp lưới) hoặc cú whip-glide / cắt động cơ dứt khoát.

### 2.2. Chỉ 4 trường hợp được phép Cắt Cứng (`cut_before=True`)
Mọi nhát cắt `CONSTANT` trong video đều phải rơi vào đúng 1 trong 4 động cơ sau:
1. **Nhảy tỷ lệ cực cận / X-ray giải phẫu (Scale Jump / Anatomy Cutaway):** Chủ thể tăng kích thước gấp `2×–3×` chiều rộng khung hình để lộ chi tiết vi mô (mang isopod, màng mắt rắn, mạch máu trứng, tai ngực bọ ngựa) hoặc mặt cắt lòng đất.
2. **Đổi thế giới / bối cảnh thật (Stage Switch):** Vườn ngoài trời (`Stage A`) ↔ Bàn gỗ trong nhà (`Stage B/C`), hoặc vòng lặp cuối trở về `Frame 1`.
3. **Chèn góc nhìn nhận thức / nhảy thời gian (Perceptual / Time-Skip Insert):** Góc nhìn mờ của rắn, X-ray khứu giác, thẻ tua nhanh `⏩ mấy ngày sau`.
4. **Cú đấm hài hước / thảm họa tức thì (Disaster Beat Punch):** Đập dấu `X` đỏ, bát đổ, vật nuôi vượt ngục ngay đúng nhịp SFX.

> **Cấm tuyệt đối:** Cắt cứng lặp đi lặp lại mỗi `5.0 s` trên cùng một hộp nuôi kiểu PowerPoint (`Shots 5 -> 6 -> 7 -> 8` trên cùng `TallBox`).

---

## 3. Tỷ lệ Lấp Khung Chủ Thể (Hero Screen-Fill) & Mục tiêu Động năng

Khán giả xem trên **màn hình điện thoại dọc 6 inch (`9:16`)**. Nếu con vật quá nhỏ (`< 20%` chiều rộng khung), người xem không thể xác nhận chi tiết lời thoại đang mô tả và sẽ lướt bỏ.

| Loại khung hình | Chiều rộng chủ thể mục tiêu (`% frame width`) | Tiêu cự khuyến nghị | Ghi chú kỹ thuật |
| :--- | :---: | :---: | :--- |
| **Toàn cảnh so sánh 2 hộp** | `22–30%` (mỗi hộp chiếm `35–42%`) | `35–42 mm` | Chỉ giữ `1.5–2.5 s` để neo bản đồ không gian rồi đẩy cận ngay. |
| **Trung cảnh hành động / chăm sóc** | `28–38%` | `40–48 mm` | Bàn tay cầm bình xịt / nhíp thật (không để bình lơ lửng); con vật vẫn ở trong khung! |
| **Cận giải phẫu / cảm xúc (Macro)** | **`35–55%`** | **`50–66 mm`** | Bắt buộc trên mọi beat xoay đầu, lột xác, bung cánh. Giữ `clip_start = 0.01 m` và kiểm khoảng trống `≥ 0.03 m` tới kính (hoặc trượt mở tấm kính trước khi macro sát). |
| **Cực cận Chứng minh Đặc điểm Đếm số (`P0 VISUAL_CLAIM_MISMATCH`)** | **`≥ 50%`** (khuyến nghị **`65–75%`** cho cận mặt `5 mắt` / cơ quan siêu nhỏ!) | **`55–66 mm`** | Khi lời thoại đếm số hoặc gọi tên cơ quan (`"5 mắt"`, `"6 chân"`, `"1 tai giữa ngực"`): điêu khắc hình khối rõ, tương phản màu/sáng cao, **0** râu/chân/lá che khuất, chỉ dùng mũi tên/nhãn **ngoài viền** — tuyệt đối cấm overlay đè lên chi tiết! |

### Mục tiêu động năng khung hình (Đo bằng OpenCV Frame-to-Frame MAD `1080×1920`)
- **`mad_med`:** **`3.6 – 4.6`** (video `vid_02` 684K đạt `4.51`; `vid_03` đạt `4.45`; `vid_01` 1.5M đạt `2.27` nhờ máy tĩnh + hành động prop liên tục).
- **`mad_p90`:** **`10.8 – 20.1`** (tạo nhịp cao trào thật sự nhờ cú lướt bàn `0.34–0.68 m`, crane lên trần, tay thao tác và đồ họa 2D bật nảy — tuyệt đối không để `mad_p90 <= 4.0` phẳng lỳ!).
- **`static%`:** **`< 1.5%`** (giới hạn cứng `< 3.2%`) — luôn có chuyển động máy, cử động râu/đầu/cánh, lá rung, hơi nước hoặc đồ họa 2D.

---

## 4. Ngôn ngữ Đồ họa 2D Bắt buộc (`compose_sil3d_video.py`)

Mọi video Sil 3D chuẩn phải dùng đủ **nhãn Pill phân màu ngữ nghĩa** + **5 primitive đồ họa vector 2D** khai báo trực tiếp trong `storyboard.json` (`overlays_2d[]`), vẽ supersampling `2×` với viền mực `#140703`:

| Thành phần | Kiểu / `type` | Mục đích & Thời điểm dùng |
| :--- | :--- | :--- |
| **Pill ngữ nghĩa** | `callout_pill.style`: `danger` / `solution` / `curiosity` / `default` | Đỏ nhạt viền đỏ (`danger`) cho sai lầm/cảnh báo; vàng ấm (`solution`) cho giải pháp; tím (`curiosity`) cho sự thật gây sốc; kem (`default`) cho trung tính. |
| **Mũi tên chỉ điểm** | `arrow` (`from_xy`, `to_xy`, `color_hex`, `label`) | Chỉ thẳng vào nắp trơn, lỗ thông hơi, móng bám lưới, dế thừa, tai ngực. |
| **Dấu `X` đỏ đóng dấu** | `red_x` (`center_xy`, `size_px`) | Đập nảy (overshoot bounce) lên hộp sai, nắp trơn, lỗi kẹt vỏ đúng nhịp cảnh báo. |
| **Huy hiệu đếm số** | `callout_badge` (`center_xy`, `number`/`text`) | Đếm tuần tự `1..5` (5 mắt, 6 chân, 12→14 chân, các vùng ẩm) giúp não bắt số ngay lập tức. |
| **Thước kẹp chiều cao** | `caliper` (`x`, `y_top`, `y_bot`, `label`) | So sánh trực quan chiều cao/độ sâu (`< 1.3×` vs `3.5× thân!`, `7 cm nền`). |
| **Vòng phóng đại nhịp đập** | `zoom_ring` (`center_xy`, `radius_px`, `color_hex`, `label`) | Khoanh vùng phát nhịp (pulsing concentric ring) cho chi tiết giải phẫu siêu nhỏ (tai giữa ngực, lỗ thở). |

---

## 5. Chuẩn Đầy Đủ `Natural Story-Driven Duration` (`~90–150 s`): In-Camera Hand Swaps (`P0 LAZY_POP_SWAP`), Earned Reason-Before-Fact & `P0 ARROW_TARGET_MISS`

1. **Luật Thời Lượng Tự Nhiên (`Natural Story-Driven Duration Law`):** **KHÔNG BAO GIỜ ép video vào trần cứng `90 s`!** Đo thời lượng đọc TTS tự nhiên (`max_atempo <= 1.02`) cộng đủ thời gian cho bàn tay vật lý nhấc/đổi đạo cụ (khung tự nhiên điển hình Sil 3D **`~90–150 s`**, ví dụ `vid_02` = `121.3 s`; `15s`/`45s` chỉ là teaser!).
2. **Luật Thao Tác Tay Vật Lý Trước Ống Kính (`Physical In-Camera Hand/Prop Swap Law` — Cổng `P0 LAZY_POP_SWAP`):** Mọi thay đổi vật dụng (nhấc nắp lưới thép ra → đặt nắp lưới mềm vào, nhấc hộp thấp → đặt hộp cao, đặt/nhấc bát nước, trượt vách ngăn mờ, thò nhíp gắp mồi) **PHẢI** diễn hoạt đầy đủ trong 3D (**`approach → grip → lift/slide → exit/enter → lower → settle/bounce`**) và **camera GIỮ NGUYÊN trên cảnh đổi đồ** để người xem thấy tận mắt chuyển động vật lý. Tuyệt đối cấm cắt/nhảy biến hình `pop-swap`!
3. **Luật Lý Do Trước Sự Thật & Kể Chuyện Đời Thường (`Earned Reason-Before-Fact & Conversational Storytelling Law`):** Tuyệt đối **0 mục *"Bật mí / Fun Fact"* rời rạc** và **0 lặp cụm *"Đó là..."* máy móc**; mọi kiến thức sinh học đều có **`fact_trigger`** nhìn thấy ngay trên khung hình trước khi giải thích, nối bằng văn phong trò chuyện kiểu `vid_02` (*"Thế là bạn..."*, *"Hôm sau..."*, *"Thật ra..."*, kết cầu `"...Vậy mà hồi đầu..."`).
4. **Hoạt Ảnh Quy Trình Thực (`Real Process Animations`) & Cổng `P0 ACTION_PROOF_MISSING`:** Dành thời lượng quay thật cho **`4–5` biến đổi đa thông số**; mọi quy trình sống (lột xác chui vỏ 3D, đa dạng mồi sống + `gut-load`, uống giọt sương, dế đói cắn bọ ngựa mềm, móng kẹt lưới thép, dơi săn siêu âm `✗` vs `✓`) phải diễn hoạt từng bước kèm **Counterfactual (`✗` vs `✓`)**.
5. **Cổng chặn `P0 VISUAL_CLAIM_MISMATCH` & `P0 ARROW_TARGET_MISS`:** Bất kỳ tuyên bố nào có đếm số/gọi tên bộ phận giải phẫu hoặc vật lý (VD: `"5 mắt"`, `"6 chân"`, `"1 tai giữa ngực"`, `"móc chắc"`) **bắt buộc** vượt qua 5 tiêu chí ở cả `Lookdev Gate` lẫn `visual-final-qa`:
   - **Hình khối điêu khắc thật (`Sculpted & High-Contrast`):** Nổi khối rõ với màu/độ bóng tương phản mạnh (ví dụ 3 mắt đơn nổi dạng ngọc vàng hổ phách trong hốc viền đậm).
   - **Không bị che khuất (`Unobstructed`):** Sắp góc râu, chân trước, cành cây, kính hộp sao cho chi tiết lộ hoàn toàn 100% trước ống kính.
   - **Khung macro đủ lớn (`≥ 50%` width, `65–75%` cho cận mặt trực diện):** Khán giả tự đếm được bằng mắt thường trên điện thoại dọc.
   - **Đồ họa 2D chỉ dẫn ngoài viền (`External Leader Arrows Only`):** Đặt `callout_badge` và nhãn chữ ra phía ngoài biên, tuyệt đối cấm đè lên bộ phận đang chứng minh.
   - **Đo tọa độ mũi tên trên PNG render thật (`P0 ARROW_TARGET_MISS`):** Mọi đầu mũi tên 2D (`to_xy`) **PHẢI** được đo pixel trực tiếp trên khung hình PNG đã render thật để chạm chính xác vào bộ phận đích (móng chân sau bám lưới, viền mắt đơn vàng, mặt đồng hồ, hàm dế cắn) — **cấm tuyệt đối chỉ vào ô lưới trống hay khoảng không!**

---

## 6. Mẫu Code Blender 5.3+ (`animate_camera_spline_path`)

```python
from physics_grounding import animate_camera_spline_path

waypoints = [
    # Seq 1: Garden Hook (f1 -> f105, smooth Bezier push-in)
    {"frame": 1,   "loc": (-3.94, -0.44, 0.255), "target": (-4.00, 0.00, 0.220), "lens_mm": 42.0},
    {"frame": 105, "loc": (-3.98, -0.29, 0.232), "target": (-4.00, 0.00, 0.220), "lens_mm": 56.0},
    # Motivated Cut #1 (Garden -> Unified Tabletop): cut_before=True
    {"frame": 106, "loc": (-0.29, -0.46, 0.145), "target": (-0.34, 0.00, 0.060), "lens_mm": 44.0, "cut_before": True},
    # Unbroken glide across LowBox -> White Plate -> LowBox (ZERO cuts!)
    {"frame": 225, "loc": (-0.31, -0.37, 0.125), "target": (-0.34, 0.00, 0.060), "lens_mm": 50.0},
    {"frame": 245, "loc": (0.015, -0.21, 0.215), "target": (0.00, 0.005, 0.025), "lens_mm": 54.0},
    {"frame": 375, "loc": (0.005, -0.175, 0.175), "target": (0.00, 0.005, 0.025), "lens_mm": 58.0},
]

target_empty = animate_camera_spline_path(cam_obj, waypoints, handle_type="AUTO_CLAMPED")
```

Tham chiếu liên quan:
- Tiêu chuẩn vật lý, texture & ánh sáng: [physics_textures_camera_standards.md](./physics_textures_camera_standards.md)
- Ma trận kiểm định không lỗi (`P0 VISUAL_CLAIM_MISMATCH`): [zero_defect_qa_loop.md](./zero_defect_qa_loop.md)
- Công thức kịch bản giữ chân & Deep-Focus Slow-Explain: [script_formula.md](../../sil3d-animal-video/references/script_formula.md)
