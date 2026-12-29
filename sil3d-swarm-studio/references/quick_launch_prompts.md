# Bộ Prompt Gọi Nhanh (Lưu Sẵn Để Copy 1 Chạm)

Lưu sẵn các mẫu câu lệnh gọi trực tiếp skill `sil3d-swarm-studio` và `sil3d-animal-video` để bạn chỉ cần copy, thay tên con vật & thời lượng rồi chạy.

---

## 1. Prompt gọi `/swarm` 10 Agent không lỗi (chính)

```text
/swarm Dùng cả 2 skill `sil3d-animal-video` và `sil3d-swarm-studio` để làm video 3D NPR phong cách Sil 3D:
- Loài vật & chủ đề: [VD: Đừng nuôi cá Betta trong bình thủy tinh tròn]
- Thời lượng: [90–150s mặc định cho video đầy đủ / 15s-45s chỉ làm teaser]
- Giọng đọc & ngôn ngữ: Tiếng Việt (vi-VN-NamMinhNeural, nhịp trầm ấm Deep-Focus 210–240 syl/m)
- Watermark kênh: [@TenKenhCuaBan]

Yêu cầu cứng:
1. Chia đủ 10 agent chuyên trách theo 4 Wave trong `sil3d-swarm-studio` (không gom việc, không tiết kiệm).
2. Chặn cứng cổng khoa học: `bio-researcher` -> `bio-fact-checker` phải đạt `VERIFIED_PASS` trước khi viết kịch bản.
3. Áp dụng **Luật Biến Đổi Đa Thông Số kiểu Isopod (`4–5` biến đổi môi trường sống)**, **Action-Proof + Counterfactual (`✗` vs `✓`)** cho mọi siêu năng lực/cơ quan/nguy cơ, và **Hồi Fun-Fact & Vòng Đời (`3–4` fun-fact trực quan)**.
4. Chạy đủ `texture-artist` (100% bề mặt có texture), `physics-animator` (snap/settle/BVHTree/clamp không xuyên tường, không khối xuyên khối, không lơ lửng), và `lighting-camera-td` (Standard, bàn hợp nhất, spline mượt `animate_camera_spline_path`, macro `>= 50%` width).
5. Lặp vòng sửa lỗi với `geometry-physics-auditor` (`audit_3d_scene.py`) và `visual-final-qa` (chặn cứng `P0 VISUAL_CLAIM_MISMATCH` và `P0 ACTION_PROOF_MISSING`) cho đến khi CẢ HAI báo `PASS` với 0 lỗi P0 và 0 lỗi P1.
```

---

## 2. Prompt gọi lẻ `sil3d-animal-video` (khi không dùng `/swarm`)

```text
Dùng skill `sil3d-animal-video` làm một video giáo dục 3D NPR phong cách Sil 3D:
- Loài vật & góc nhìn: [VD: Đừng nuôi cá Betta trong bình thủy tinh tròn]
- Thời lượng: [90–150s mặc định đầy đủ / 15s-45s chỉ làm teaser]
- Ngôn ngữ & giọng: Tiếng Việt (vi-VN-NamMinhNeural)
- Chế độ sản xuất: [True 3D Blender NPR / Hybrid Tripo3D + Blender / AI Keyframe + I2V]
- Watermark kênh: [@TenKenhCuaBan]

Yêu cầu bắt buộc:
1. Chạy đủ 2 subagent độc lập `bio-researcher` -> `bio-fact-checker` và dừng chờ `VERIFIED_PASS` trước khi viết kịch bản.
2. Lưu `species_profile.json`, `fact_check_report.md`, `script.md`, `storyboard.json`, tài nguyên 3D, `master_audio.wav`, `subtitles.srt`, `subtitles.ass`, video MP4 cuối và báo cáo QA có SHA-256.
```

---

## 3. Ba mẫu điền sẵn dùng ngay (Ví dụ)

### Cá Betta (120s — Chuẩn đầy đủ Archetype `aquatic`)
```text
/swarm Dùng cả 2 skill `sil3d-animal-video` và `sil3d-swarm-studio` để làm video 3D NPR phong cách Sil 3D:
- Loài vật & chủ đề: Đừng nuôi cá Betta trong bình thủy tinh tròn!
- Thời lượng: 120s (đủ 4–5 biến đổi đa thông số + Action-Proof cơ quan mê cung & chu trình nitơ + Hồi vòng đời tổ bọt)
- Giọng đọc & ngôn ngữ: Tiếng Việt (vi-VN-NamMinhNeural)
- Watermark kênh: [@TenKenhCuaBan]

Yêu cầu cứng:
1. Chia đủ 10 agent chuyên trách theo 4 Wave trong `sil3d-swarm-studio` (không gom việc, không tiết kiệm).
2. Chặn cứng cổng khoa học: `bio-researcher` -> `bio-fact-checker` phải đạt `VERIFIED_PASS` trước khi viết kịch bản.
3. Chạy đủ `texture-artist`, `physics-animator` (tách nước & kính vào collection `Glass`, không xuyên kính/bể, không lơ lửng), và `lighting-camera-td` (Standard, nắng nhất quán, Bezier zoom/dolly mượt).
4. Lặp vòng sửa lỗi với `geometry-physics-auditor` và `visual-final-qa` cho đến khi CẢ HAI báo `PASS` với 0 lỗi P0 và 0 lỗi P1.
```

