---
name: sil3d-swarm-studio
description: >-
  Multi-agent /swarm production orchestrator for Sil 3D-style vertical (9:16) 3D NPR cel-shaded animal and explainer videos. Splits work across Wave 0 (`content-scout` for autonomous viral animal, pet-product, and script-concept discovery) plus 4 production Waves (up to 11 specialized agents total) with zero overloading (content scout, biology researcher, independent fact-checker, script director, texture artist, asset modeler, physics animator, lighting/camera TD, audio/subtitle engineer, automated 3D BVH physics/texture auditor, and visual final QA) and enforces a strict zero-defect fix loop eliminating wall clipping, mesh interpenetration, floating props, missing textures, inconsistent lighting, and unnatural camera zoom or motion. Use whenever the user invokes /swarm with sil3d-animal-video, asks to auto-find viral animal/pet-product ideas and produce a video, or asks to divide a 3D video project cleanly across parallel agents until zero defects remain.
---

# Sil 3D Swarm Studio (`sil3d-swarm-studio`)

Skill điều phối **tối đa 11 agent chuyên trách song song (Wave 0 + 4 Wave sản xuất)** trên bảng `/swarm` để sản xuất video 3D NPR phong cách **Sil 3D** với chất lượng cao nhất — **không gom việc, không làm ẩu, không bỏ qua kiểm tra vật lý**. Kết hợp trực tiếp với [sil3d-animal-video](../sil3d-animal-video/SKILL.md). Khi người dùng chưa chốt đề tài/con vật/sản phẩm, **Wave 0 (`content-scout`)** tự động quét xu hướng, chống trùng lặp và dựng dàn ý kịch bản trước khi mở Wave 1.

## Triết lý cốt lõi: 1 Agent = 1 Nghề = 0 Lỗi Vật Lý

Tuyệt đối **không** giao 1 agent vừa dựng hình vừa vẽ texture vừa làm vật lý vừa đặt đèn vừa tự chấm điểm. Mọi lỗi chí mạng sau đây bị **chặn cứng bằng code đo đạc 3D (`BVHTree`) + duyệt ảnh trực quan**:
1. **Vật lý & Va chạm:** cấm xuyên tường/kính (`CLIP_WALL`), cấm khối xuyên khối (`MESH_OVERLAP`), cấm lơ lửng/lún (`FLOATING`), bắt buộc dùng raycast snap / Rigid Body settle / clamping.
2. **Texture & Vật liệu:** cấm khối trơn xám không texture (`BARE_UNTEXTURED` / `NO_MATERIAL` / `MISSING_UV` / `MISSING_IMAGE`).
3. **Ánh sáng & Màu:** bắt buộc `View Transform = Standard`, hướng nắng nhất quán giữa các shot cắt, đủ sáng ấm sạch 2–3 bậc cel-shading.
4. **Camera & Chuyển động điện ảnh (`Natural Story-Driven Duration` `~90–150 s`, In-Camera Hand Swaps & Earned Storytelling):** **KHÔNG BAO GIỜ ép thời lượng vào trần cứng `90 s`** — đo thời lượng TTS tự nhiên (`max_atempo <= 1.02`) + đủ khoảng thở cho thao tác tay vật lý (`vid_02` = `121.3 s`). Kể chuyện đời thường kiểu `vid_02` (**Earned Reason-Before-Fact**: 0 *"Bật mí / Fun Fact"* rời rạc, 0 lặp *"Đó là..."* máy móc, kết cầu `"...Vậy mà hồi đầu..."`). Kết hợp giữ camera ngay trên cảnh **bàn tay vật lý nhấc/đổi đồ** với whip-glide sắc gọn `0.30–0.45 s` + cắt có động cơ, đủ **`4–5` biến đổi đa thông số** + **Hoạt ảnh quy trình thực 3D**. Xem [cinematic_one_shot_camera.md](./references/cinematic_one_shot_camera.md).
5. **Chặn cứng `P0 VOICE_RATE_DRIFT / OUTRO_SPEEDUP`, `P0 LAZY_POP_SWAP`, `P0 VISUAL_CLAIM_MISMATCH` (`ARROW_TARGET_MISS`) & `P0 ACTION_PROOF_MISSING`:** (a) **Audio-First & Đồng đều tốc độ giọng:** dùng **1 mức `edge-tts rate` duy nhất** toàn bài (`max_tts_rate_pct <= +14%`, `rate_spread_pct <= 4%`, `max_atempo <= 1.03`, `outro_rate_pct <= median` & `outro_atempo <= 1.00`, **CẤM `native_rate_map` đẩy `+30%..+100%`** ở beat cuối; đoạn kết viết gọn trầm lắng kiểu *"ồ..."* hoặc thêm `+1–2` ô nhịp); (b) Mọi đổi nắp/hộp/bát/vách/nhíp **PHẢI** diễn hoạt tay vật lý trong 3D (`nhấc lên → mang ra → đặt vào`) ngay trước ống kính — **cấm nhảy biến hình `pop-swap`!**; (c) Mọi chi tiết đếm số/gọi tên **PHẢI** điêu khắc rõ, macro `≥ 50%` width, và **MỌI đầu mũi tên 2D PHẢI đo pixel trên PNG đã render thật**; (d) Mọi siêu năng lực/cơ quan/nguy cơ **PHẢI** có `fact_trigger` + **Action-Proof Shot + Counterfactual (`✗` vs `✓`)**. Xem [zero_defect_qa_loop.md](./references/zero_defect_qa_loop.md).

