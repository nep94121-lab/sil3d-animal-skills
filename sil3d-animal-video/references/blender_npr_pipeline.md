# Quy Trình Blender 5.3+ NPR Cel-Shading & Kiểm Soát Chất Lượng 3D

Tài liệu này gom toàn bộ kinh nghiệm kỹ thuật **đã kiểm chứng thực tế trên Blender 5.3.1 (`BLENDER_EEVEE`, RTX A1000)** để dựng video nhanh, viền mực sắc, màu chuẩn Sil 3D và **không bao giờ gặp lỗi API hay xuyên kính**.

---

## 1. Năm luật cứng trên Blender 5.3+

1. **Engine:** Dùng `'BLENDER_EEVEE'` (Blender 5.x không còn `'BLENDER_EEVEE_NEXT'`).
2. **Color Management bắt buộc:**
   - `scene.view_settings.view_transform = 'Standard'`
   - `scene.view_settings.look = 'None'`
   - *(Nếu để mặc định `'AgX'`, màu kem/gỗ mật ong/lá cam sẽ bị nén xám bệt!)*
3. **Node Material mặc định bật sẵn:** Không bắt buộc gọi `mat.use_nodes = True` (sẽ phát DeprecationWarning trên Blender 5.3+, sẽ bị gỡ ở 6.0).
4. **Freestyle khi scene rỗng:** Sau `read_factory_settings(use_empty=True)`, `ls.linestyle` mặc định là `None` → **phải tạo mới bằng `bpy.data.linestyles.new("InkStyle")`**.
5. **Grease Pencil v3 Line Art:** Modifier `LINEART` **không có thuộc tính `thickness`** — **phải dùng `mod.radius`** (giá trị thường `0.004–0.008`).

> **Khuyến nghị chọn viền mực:** Dùng **Freestyle** cho render video headless vì độ dày tính theo **pixel màn hình (`3.0 px`)** nên dù zoom từ toàn cảnh (`Shot 1`) sang macro (`Shot 3`) nét viền vẫn đồng đều y hệt Sil 3D. Chỉ dùng GPv3 Line Art khi cần preview live trong viewport hoặc bake nét tĩnh.

---

## 2. Quyết định dựng model: Procedural `bpy` vs AI `.glb` + Cleanup

| Đặc điểm loài vật | Khuyến nghị | Lý do & cách làm |
| :--- | :--- | :--- |
| Hình khối đơn giản, lặp đốt hoặc bóng dáng đặc trưng *(isopod, ốc, cá nhỏ, tép, nòng nọc, sâu, kiến, sứa, trứng)* | **Procedural `bpy`** | Lưới sạch nhẹ, gắn biến animation trực tiếp (14 chân đung đưa, vẫy đuôi sin, cuộn chữ C), chuẩn 100% số đốt/số chân khoa học. |
| Cơ thể phức tạp, nhiều đường cong hữu cơ *(hamster, mèo, chó, chim, kỳ nhông, tắc kè hoa, rùa, ếch nhiều nếp, axolotl)* | **Hybrid AI `.glb` → Blender** | Tạo ảnh turnaround trắng → sinh `.glb` bằng Tripo3D/Meshy/Hunyuan3D → chạy [import_clean_glb.py](../scripts/import_clean_glb.py) để normalize, decimate, lật đúng normal và áp Toon Shader + Freestyle. |

> **Cảnh báo:** Với động vật có số chi/cơ quan đặc trưng (ví dụ isopod `12` hoặc `14` chân, bọ cánh cứng `6` chân, nhện `8` chân), **bắt buộc đếm kiểm bằng mắt trên ảnh preview** trước khi render — AI 3D rất hay sinh dư/thiếu chân!

---

## 3. Công thức Texture & Vật liệu "Vẽ Tay Trên Nền 3D"

Tạo ảnh procedural PNG (`1024–2048 px`) bằng Pillow/NumPy trước khi nạp vào shader qua [npr_core.py](../scripts/npr_core.py) (`make_toon_material(..., tex_path=...)`):

