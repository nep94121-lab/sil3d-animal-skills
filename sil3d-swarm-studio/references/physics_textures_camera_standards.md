# Tiêu Chuẩn Cứng: Vật Lý, Texture, Ánh Sáng & Camera Chuyển Động

Tài liệu này định nghĩa **4 trụ cột không khoan nhượng** cho `sil3d-swarm-studio`. Bất kỳ vi phạm nào ở mức `P0` đều chặn xuất bản và quay vòng sửa.

---

## 1. Vật lý, tiếp xúc bề mặt & chống xuyên khối (Zero Clipping)

| Quy tắc | Ngưỡng đo cứng | Cách đảm bảo (bắt buộc làm ở `physics-animator`) |
| :--- | :---: | :--- |
| **Không xuyên tường / kính hộp** | Biên an toàn trong `≥ 5 mm` | Gọi `clamp_object_inside_enclosure(obj, inner_bounds)` trên **mọi** đạo cụ, rêu, lá, sỏi, lớp lót và con vật bên trong hộp/bể/lồng. |
| **Không khối xuyên khối** | `0` cặp solid chồng lấn sâu (`BVHTree` overlap) | Chạy `separate_overlapping_objects(objs, min_gap=0.002)` hoặc mô phỏng `settle_props_rigidbody()` trước khi chốt khung hình. |
| **Không bay lơ lửng / lún đất** | Khe hở đáy `≤ 3 mm` (`0.003 m`) | Chạy `snap_object_to_surface(obj, support_objs)` bằng downward raycast theo evaluated depsgraph. |
| **Quỹ đạo rơi tự nhiên** | Gia tốc `g ≈ 9.81 m/s²` (theo scale cảnh) | Giọt nước, hạt đất, thức ăn thả xuống phải rơi theo parabol `z(t) = z0 + v0*t - 0.5*g*t²` và bật nhẹ (squash-stretch `1.04→0.97→1.0`) khi chạm mặt nền. |
| **Chuyển động chi khớp tốc độ** | Không trượt chân trên đất | Tần số bước chân / vẫy đuôi tỉ lệ thuận với vận tốc tịnh tiến (`distance_per_cycle ≈ stride_length`). Con vật quay đầu `yaw` theo tiếp tuyến đường đi `atan2(dy, dx)`. |

---

## 2. Texture & Vật liệu 100% (Cấm khối trơn xám)

- **Mọi mesh hiển thị** (trừ `Glass` và hiệu ứng `FX` trong suốt) **phải có vật liệu rõ ràng** và **ít nhất 1 lớp texture PNG (`1024–2048 px`) hoặc mạng node procedural/toon đầy đủ** — tuyệt đối cấm để `Principled BSDF` mặc định màu xám trắng.
- **UV bắt buộc:** Mọi mesh gắn `ShaderNodeTexImage` phải có ít nhất 1 UV map (`len(mesh.uv_layers) > 0`), không kéo giãn nhòe chữ/vân.
- **Zero pink missing textures:** Mọi image node phải tải hợp lệ (tồn tại trên ổ đĩa hoặc `packed_file != None`).
- **Tài liệu chứng minh trước khi dựng cảnh:** `texture-artist` bắt buộc xuất `qa/texture_sheet.png` cho `asset-modeler` và Coordinator duyệt qua `read_file`.

---

## 3. Ánh sáng & Phong cách Cel-Shading nhất quán

- **Color Management:** Bắt buộc `view_transform = 'Standard'`, `look = 'None'`, `exposure = 0.0`, `gamma = 1.0`. *(Chặn lỗi dùng `AgX` làm xỉn màu.)*
- **Hệ đèn chuẩn Sil 3D:**
  - 1 đèn `SUN` chính góc dịu (phương vị ổn định trên **tất cả các cảnh** trong cùng 1 phòng để bóng đổ không nhảy trái/phải vô lý khi cắt shot!).
  - 1 nguồn sáng nền môi trường ấm (`World Background` strength `~0.55–0.75`) để bóng cel không bao giờ đen kịt hoặc bết tối.
- **Viền mực sạch:** `Freestyle` màu `#140703`, độ dày `3.0 px` @ `1080×1920`, **loại trừ hoàn toàn collection `Glass` và `FX`** để mặt kính trong veo, không có đường lưới đen cắt ngang chủ thể.

---

## 4. Camera Choreography & Chuyển động Zoom hợp lý

Đọc đầy đủ ngữ pháp quay phim 6-video Sil 3D tại [cinematic_one_shot_camera.md](./cinematic_one_shot_camera.md).