---

## Kiến trúc 5 Wave — Đội hình 11 Agent Chuyên Biệt

> **Ghi chú:** **Wave 0 (`content-scout`)** tự chạy khi người dùng để trống loài vật/sản phẩm/kịch bản hoặc yêu cầu tự tìm ý tưởng viral. Nếu người dùng đã chốt sẵn loài vật + chủ đề cụ thể, bỏ qua Wave 0 và chạy thẳng đội hình 10 agent (Wave 1–4).

| Wave | Roster Name | Model đề xuất | Sở hữu độc quyền (Files) | Nhiệm vụ duy nhất |
| :-: | :--- | :--- | :--- | :--- |
| **0** | `content-scout` | `gemini-helium-high` | `research/content_brief.json` (+ cập nhật `assets_library/used_topics.json`) | Tự tìm loài vật, sản phẩm thú cưng sai/đúng & dàn ý kịch bản (`>= 75/100`), chống trùng lặp; xuất `auto_pick` hoặc `propose_first` Top 5 |
| **1** | `bio-researcher` | `gemini-helium-high` | `research/species_profile.json` | Tìm thuộc tính sống, giải phẫu, thông số nuôi (≥2 nguồn/số); đọc `content_brief.json` nếu Wave 0 đã chạy |
| **1** | `bio-fact-checker` | `gemini-4-neon-high` | `research/fact_check_report.md` | Phản biện độc lập, chặn cờ đỏ phúc lợi (`VERIFIED_PASS` gate) |
| **2** | `script-director` | `gemini-4-neon-high` | `production/script.md`, `production/storyboard.json` | Kịch bản **`90–150s`** (`4–5` biến đổi đa thông số + Action-Proof/Counterfactual + `3–4` Fun-Fact/Vòng đời, `210–240` syl/m), bàn hợp nhất, spline/overlays |
| **2** | `texture-artist` | `gemini-helium-high` | `production/blender/textures/*.png`, `qa/texture_sheet.png` | Vẽ 100% texture 2D nét minh họa (gỗ, tường, nền, lá, da/vỏ, nhãn) |
| **3** | `asset-modeler` | `gemini-4-neon-high` | `production/blender/build_assets.py`, `assets_library/animals/<id>/` | Dựng hình chuẩn giải phẫu, UV sạch, origin `Z=0`, gắn đủ texture |
| **3** | `physics-animator` | `gemini-4-neon-high` | `production/blender/apply_physics_anim.py` | Chạy [physics_grounding.py](./scripts/physics_grounding.py): snap mặt đất, tách va chạm, Rigid Body settle, clamp trong hộp, animation khớp nhịp |
| **3** | `lighting-camera-td` | `gemini-4-neon-high` | `production/blender/setup_light_cam_render.py`, `production/renders/**` | `Standard`, ánh sáng nhất quán, Freestyle `3.0 px`, Bezier zoom/dolly mượt, Lookdev Gate & render 1080×1920 |
| **3** | `audio-sub-engineer` | `gemini-helium-high` | `production/audio/*`, `output/final.mp4` | Chạy song song: VO + 4 `"ding!"` + foley + BGM `-19 dB` + `.srt`/`.ass`/`timings.json` → ghép MP4 cuối |
| **4** | `geometry-physics-auditor` | `gemini-4-neon-high` | `qa/3d_audit.json` | Chạy [audit_3d_scene.py](./scripts/audit_3d_scene.py) quét toàn cảnh bằng `BVHTree` (va chạm, xuyên kính, bay, thiếu texture, camera xuyên tường) |
| **4** | `visual-final-qa` | `gemini-4-neon-high` | `qa/qa_report.md`, `qa/final_ab_comparison.png`, `qa/manifest_sha256.txt` | Kiểm tra `ffprobe`/motion/loudness + duyệt ảnh multi-frame & dải chuyển động zoom, đối chiếu Sil 3D |

