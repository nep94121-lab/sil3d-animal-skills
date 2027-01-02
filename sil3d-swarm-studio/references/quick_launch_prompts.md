# Bộ Prompt Gọi Nhanh (Lưu Sẵn Để Copy 1 Chạm)

Lưu sẵn các mẫu câu lệnh gọi trực tiếp skill `sil3d-swarm-studio` và `sil3d-animal-video` để bạn chỉ cần copy, thay đường dẫn video mẫu / tên con vật & thời lượng rồi chạy.

---

## 0. Prompt Full Quy Trình Từ Bước 1 (`rea-video` Phân Tích Video Trước → Tìm Con Vật/Sản Phẩm → Làm Video → QA 2 Lớp)

```text
/swarm Dùng cả 2 skill `sil3d-animal-video` và `sil3d-swarm-studio` chạy đầy đủ từ Bước 1 (tối đa 12 agent, Wave 0A–4):
- Video mẫu / viral cần phân tích trước: [đường dẫn ref.mp4 hoặc link video]
- Repo phân tích video: https://github.com/JuneYaooo/rea-video
- Loài vật / sản phẩm: [tự tìm bằng content-scout (animal_auto / product_angle) HOẶC ghi rõ đề tài]
- Chính sách chọn đề tài (`selection_policy`): [auto_pick / propose_first]
- Thời lượng: Tự nhiên theo câu chuyện (~90–150s, đo TTS thật, KHÔNG ép 90s)
- Giọng đọc & ngôn ngữ: Tiếng Việt (vi-VN-NamMinhNeural)
- Watermark kênh: [@TenKenhCuaBan]

Yêu cầu cứng:
1. Wave 0A (`video-analyst`): PHẢI chạy `rea-video` phân tích toàn bộ video mẫu (nhịp cắt, góc máy, lớp phủ 2D, giọng/BGM/SFX) và khóa `research/reference_video_dna.md` TRƯỚC TIÊN rồi mới sang các bước sau.
2. Wave 0B (`content-scout`): bám theo `reference_video_dna.md`, kiểm tra `assets_library/used_topics.json` chống trùng, chấm điểm >= 75/100 và lưu `research/content_brief.json` (bỏ qua nếu đã chốt sẵn đề tài).
3. Wave 1 (`bio-researcher` -> `bio-fact-checker`): kiểm chứng cả dữ liệu sinh học lẫn góc sản phẩm sai/đúng, đạt `VERIFIED_PASS` trước khi viết kịch bản.
4. Wave 2–4 (10 agent sản xuất & kiểm toán): lặp vòng sửa lỗi cho đến khi `geometry-physics-auditor` và `visual-final-qa` đều báo `PASS` (0 P0, 0 P1).
```

---

## 1. Prompt gọi `/swarm` 10 Agent không lỗi (khi đã có sẵn loài vật/chủ đề)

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

## 1B. Prompt `/swarm` Tự Động 100% (11 Agent — Tự tìm con vật / sản phẩm + Tự nghĩ kịch bản)

```text
/swarm Dùng cả 2 skill `sil3d-animal-video` và `sil3d-swarm-studio` ở chế độ tự động 11 agent (Wave 0–4):
- Chế độ tìm đề tài (`mode`): [animal_auto / product_angle / series_batch]
- Chính sách chọn (`selection_policy`): auto_pick
- Nhóm loài / sản phẩm ưu tiên (tùy chọn): [tất cả 6 nhóm / thủy sinh / côn trùng / bò sát / thú nhỏ / chim / thú cưng lớn]
- Thời lượng: Tự nhiên theo câu chuyện (~90–150s, đo TTS thật, KHÔNG ép 90s)
- Giọng đọc & ngôn ngữ: Tiếng Việt (vi-VN-NamMinhNeural)
- Watermark kênh: [@TenKenhCuaBan]

Yêu cầu cứng:
1. Chạy Wave 0 `content-scout`: kiểm tra `assets_library/used_topics.json` chống trùng, quét xu hướng mới, chấm điểm thang 100 (>= 75), lưu `research/content_brief.json` đúng `content_brief.schema.json`, tự chốt ứng viên #1 (`READY_FOR_BIO_RESEARCH`) và cập nhật `used_topics.json`.
2. Cổng khoa học bắt buộc: `bio-researcher` -> `bio-fact-checker` phải kiểm chứng cả dữ liệu sinh học lẫn góc sản phẩm sai/đúng, đạt `VERIFIED_PASS` trước khi viết kịch bản.
3. Chạy đủ Wave 2–4 (10 agent sản xuất & kiểm toán) đến khi `geometry-physics-auditor` và `visual-final-qa` đều báo `PASS` (0 P0, 0 P1).
```

---

## 1C. Prompt Chỉ Tìm Top 5 Ý Tưởng Con Vật / Sản Phẩm + Kịch Bản Để Chọn Trước

```text
Dùng skill `sil3d-animal-video` (`Phase 0.5 content-scout`) để săn Top 5 ý tưởng video Sil 3D cho tôi chọn trước:
- Chế độ (`mode`): [animal_auto / product_angle / series_batch]
- Chính sách chọn (`selection_policy`): propose_first
- Nhóm ưu tiên (tùy chọn): [tất cả 6 nhóm / phụ kiện thú cưng hay mua nhầm]

Yêu cầu:
1. Đọc `assets_library/used_topics.json` để tránh trùng đề tài đã làm.
2. Lưu `research/content_brief.json` đúng `content_brief.schema.json` với `handoff_status: "AWAITING_USER_CHOICE"`.
3. Trình bày bảng Top 5 gồm: Loài vật, Sản phẩm sai → đúng, Hook 3s, 4–5 biến đổi dự kiến, `fact_triggers`, tổng điểm `/100`, rồi DỪNG chờ tôi chọn số 1–5 trước khi chạy `bio-researcher`.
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
