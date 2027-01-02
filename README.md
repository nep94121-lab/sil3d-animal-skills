# Sil 3D Animal Explainer Skills

Bộ 2 skill đi kèm dùng để sản xuất video 3D NPR dọc `9:16` hướng dẫn nuôi và giải thích sinh học động vật theo phong cách Sil 3D, từ khâu kiểm chứng khoa học đến dựng Blender, âm thanh, phụ đề karaoke và kiểm định 2 lớp.

## Bước 1 Bắt Buộc: Phân Tích Video Mẫu (`rea-video`)

Trước khi tự tìm đề tài hay sản xuất bất kỳ video nào, bước đầu tiên luôn là **mổ xẻ video mẫu / video viral tham chiếu** bằng repo **`rea-video`** để rút ra `research/reference_video_dna.md`:

- **Repo phân tích video:** https://github.com/JuneYaooo/rea-video
- **Cài đặt nhanh:**
  ```bash
  pip install "rea-video[ocr] @ git+https://github.com/JuneYaooo/rea-video"
  ```
- **Thứ tự bắt buộc toàn bộ quy trình:**
  ```text
  Bước 1: Phân tích video mẫu (rea-video / video-analyst) → research/reference_video_dna.md
     ↓
  Bước 2: Tự tìm con vật / sản phẩm / dàn ý kịch bản (content-scout) → research/content_brief.json
     ↓
  Bước 3: Nghiên cứu & kiểm chứng sinh học (bio-researcher → bio-fact-checker)  ⛔ VERIFIED_PASS
     ↓
  Bước 4+: Kịch bản, Texture, 3D/Physics/Camera, Audio/Sub/MP4 & QA 2 lớp
  ```

## Thành phần

- **`sil3d-animal-video/`** — Quy trình sản xuất trọn gói cho mọi loài vật:
  - **Phase 0.1 (`video-analyst` — Bước 1 bắt buộc):** Phân tích ngược video mẫu bằng **`rea-video`** (https://github.com/JuneYaooo/rea-video) và khóa hồ sơ DNA (`references/video_analysis_protocol.md`).
  - **Phase 0.5 (`content-scout`):** Tự động săn đề tài, loài vật, sản phẩm thú cưng sai/đúng & dàn ý kịch bản viral theo 3 chế độ (`animal_auto`, `product_angle`, `series_batch`), chống trùng bằng `assets_library/used_topics.json` (`references/content_discovery_protocol.md`, `resources/content_brief.schema.json`).
  - Cổng nghiên cứu và kiểm chứng sinh học 2 subagent (`species_profile.json`).
  - Công thức kịch bản vòng hậu quả (`references/script_formula.md`) và template prompt (`references/ai_prompt_templates.md`).
  - Script Blender NPR (`scripts/npr_core.py`, `scripts/import_clean_glb.py`), âm thanh/phụ đề (`scripts/build_vo_and_subs.py`), và ghép video (`scripts/compose_sil3d_video.py`).
- **`sil3d-swarm-studio/`** — Bộ điều phối `/swarm` chia đều **tối đa 12 agent chuyên trách theo 5 Wave** (`Wave 0A video-analyst` → `Wave 0B content-scout` → 4 Wave sản xuất; tái sử dụng `reference_video_dna.md` cho cùng series và bỏ qua Wave 0B nếu đã chốt sẵn đề tài):
  - Kiểm tra hình học/vật lý BVH, texture đóng gói (`scripts/audit_3d_scene.py`, `scripts/physics_grounding.py`).
  - Quy chuẩn máy quay liền mạch và chuyển cảnh (`references/cinematic_one_shot_camera.md`).
  - Vòng lặp sửa lỗi 2 lớp (`references/zero_defect_qa_loop.md`), prompt khởi chạy nhanh (`references/quick_launch_prompts.md`) và phân vai roster (`references/swarm_roster_briefs.md`).

## 4 Luật Sản Xuất Cốt Lõi

1. **Thời lượng tự nhiên theo câu chuyện:** Không ép cứng mốc `90 s`; đo thời lượng đọc TTS tự nhiên và nhịp hành động trước khi chốt số frame (thường `~90–150 s`).
2. **Hoạt ảnh tay/đạo cụ vật lý trong khung hình (`P0 LAZY_POP_SWAP`):** Mọi thao tác nhấc, bỏ, thay nắp, đổi hộp, xịt sương, gắp mồi hay trượt vách ngăn phải diễn hoạt 3D liên tục trên máy quay (không pop-swap sau vết cắt).
3. **Mở kiến thức có lý do trước (`fact_trigger`):** Mọi đặc điểm giải phẫu/tập tính đều phải được kích hoạt bởi sự kiện quan sát được ngay trên màn hình; tránh kể kiểu liệt kê hoặc "Bật mí!" lạc quẻ.
4. **Giữ đều tốc độ giọng & kết trầm gọn (`P0 VOICE_RATE_DRIFT / OUTRO_SPEEDUP`):** Dùng một tốc độ `edge-tts` tự nhiên đồng nhất từ đầu đến cuối (`max_tts_rate_pct <= +14%`, `rate_spread_pct <= 4%`, `outro_rate_pct <= median_rate_pct`, `outro_atempo <= 1.00`), kiểm tra tự động qua `validate_uniform_tts_rates()` trong `sil3d-animal-video/scripts/build_vo_and_subs.py`.

## Chế độ vận hành

- **Full quy trình từ Bước 1 (12 agent / Wave 0A–4):** `Wave 0A video-analyst` phân tích video mẫu bằng `rea-video` (https://github.com/JuneYaooo/rea-video) → `Wave 0B content-scout` tự tìm con vật/sản phẩm/dàn ý kịch bản → `Wave 1` kiểm chứng sinh học (`VERIFIED_PASS`) → `Wave 2–4` sản xuất & kiểm định 2 lớp.
- **Đề tài có sẵn (10 agent / Wave 1–4):** Tái sử dụng `reference_video_dna.md` đã khóa của cùng series và chỉ định trực tiếp loài vật & chủ đề → bỏ qua Wave 0B, chạy thẳng `bio-researcher` → `bio-fact-checker` (`VERIFIED_PASS`) → sản xuất → kiểm định 2 lớp.
- **Chế độ `content-scout` (`Wave 0B`):**
  - `auto_pick`: tự chọn ứng viên `#1` điểm `>= 75/100` (không trùng `used_topics.json`) rồi nối thẳng vào `bio-researcher`.
  - `propose_first`: xuất bảng Top 5 ý tưởng/sản phẩm (`AWAITING_USER_CHOICE`) chờ người dùng chọn `1..5` rồi mới chạy `bio-researcher`.

## Cài đặt nhanh (Antigravity)

Sao chép cả 2 thư mục `sil3d-animal-video/` và `sil3d-swarm-studio/` vào thư mục skill toàn cục:

```powershell
Copy-Item -Recurse .\sil3d-animal-video "$HOME\.gemini\config\skills\"
Copy-Item -Recurse .\sil3d-swarm-studio "$HOME\.gemini\config\skills\"
```

Cấu trúc thư mục nguồn gốc trên máy đang dùng (`C:\Users\Dell\.gemini\config\skills\`) được giữ nguyên khi đóng gói repo này.