---

## Quy trình điều phối `/swarm` (Coordinator)

1. **Khởi tạo bảng & Overview UI:**
   - Gọi `swarm(action="title", title="Sil 3D Swarm: <Ten Loai>")`.
   - Sao chép [swarm_plan.template.json](./resources/swarm_plan.template.json) vào `<appData>/brain/<conv_id>/.system_generated/swarm/plan.json` và chỉnh tên chủ đề.
2. **Đọc brief mẫu & bắn theo từng Wave:**
   - Lấy đúng brief đầy đủ từng agent từ [swarm_roster_briefs.md](./references/swarm_roster_briefs.md).
   - **Wave 0** (`content-scout` — chỉ chạy khi chưa chốt loài vật/sản phẩm/góc kịch bản): xuất `research/content_brief.json`. Nếu `selection_policy: auto_pick` (`READY_FOR_BIO_RESEARCH`) thì nối thẳng sang Wave 1; nếu `propose_first` (`AWAITING_USER_CHOICE`) thì dừng trình bày Top 5 chờ người dùng chọn số `1..5`.
   - **Wave 1** (`bio-researcher` → `bio-fact-checker`): chỉ mở Wave 2 sau khi có **`VERIFIED_PASS`**.
   - **Wave 2** (`script-director` + `texture-artist`): chạy song song, chốt storyboard + `qa/texture_sheet.png`.
   - **Wave 3** (`asset-modeler` → `physics-animator` → `lighting-camera-td`) nối tiếp trên file `.blend`, **trong khi `audio-sub-engineer` chạy song song 100%!**
   - **Wave 4** (`geometry-physics-auditor` + `visual-final-qa`): chạy kiểm tra 2 lớp độc lập.
3. **Vòng lặp Sửa Lỗi Về 0 (`Zero-Defect Loop`):**
   - Đọc quy tắc phân loại & điều hướng lỗi trong [zero_defect_qa_loop.md](./references/zero_defect_qa_loop.md).
   - Mọi lỗi **`P0` (BLOCKER)** hoặc **`P1` (MAJOR)** từ `geometry-physics-auditor` hoặc `visual-final-qa` **được trả thẳng về đúng chủ sở hữu trên bảng swarm** (ví dụ: `CLIP_WALL` → `physics-animator`, `BARE_UNTEXTURED` → `texture-artist`/`asset-modeler`, `CAM_JERK` → `lighting-camera-td`).
   - Sau khi sửa, render bù đúng đoạn bị lỗi (`--start-frame/--end-frame`), ghép lại MP4 và **chạy lại CẢ 2 auditor (`#9` & `#10`)**.
   - Chỉ dừng và bàn giao khi **CẢ HAI đều ký `PASS` (0 P0, 0 P1)**.

---

## Kiểm tra nhanh trên dòng lệnh

Chạy script kiểm toán vật lý/va chạm/texture/camera cho mọi file `.blend`:
```bash
blender --background production/blender/scene.blend --python ./scripts/audit_3d_scene.py -- --frames 1,30,100,200 --enclosure-bounds="-0.16,0.16,-0.11,0.11,0.0,0.22" --interior-collections "InteriorProps,Animals" --support-collections "Table,Soil,Terrain" --ignore-collections "Glass,FX,Backdrop" --out qa/3d_audit.json
```
Exit code `0` = **`PASS` (0 lỗi P0)** · Exit code `2` = **`FAIL` (in bảng lỗi kèm đúng tên agent phải sửa)**.

---

## Danh mục tài nguyên trong Skill