- **Bàn gỗ mật ong:** Ván ngang + đường khe `#582B0A` + mắt gỗ elip kéo dọc trục X.
- **Tường kem hoa văn:** Nền `#A6A08D` + nhánh lá mờ cách đều (ít tương phản để không cướp mắt khỏi hộp nuôi).
- **Lớp nền cắt ngang (`soil_cutaway.png`):** Nền `#6D4C35` + hạt khoáng sáng `#BCA08D` + vệt rễ/hang tối `#250F05` + vài đường rạn sáng mảnh.
- **Lá khô có gân:** 4 tông `#B2421D`, `#C35532`, `#CC8439`, `#F8C084` kèm **gân chính/gân phụ màu kem sáng** (tạo độ tách rõ trên nền đất tối).
- **Mặt nước bể cá (`aquatic`):** Tách hẳn vào collection `Glass` (loại khỏi Freestyle), tô xanh trong `#719FA9` alpha `0.35–0.55`, viền mặt thoáng bằng ribbon trắng `#F4E4CD` uốn sin nhẹ.
- **Kính acrylic / kính bể:** **Không dùng `Principled BSDF` refraction** (chậm và ám màu tối). Dùng `Transparent BSDF` + 2 dải quad nghiêng `45°` màu `#F4E4CD` alpha `0.25–0.32`.

---

## 4. Kỹ thuật Rig & Animation nhẹ, mượt ở 30 fps

- **Bò/đi bộ (côn trùng, thú nhỏ):** Chạy theo đường cong hoặc hàm sin/Bezier bám cao độ `Z` mặt đất, xoay yaw theo tiếp tuyến (`atan2(dy, dx)`), dao động pha xen kẽ các cặp chân (`sin(t*freq + i*pi)`).
- **Bơi lội (cá, tép, axolotl):** Sóng sin dọc trục thân từ đầu đến đuôi (biên độ tăng dần về vây đuôi), lắc nhẹ vây ngực, bong bóng nổi theo đường xoắn ốc `sin/cos`.
- **Thở/biểu cảm:** Co giãn nhẹ phần mang/túi má (`1.00 → 1.05`), nhấp nhô râu/tai, giọt mồ hôi/vòng gợn đồng tâm dạng toon cho cảnh nguy hiểm.
- **Camera:** Luôn dùng `lens_mm` từ **`38–46 mm`** (tránh méo góc rộng kiểu fisheye), `push-in` rất êm (`4–8%` khoảng cách) trong mỗi cảnh 3–4 giây để giữ nhịp sống động mà không chóng mặt.
- **Tối ưu tốc độ render:** Trên GPU `RTX A1000` với `BLENDER_EEVEE` + Freestyle ở `1080×1920`, tốc độ trung bình `~1.7–2.2 s/frame` (`~13 phút` cho `450` frames, `~26 phút` cho `900` frames).

---

## 5. Cổng chặn lỗi bắt buộc trước khi render hàng loạt

### A. Chống xuyên kính / xuyên thành hộp (`clamp_mesh_to_bounds`)
Bài học thực tế từ dự án Sil 3D remake: cụm rêu đặt hơi sát biên có thể phình qua thanh khung xanh và mặt kính trước. **Bắt buộc** gọi hàm `clamp_mesh_to_bounds(obj, xmin, xmax, ymin, ymax)` trong [npr_core.py](../scripts/npr_core.py) cho **mọi** cụm rêu, lá khô, sỏi, lớp lót giấy hoặc thức ăn đặt trong hộp/bể/lồng (chừa biên an toàn `5–8 mm` bên trong thành kính trong).

### B. Cổng Lookdev Gate (`--mode lookdev`)
1. Chọn 4 khung đại diện (1 khung mỗi sân khấu hoặc cảnh cao trào).
2. Render full `1080×1920` (chỉ mất ~5–10 giây!).
3. Ghép contact sheet `qa/lookdev_compare.png` và **mở xem bằng `read_file`**.
4. Chấm đủ 5 câu hỏi trước khi bấm `--mode full`:
   - Màu tổng thể có sáng ấm, phẳng kiểu minh họa (không tối/bết như PBR)?
   - Viền mực `#140703` có đều ~3 px, không đen đặc quanh kính/song lồng?
   - Có vật thể nào lơ lửng, chìm lút hay xuyên kính/tường không?
   - Số lượng chi/bộ phận con vật có đúng chuẩn `species_profile.json` không?
   - Vùng trên (`Y = 12–17%`) cho Callout Pill và vùng dưới (`Y = 70–78%`) cho phụ đề có đủ thoáng sạch không?

### C. Render bù theo đoạn (`--start-frame` / `--end-frame`)
Luôn hỗ trợ render theo khoảng frame để khi QA bắt lỗi 1 shot (như rêu xuyên kính ở Shot 4), chỉ cần render bù đúng shot đó (`~100` frames ≈ `3 phút`) rồi chạy lại [compose_sil3d_video.py](../scripts/compose_sil3d_video.py) (`~15 giây`).