### Hamster Syria (120s — Chuẩn đầy đủ Archetype `small_mammal`)
```text
/swarm Dùng cả 2 skill `sil3d-animal-video` và `sil3d-swarm-studio` để làm video 3D NPR phong cách Sil 3D:
- Loài vật & chủ đề: Đừng mua lồng sắt nhỏ và mùn cưa thông cho Hamster Syria!
- Thời lượng: 120s (đủ 4–5 biến đổi đa thông số + Action-Proof cong cột sống vs bánh xe chuẩn & đào hang + Hồi Fun-Fact túi má)
- Giọng đọc & ngôn ngữ: Tiếng Việt (vi-VN-NamMinhNeural)
- Watermark kênh: [@TenKenhCuaBan]

Yêu cầu cứng:
1. Chia đủ 10 agent chuyên trách theo 4 Wave trong `sil3d-swarm-studio` (không gom việc, không tiết kiệm).
2. Chặn cứng cổng khoa học: `bio-researcher` -> `bio-fact-checker` phải đạt `VERIFIED_PASS` trước khi viết kịch bản.
3. Chạy đủ `texture-artist`, `physics-animator` (đảm bảo hamster, bánh xe, cát tắm, nhà gỗ không xuyên lồng, không xuyên nền lót sâu), và `lighting-camera-td` (Standard, nắng nhất quán, Bezier zoom/dolly mượt).
4. Lặp vòng sửa lỗi với `geometry-physics-auditor` và `visual-final-qa` cho đến khi CẢ HAI báo `PASS` với 0 lỗi P0 và 0 lỗi P1.
```

### Tắc kè da báo / Leopard Gecko (105s — Chuẩn đầy đủ Archetype `reptile_amphibian`, hoặc 45s chỉ làm teaser)
```text
/swarm Dùng cả 2 skill `sil3d-animal-video` và `sil3d-swarm-studio` để làm video 3D NPR phong cách Sil 3D:
- Loài vật & chủ đề: Vì sao Leopard Gecko cần đủ 3 hang ẩn nấp và vùng nóng lạnh?
- Thời lượng: 105s (đủ 4–5 biến đổi đa thông số + Action-Proof UVB/MBD & lột da + Hồi Fun-Fact rụng đuôi tự vệ)
- Giọng đọc & ngôn ngữ: Tiếng Việt (vi-VN-NamMinhNeural)
- Watermark kênh: [@TenKenhCuaBan]

Yêu cầu cứng:
1. Chia đủ 10 agent chuyên trách theo 4 Wave trong `sil3d-swarm-studio` (không gom việc, không tiết kiệm).
2. Chặn cứng cổng khoa học: `bio-researcher` -> `bio-fact-checker` phải đạt `VERIFIED_PASS` trước khi viết kịch bản.
3. Chạy đủ `texture-artist`, `physics-animator` (clamp toàn bộ hang/đá/rêu trong hộp kính, 0 xuyên tường, 0 lơ lửng), và `lighting-camera-td` (Standard, nắng nhất quán, Bezier zoom/dolly mượt).
4. Lặp vòng sửa lỗi với `geometry-physics-auditor` và `visual-final-qa` cho đến khi CẢ HAI báo `PASS` với 0 lỗi P0 và 0 lỗi P1.
```

---

## 4. Prompt sửa bù nhanh 1 Shot / kiểm tra lại lỗi

```text
Dùng skill `sil3d-swarm-studio` để chạy kiểm toán và sửa bù dự án tại `[DUONG_DAN_DU_AN]`:
1. Chạy `audit_3d_scene.py` trên `production/blender/scene_final.blend` (đủ frame đầu/giữa/cuối mỗi shot).
2. Giao đúng agent sửa từng lỗi `P0`/`P1` (xuyên tường, xuyên khối, bay lơ lửng, thiếu texture, camera giật).
3. Chỉ render bù đúng khoảng `--start-frame/--end-frame` bị ảnh hưởng, ghép lại MP4 và kiểm định lại bằng cả `geometry-physics-auditor` và `visual-final-qa` đến khi 0 lỗi P0/P1.
```