| Thư mục | Tệp | Chức năng |
| :--- | :--- | :--- |
| `references/` | [quick_launch_prompts.md](./references/quick_launch_prompts.md) | Bộ prompt copy 1 chạm (swarm 10–11 agent, tự tìm đề tài/sản phẩm, solo, 3 ví dụ loài, sửa bù) |
| `references/` | [swarm_roster_briefs.md](./references/swarm_roster_briefs.md) | 11 brief độc lập copy-ready cho từng agent (Wave 0–4) trong `/swarm` |
| `references/` | [cinematic_one_shot_camera.md](./references/cinematic_one_shot_camera.md) | Ngữ pháp quay phim 6-video Sil 3D: bàn hợp nhất, spline liên tục `8–20s`, cắt có động cơ, hero fill `35–55%`, `mad_p90` & 5 đồ họa 2D |
| `references/` | [physics_textures_camera_standards.md](./references/physics_textures_camera_standards.md) | Tiêu chuẩn cứng về vật lý, texture 100%, ánh sáng, zoom/motion camera |
| `references/` | [zero_defect_qa_loop.md](./references/zero_defect_qa_loop.md) | Ma trận mã lỗi `P0/P1/P2`, định tuyến sửa và quy trình tái kiểm |
| `scripts/` | [physics_grounding.py](./scripts/physics_grounding.py) | Snap mặt đất raycast, tách va chạm `BVHTree`, Rigid Body settle, clamp bounds, `animate_camera_spline_path` & camera Bezier |
| `scripts/` | [audit_3d_scene.py](./scripts/audit_3d_scene.py) | Trình kiểm toán `.blend` tự động phát hiện mọi lỗi vật lý/texture/ánh sáng/camera |
| `resources/` | [swarm_plan.template.json](./resources/swarm_plan.template.json) | Mẫu `plan.json` hiển thị trên Overview UI của `/swarm` |

---

## Prompt gọi `/swarm` 10 Agent (copy 1 chạm)

```text
/swarm Dùng cả 2 skill `sil3d-animal-video` và `sil3d-swarm-studio` để làm video 3D NPR phong cách Sil 3D:
- Loài vật & chủ đề: [VD: Đừng nuôi cá Betta trong bình thủy tinh tròn]
- Thời lượng: [Tự nhiên theo câu chuyện ~90–150s (đo TTS thật, KHÔNG ép 90s) / 15s-45s chỉ làm teaser]
- Giọng đọc & ngôn ngữ: Tiếng Việt (vi-VN-NamMinhNeural)
- Watermark kênh: [@TenKenhCuaBan]

Yêu cầu cứng:
1. Chia đủ 10 agent chuyên trách theo 4 Wave trong `sil3d-swarm-studio` (không gom việc, không tiết kiệm).
2. Chặn cứng cổng khoa học: `bio-researcher` -> `bio-fact-checker` phải đạt `VERIFIED_PASS` trước khi viết kịch bản.
3. Chạy đủ `texture-artist` (100% bề mặt có texture), `physics-animator` (snap/settle/BVHTree/clamp không xuyên tường, không khối xuyên khối, không lơ lửng), và `lighting-camera-td` (Standard, nắng nhất quán, Bezier zoom/dolly mượt).
4. Lặp vòng sửa lỗi với `geometry-physics-auditor` (`audit_3d_scene.py`) và `visual-final-qa` (`final_ab_comparison.png` + `motion_strips.png`) cho đến khi CẢ HAI báo `PASS` với 0 lỗi P0 và 0 lỗi P1.
```

## Prompt gọi `/swarm` Tự Động 100% (11 Agent: Tự tìm con vật / sản phẩm + Tự nghĩ kịch bản)

```text
/swarm Dùng cả 2 skill `sil3d-animal-video` và `sil3d-swarm-studio` ở chế độ tự động 11 agent (Wave 0–4):
- Chế độ tìm đề tài (`mode`): [animal_auto / product_angle / series_batch]
- Chính sách chọn (`selection_policy`): auto_pick
- Nhóm ưu tiên (tùy chọn): [tất cả 6 nhóm / thủy sinh / côn trùng / bò sát / thú nhỏ / chim / thú cưng lớn]
- Thời lượng: Tự nhiên theo câu chuyện (~90–150s, đo TTS thật, KHÔNG ép 90s)
- Giọng đọc & ngôn ngữ: Tiếng Việt (vi-VN-NamMinhNeural)
- Watermark kênh: [@TenKenhCuaBan]

Yêu cầu cứng:
1. Chạy Wave 0 `content-scout`: đọc `assets_library/used_topics.json` chống trùng, chấm điểm thang 100 (>= 75), lưu `research/content_brief.json` đúng `content_brief.schema.json`, tự chốt ứng viên #1 (`READY_FOR_BIO_RESEARCH`) và nối thẳng sang Wave 1.
2. Tuyệt đối KHÔNG bỏ qua cổng khoa học: `bio-researcher` -> `bio-fact-checker` kiểm chứng cả thông số sinh học lẫn sản phẩm sai/đúng, phải đạt `VERIFIED_PASS` trước khi viết kịch bản.
3. Chạy đủ Wave 2–4 (10 agent sản xuất & kiểm toán) cho đến khi `geometry-physics-auditor` và `visual-final-qa` đều báo `PASS` (0 P0, 0 P1).
```