| Thông số | Khoảng chuẩn | Lỗi bị chặn |
| :--- | :---: | :--- |
| **Bố cục bàn hợp nhất (Unified Tabletop)** | Đặt `Mistake Box`, `White Plate`, `Ideal Enclosure` trên **1 mặt bàn gỗ** (`X=-0.34 / 0.00 / +0.34`) | Cấm tách 3 sân khấu cách nhau hàng mét rồi cắt cảnh slideshow trên cùng một hộp nuôi. |
| **Tiêu cự ống kính (`lens_mm`)** | **`35–58 mm`** (`60–66 mm` cho cực cận giải phẫu; giới hạn cứng `28–70 mm`) | Quá rộng `<28 mm` gây méo phối cảnh/fisheye; quá dài `>70 mm` làm phẳng bẹt mất chiều sâu diorama. |
| **Cú máy Spline liên tục & Cắt có động cơ** | Dùng `animate_camera_spline_path()` (**Bezier `AUTO_CLAMPED`**, cú máy `8–20 s` với micro-beat `1.5–2.5 s`); chỉ đặt `cut_before=True` khi nhảy tỷ lệ macro/X-ray, đổi thế giới, hoặc cú đấm thảm họa | Tuyệt đối không dùng keyframe tuyến tính giật cục, không overshoot sau cú cắt, và cấm cắt cứng lặp khuôn mỗi `5 s` trên cùng một chiếc hộp (`CAM_JERK`). |
| **Tỷ lệ lấp khung chủ thể (Hero Fill)** | **`35–55%`** chiều rộng khung trên beat macro (`≥ 25%` khung thường); **`≥ 50%`** (khuyến nghị **`65–75%`**) với mọi đặc điểm giải phẫu có đếm số/gọi tên (`"5 mắt"`, `"6 chân"`, `"1 tai giữa ngực"`) | Cấm để con vật bé tí (`< 20%` chiều rộng) hoặc để chi tiết giải phẫu bị chìm/bị che khi đang thuyết minh (`P0 VISUAL_CLAIM_MISMATCH`). |
| **Chứng minh đặc điểm trực quan (`P0 VISUAL_CLAIM_MISMATCH`)** | Điêu khắc nổi khối + tương phản cao + **0** vật/râu che khuất + khung macro `≥ 50%` width + chỉ dùng đường dẫn/nhãn **ngoài viền** | Cấm tuyệt đối việc lời thoại nói `"5 mắt"` nhưng trên hình chỉ nhìn rõ 2 mắt, hoặc đặt badge/chữ/mũi tên đè lên chính chi tiết đang cần chứng minh! |
| **Chứng minh Hành động & Phản chứng (`P0 ACTION_PROOF_MISSING`)** | Action-Proof Shot đang hoạt động thật + Counterfactual (`✗` thiếu/sai vs `✓` có/đúng) cho mọi siêu năng lực, cơ quan, nguy cơ | Cấm chỉ kể miệng siêu năng lực (như tai né dơi, 5 mắt săn mồi, lỗ thở) mà không quay cảnh nó hoạt động và hậu quả nếu không có! |
| **Chuẩn Đầy Đủ `90–150 s` (`Isopod Multi-Parameter` + `Deep-Focus` + `Life-Cycle Payoff`)** | Mặc định **`90–150 s`** (`15s/45s` chỉ là teaser); **`4–5`** biến đổi môi trường đa thông số + **`3–4`** fun-fact trực quan & hồi vòng đời; nhịp `210–240` syl/m, pause `200–480 ms`, 4 bước `Show 3D → Tại sao & Như thế nào → Để làm gì → Nuôi chú ý gì` | Cấm nhồi video hướng dẫn đầy đủ vào `45 s` hoặc sa đà 1 thông số mà bỏ qua nhiệt/ẩm/thông gió/nước/thức ăn/xã hội; giữ chuyển động máy mượt (`static% < 1.5%`). |
| **Động năng khung hình (`MAD`)** | **`mad_med = 3.6–4.6`**, **`mad_p90 = 10.8–20.1`**, **`static% < 1.5%`** (trần `< 3.2%`) | Cấm khung hình phẳng lỳ `mad_p90 <= 4.0` chỉ zoom nhè nhẹ `2%/s` mà không có chuyển động lướt/crane/đạo cụ. |
| **Không đâm xuyên tường/kính** | Giữ khoảng cách camera tới mọi solid mesh **`≥ 0.03 m`** (`clip_start = 0.01 m`) | Cấm camera nằm bên trong hộp, tường sau, mặt bàn hoặc cắt ngang kính (`CAM_CLIP_WALL`). |
| **Liên tục không gian (180° rule)** | Giữ cùng trục nhìn trước-sau khi lướt hoặc cắt giữa cảnh toàn → cảnh cận trong cùng hộp/bể | Tránh đảo lộn trái-phải (ví dụ vùng rêu ẩm Shot 2 ở trái sang Shot 4 nhảy sang phải!). |
| **Vùng an toàn chữ & Đồ họa 2D** | Trên cùng **`Y = 12–17%`** (pill ngữ nghĩa `danger`/`solution`/`curiosity`) · Dưới cùng **`Y = 70–78%`** (phụ đề) · 5 primitive `overlays_2d[]` (`arrow`, `red_x`, `callout_badge`, `caliper`, `zoom_ring`) đặt **ngoài viền** với leader arrow | Không để đầu con vật/mặt đất chính, 6 lỗ thông hơi hay đặc điểm giải phẫu bị pill/badge/nhãn che trực tiếp; cấm thiếu đồ họa chỉ điểm trên beat giải phẫu/so sánh. |

Tham chiếu liên quan: [zero_defect_qa_loop.md](./zero_defect_qa_loop.md) · [script_formula.md](../../sil3d-animal-video/references/script_formula.md)
