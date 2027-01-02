---
name: sil3d-animal-video
description: >-
  End-to-end production pipeline for Sil 3D-style vertical (9:16) 3D NPR cel-shaded educational short videos about ANY animal or pet. Step 1 ALWAYS reverse-engineers the reference/viral video using `rea-video` (https://github.com/JuneYaooo/rea-video) to lock `research/reference_video_dna.md` BEFORE autonomous topic/animal/pet-product discovery (`content-scout`), mandatory two-subagent biology research and independent fact-check gate (`VERIFIED_PASS`), reusable 3D assets (procedural Blender 5.3+ or cleaned Tripo3D/Meshy GLB), viral scripts, voiceover/SFX/BGM, karaoke subtitles (SRT, ASS, burned-in Pillow), and final MP4 QA. Use whenever the user asks to analyze a viral reference video and remake/adapt it, auto-find viral animal/pet-product ideas or scripts, create a Sil 3D-style animal video, verify animal husbandry facts, build reusable 3D NPR assets, or generate scene prompts.
---

# Sil 3D Animal Video Factory (`sil3d-animal-video`)

Quy trình khép kín để sản xuất video giáo dục 3D NPR cel-shaded dọc (`1080×1920`, `30 fps`, phong cách viền mực mảnh `#140703` như kênh **Sil 3D**) cho **MỌI loài vật** — từ côn trùng/giáp xác, cá/thủy sinh, bò sát/lưỡng cư, thú nhỏ, chim cảnh đến diorama thú cưng lớn & động vật hoang dã.

## Kiến trúc tổng thể (9 Phase — Bước 1 bắt buộc phân tích video mẫu trước)

```text
Phase 0: Intake & Preflight
   ↓
Phase 0.1 [BƯỚC 1 — BẮT BUỘC]: [SUBAGENT 0A] video-analyst (rea-video: https://github.com/JuneYaooo/rea-video)
                                → research/reference_video_dna.md
   ↓
Phase 0.5 [BƯỚC 2]: [SUBAGENT 0B] content-scout — Tự tìm loài vật, sản phẩm & dàn ý kịch bản (khi chưa chốt đề tài)
   ↓
Phase 1   [BƯỚC 3]: [SUBAGENT 1] bio-researcher → [SUBAGENT 2] bio-fact-checker  ⛔ GATE: VERIFIED_PASS
   ↓
Phase 2: Script 5 Hồi + Storyboard 3 Sân Khấu → Re-check sinh học nhanh
   ↓
Phase 3: Shared Asset Library + 3D Asset Factory (bpy / GLB toonify) → Lookdev Gate
   ↓
Phase 4: Animation & Render (1080×1920 PNG, hỗ trợ render bù từng shot)
   ↓
Phase 5: VO + SFX + 4-Pillar "Ding!" + Lo-Fi BGM + Subs (.srt/.ass/burned-in) + MP4
   ↓
Phase 6: [INDEPENDENT] qa-verifier (ffprobe, motion, visual A/B, anti-clipping, SHA-256)
```

> **Nguyên tắc vàng:** **Không bao giờ** viết kịch bản hay dựng 3D khi chưa có `species_profile.json` được subagent kiểm chứng độc lập ký **`VERIFIED_PASS`**. Một lỗi sai nhiệt độ/độ ẩm/thức ăn/bể nuôi có thể gây hại thật cho vật nuôi của người xem.

---

## Các Phase thực thi

### Phase 0 — Tiếp nhận & kiểm tra môi trường
Thu thập (hoặc đọc từ bản sao của [channel_config.template.json](./resources/channel_config.template.json)):
1. **Loài vật & chủ đề góc nhìn** (ví dụ: *Cá Betta trong bình tròn*, *Hamster dùng mùn cưa thông*, *Tắc kè hoa thiếu UVB*). Nếu người dùng **để trống** hoặc yêu cầu *tự tìm con vật / sản phẩm / kịch bản hot*, tự động chuyển sang **Phase 0.5 (`content-scout`)** trước khi nghiên cứu sinh học.
2. **Thời lượng mục tiêu (`Natural Story-Driven Duration Law`):** **KHÔNG BAO GIỜ ép thời lượng vào một con số cứng kiểu `90 s`!** Hãy đo thời lượng đọc tự nhiên của TTS (`max_atempo <= 1.02`, không tua nhanh!) cộng đủ khoảng thở cho thao tác tay vật lý và biến đổi hiện trường (khung tự nhiên điển hình của Sil 3D là **`~90–150 s`**, ví dụ `vid_02` = `121.3 s`, `vid_01` = `91.7 s`, `vid_06` = `148.9 s`). Chế độ **`15s` / `45s` CHỈ dùng cho teaser/rút gọn**!
3. **Ngôn ngữ & giọng đọc (`Uniform Voice Speed & Calm Outro Law`):** Mặc định Tiếng Việt (`vi-VN-NamMinhNeural`), **Audio-First**: LUÔN tổng hợp/đo `edge-tts` ở **MỘT mức `rate` đồng đều duy nhất** cho toàn bộ các beat (VD `+6%` đến `+12%` cố định từ Beat 1 tới Beat kết) TRƯỚC khi khóa `start_s / end_s` và tổng số frame! **Ngưỡng cứng:** `max_tts_rate_pct <= +14%`, `rate_spread_pct = max - min <= 4%` (ưu tiên `0%`), `max_atempo <= 1.03`, và **`outro_rate_pct <= median_rate_pct` & `outro_atempo <= 1.00`** (beat kết tuyệt đối không tăng tốc; kể gọn trầm lắng kiểu *"ồ..."* thu về — dài quá thì rút chữ tự nhiên hoặc thêm `+1–2` ô nhịp `+2.5–5.0 s`, **CẤM** dùng `native_rate_map` đẩy `+30%..+100%` để giấu `atempo`!).
4. **Nhóm môi trường sống (1 trong 6):** xem [habitat_blueprints.md](./references/habitat_blueprints.md).
5. **Chế độ sản xuất:**
   - **Route A — True 3D Blender NPR** (chuẩn 95–100%, miễn phí).
   - **Route B — Hybrid AI 3D + Blender** (Tripo3D/Meshy/Hunyuan3D `.glb` → làm sạch & áp toon shader bằng [import_clean_glb.py](./scripts/import_clean_glb.py)).
   - **Route C — Pure AI Keyframe / I2V** (nhảy thẳng sang [ai_prompt_templates.md](./references/ai_prompt_templates.md) sau Phase 2).
6. Kiểm tra công cụ sẵn có: `Blender 5.3+` (`BLENDER_EEVEE`), `Python` (`edge_tts`, `PIL`, `cv2`, `numpy`, `scipy`, `faster_whisper`), `ffmpeg`/`ffprobe`, font hỗ trợ tiếng Việt (`BeVietnamPro-ExtraBold.ttf` hoặc tương đương).

### Phase 0.1 — Bước 1 Bắt Buộc: Phân tích video mẫu bằng `rea-video`
- **Repo công cụ:** https://github.com/JuneYaooo/rea-video
- Đọc toàn bộ [video_analysis_protocol.md](./references/video_analysis_protocol.md) trước khi chạy:
1. **Luôn chạy TRƯỚC tiên** khi có video mẫu / video viral tham chiếu, mở format mới hoặc muốn nâng cấp nhịp dựng/góc máy. (Chỉ được tái sử dụng khi làm tập tiếp theo trong cùng series đã khóa sẵn `research/reference_video_dna.md`.)
2. Chạy `rea-video survey` → `rea-video decompose --lang vi` → `rea-video summary` → xem ảnh/nghe stems → `rea-video review` → `rea-video apply-review`.
3. Đúc kết **`research/reference_video_dna.md`** đủ 7 mục (công thức viral, hook `3s` & loop bridge, nhịp cắt, góc máy & thao tác tay, lớp phủ 2D & bảng màu, phân tích âm thanh/giọng/BGM/SFX, điểm giữ & điểm nâng cấp) để truyền cho `content-scout`, `script-director`, `lighting-camera-td`, `audio-sub-engineer` và `visual-final-qa`.

### Phase 0.5 — Bước 2: Tự tìm đề tài, loài vật, sản phẩm & dàn ý kịch bản (`content-scout`)
Đọc toàn bộ [content_discovery_protocol.md](./references/content_discovery_protocol.md) trước khi chạy (chỉ bỏ qua khi người dùng đã chốt sẵn loài vật + chủ đề cụ thể):
1. Quét xu hướng bằng `search_web` theo 1 trong 3 chế độ (`mode`):
   - **`animal_auto`**: tự tìm loài vật có sai lầm nuôi phổ biến và dễ dựng 3D NPR (phủ 6 nhóm môi trường sống).
   - **`product_angle`**: tự tìm sản phẩm/phụ kiện/thức ăn thú cưng bán chạy hoặc hay bị mua nhầm (`sản phẩm sai → biến cố → giải mã sinh học → tay vật lý đổi sản phẩm đúng`, trung thực khoa học 100%).
   - **`series_batch`**: lập lịch `5–10` đề tài/sản phẩm liên tiếp không trùng lặp.
2. Đọc lịch sử **`assets_library/used_topics.json`** để loại trùng và chấm điểm theo ma trận **100 điểm** (ngưỡng `>= 75`).
3. Xuất **`research/content_brief.json`** theo [content_brief.schema.json](./resources/content_brief.schema.json):
   - **`auto_pick`** (mặc định khi chạy tự động): chốt ứng viên #1 điểm cao nhất (`handoff_status: "READY_FOR_BIO_RESEARCH"`), cập nhật `used_topics.json` và chuyển thẳng sang **Phase 1**.
   - **`propose_first`** (khi người dùng muốn duyệt trước): in bảng Top 5 ứng viên (`handoff_status: "AWAITING_USER_CHOICE"`) và chờ người dùng chọn số `1..5` rồi mới chạy **Phase 1**.
4. **Ranh giới cứng:** `content-scout` chỉ đề xuất dàn ý & giả thuyết — **không bao giờ** thay thế cổng kiểm chứng **`bio-researcher` → `bio-fact-checker` (`VERIFIED_PASS`)**.

### Phase 1 — Nghiên cứu sinh học & Kiểm chứng chéo độc lập (BẮT BUỘC)
Đọc toàn bộ [biology_research_protocol.md](./references/biology_research_protocol.md) trước khi gọi subagent:
1. Gọi subagent **`bio-researcher`** (có công cụ `search_web`):
   - Nghiên cứu phân loại học, cấu tạo giải phẫu/hô hấp cho sân khấu đĩa sứ trắng, ngưỡng thông số sống (`temp`, `humidity`, `pH`, `UVB`, kích thước tối thiểu), thức ăn tự nhiên vs lầm tưởng độc hại, 5 sai lầm chí mạng, 4 trụ cột chăm sóc, sự thật sinh sản/đếm số kích thích bình luận.
   - Ghi ra `research/species_profile.json` đúng chuẩn [species_profile.schema.json](./resources/species_profile.schema.json), **mỗi thông số định lượng có ≥ 2 nguồn độc lập uy tín**.
2. Gọi subagent **`bio-fact-checker`** (phải là subagent **riêng biệt**, không dùng lại `bio-researcher`):
   - Đối chiếu độc lập từng con số, từng lời khuyên với **Ma trận cờ đỏ phúc lợi động vật** (6 nhóm loài) trong [biology_research_protocol.md](./references/biology_research_protocol.md).
   - Ghi báo cáo `research/fact_check_report.md` và cập nhật `fact_check_status`:
     - **`VERIFIED_PASS`**: được phép sang Phase 2.
     - **`NEEDS_CORRECTION`**: sửa lỗi và kiểm lại cho đến khi sạch 100%.
     - **`BLOCKED_UNSAFE`**: dừng lại, không sản xuất thông tin nguy hại.

### Phase 2 — Viết kịch bản 5 hồi & Storyboard 3 sân khấu
Đọc [script_formula.md](./references/script_formula.md):
1. Dựa **duy nhất** vào `research/species_profile.json` đã `VERIFIED_PASS`, thiết kế:
   - `production/script.md`: lời thoại sạch, nhịp 5 hồi, 3 sân khấu lặp lại (Tự nhiên / Chuồng-hộp trên bàn gỗ / Đĩa sứ trắng giải phẫu), 4 trụ cột đánh số có tiếng chuông `"ding!"`, cú twist nhận thức, số liệu kích thích bình luận, và cầu nối loop `"thế nên..."`.
   - `production/storyboard.json`: tuân thủ [storyboard.schema.json](./resources/storyboard.schema.json), khóa chặt bảng màu từ [sil3d_palette.json](./resources/sil3d_palette.json).
2. Thực hiện **kiểm tra nhanh vòng 2** (`bio-fact-checker` rà lại câu thoại cuối) để chắc chắn việc rút gọn câu chữ không làm biến dạng thông số khoa học.

### Phase 3 — Kho tài nguyên dùng chung & Nhà máy Model 3D
Đọc [habitat_blueprints.md](./references/habitat_blueprints.md) và [blender_npr_pipeline.md](./references/blender_npr_pipeline.md):
1. Kiểm tra `assets_library/catalog.json` trước để **tái sử dụng** phòng/bàn gỗ mật ong/tường kem/cửa sổ vườn/đĩa sứ trắng/sổ tay/bàn tay/vỏ hộp-bể đã dựng.
2. Tạo model con vật chính:
   - **Hình khối đơn giản / phân đốt** (isopod, cá nhỏ, ếch, kiến, sâu, ốc): dựng procedural `bpy`.
   - **Cơ thể phức tạp / lông / cánh** (hamster, mèo, chim, kỳ nhông, tắc kè): sinh `.glb` từ Tripo3D/Meshy/Hunyuan3D theo prompt trong [ai_prompt_templates.md](./references/ai_prompt_templates.md), sau đó chạy:
     ```bash
     blender --background --python ./scripts/import_clean_glb.py -- --input raw.glb --output assets_library/animals/hero.blend --target-size 0.12 --decimate 0.35 --mid-hex "#615F60" --shadow-hex "#3B393A" --asset-name hero_animal
     ```
3. Áp lõi NPR dùng chung từ [npr_core.py](./scripts/npr_core.py):
   - `BLENDER_EEVEE`, `View Transform = Standard` (tuyệt đối không để `AgX`).
   - `Diffuse BSDF → Shader to RGB → ColorRamp` (2–3 bậc phẳng).
   - Freestyle `3.0 px` màu `#140703` (tách kính/mặt nước vào collection `Glass` để không bị rối nét đen).
   - Gọi `clamp_mesh_to_bounds(...)` cho mọi prop hữu cơ/rêu/nền để chặn cứng lỗi **xuyên kính/xuyên khung**.
4. **Cổng Lookdev bắt buộc:** Render 4 keyframe đại diện (`1080×1920`), ghép ảnh so sánh `qa/lookdev_compare.png`, mở kiểm bằng `read_file`. Sửa màu, độ dày viền, ánh sáng và bố cục trước khi render hàng loạt.

### Phase 4 — Animation & Render
- Render toàn bộ dãy khung `1080×1920` PNG `30 fps` vào `production/renders/frames/frame_0001.png .. frame_NNNN.png`.
- Luôn hỗ trợ cờ `--start-frame` và `--end-frame` để nếu QA phát hiện lỗi 1 cảnh chỉ cần render bù đúng cảnh đó.

### Phase 5 — Giọng đọc, SFX/BGM, Phụ đề (`.srt`/`.ass`/Burned-in) & Đóng gói MP4
1. Tổng hợp âm thanh & xuất toàn bộ định dạng phụ đề bằng [build_vo_and_subs.py](./scripts/build_vo_and_subs.py):
   ```bash
   python ./scripts/build_vo_and_subs.py --storyboard production/storyboard.json --out-dir production/audio --voice vi-VN-NamMinhNeural --rate "+4%" --bgm-db -19 --target-lufs -14.0
   ```
   - Tự động retry khi `edge-tts` gặp lỗi WS `1006`; hỗ trợ `--external-vo` (align bằng `faster-whisper` giải mã qua `wave -> numpy float32`).
   - Xuất đồng thời: `master_audio.wav` (`-14.0 LUFS`, `≤ -1.0 dBTP`), `timings.json`, **`subtitles.srt`**, và **`subtitles.ass`**.
2. Kiểm tra font/dấu tiếng Việt trước khi render video:
   ```bash
   python ./scripts/compose_sil3d_video.py --storyboard production/storyboard.json --timings production/audio/timings.json --font production/fonts/BeVietnamPro-ExtraBold.ttf --preview-typo production/post/typo_preview.png
   ```
3. Ghép khung hình, burn-in pill kem (`#FEF2CF`, `Y=12.2%`) + phụ đề karaoke (`#FFFBFA`/`#FBDA70`, `Y=74.0%`, viền `7 px #100909`) và xuất MP4 H.264 High `yuv420p` `+faststart` + AAC `48 kHz`:
   ```bash
   python ./scripts/compose_sil3d_video.py --storyboard production/storyboard.json --timings production/audio/timings.json --frames-dir production/renders/frames --audio production/audio/master_audio.wav --font production/fonts/BeVietnamPro-ExtraBold.ttf --output output/final_sil3d.mp4
   ```

### Phase 6 — Kiểm định độc lập (QA Gate) & Vòng sửa
1. Kiểm tra kỹ thuật bằng `ffprobe` (`1080×1920`, `30 fps`, đúng duration/frames, `h264+aac`, `+faststart`), `blackdetect`, `freezedetect`, `ebur128` (`-14.0 ± 0.5 LUFS`, TP `≤ -1.0 dBTP`), và motion pixel delta từng cảnh.
2. Trích ít nhất `8` frame phủ đủ mọi shot, kiểm tra trực quan qua `read_file`:
   - Màu ấm cel-shaded & viền `#140703` đồng đều.
   - Zero clipping qua thành kính/khung/lồng/bể.
   - Dấu tiếng Việt sắc nét, không tofu, pill không che lỗ thông hơi hay mặt/đặc điểm con vật.
   - Thông tin sinh học trong phụ đề & pill khớp 100% `species_profile.json`.
   - **Cổng chặn `P0 VISUAL_CLAIM_MISMATCH` & `P0 ARROW_TARGET_MISS`:** Mọi chi tiết giải phẫu hoặc đặc điểm vật lý có đếm số/gọi tên trong lời thoại (VD: `"5 mắt"`, `"6 chân"`, `"1 tai giữa ngực"`, `"móc chắc"`) **BẮT BUỘC** được điêu khắc rõ hình khối, tương phản cao, không bị râu/lá/đạo cụ hay overlay che khuất, cận cảnh macro **≥ 50% chiều rộng khung hình**, chỉ dùng đường dẫn + nhãn ngoài viền — và **MỌI mũi tên 2D PHẢI được đo tọa độ pixel trực tiếp trên PNG đã render thật** để đầu mũi tên chạm đúng bộ phận mục tiêu (VD: móng chân sau bám lưới, viền mắt đơn vàng, mặt đồng hồ, hàm dế cắn — tuyệt đối cấm chỉ vào ô lưới trống hay khoảng không!).
   - **Cổng chặn `P0 VOICE_RATE_DRIFT` / `OUTRO_SPEEDUP`:** Kiểm tra `audio_qc_report.json` (`min_tts_rate_pct`, `max_tts_rate_pct <= +14%`, `rate_spread_pct <= 4%`, `max_atempo <= 1.03`, `outro_rate_pct <= median_rate_pct`, `outro_atempo <= 1.00`) bằng `validate_uniform_tts_rates()` trong [build_vo_and_subs.py](./scripts/build_vo_and_subs.py) **kết hợp nghe trực tiếp bằng tai ở Gate C** — bất kỳ đoạn cuối nào đọc gấp/tua nhanh đều bị chặn `P0`!
   - **Cổng chặn `P0 LAZY_POP_SWAP` (Luật Thao Tác Tay Vật Lý Trước Ống Kính — `Physical In-Camera Hand/Prop Swap Law`):** Mọi thao tác thay nắp, đổi hộp, đặt/nhấc bát nước, trượt vách ngăn, thò nhíp gắp mồi **BẮT BUỘC** được diễn hoạt vật lý trọn vẹn trong 3D (**`tiếp cận → nắm → nhấc lên → mang ra → đưa mới vào → hạ xuống → nảy nhẹ ổn định`**), và **camera giữ NGUYÊN trên cảnh đổi đồ** — **CẤM tuyệt đối trò cắt/nhảy biến hình `pop-swap` 1 frame!**
   - **Cổng chặn `P0 ACTION_PROOF_MISSING` & Luật Kể Chuyện Có Cò Kích Hoạt (`Earned Reason-Before-Fact & Conversational Storytelling Law`):** **CẤM** nhồi mục *"Bật mí / Fun Fact"* rời rạc và **CẤM** lặp cụm giáo điều máy móc kiểu *"Đó là..."*! Mọi kiến thức sinh học **PHẢI được kích hoạt bởi một sự kiện/tình huống nhìn thấy ngay trên màn hình trước đó**, nối bằng văn phong kể chuyện đời thường như `vid_02` (*"Thế là bạn..."*, *"Hôm sau..."*, *"Thật ra..."*, *"Vậy mà hồi đầu..."*). Mọi quy trình cốt lõi (lột xác chui vỏ 3D, đa dạng mồi sống + `gut-load`, uống giọt sương, dế đói cắn bọ ngựa mềm, móng kẹt lưới thép, dơi săn siêu âm `✗` vs `✓`) **PHẢI** diễn hoạt từng bước trong 3D. Xem ma trận lỗi tại [zero_defect_qa_loop.md](../sil3d-swarm-studio/references/zero_defect_qa_loop.md).
3. Lưu `qa/manifest_sha256.txt` (SHA-256 + byte size + số dòng). Nếu có lỗi, sửa đúng shot bằng `--start-frame/--end-frame`, ghép lại MP4 và kiểm định lại đến khi **`PASS`**.

---

## Định tuyến nhanh sang quy trình AI / Hybrid & Swarm 10 Agent
- Nếu người dùng chỉ muốn **sinh ảnh keyframe + video AI (Midjourney / FLUX / Kling / Seedance / Veo 3.1)** mà chưa dựng Blender, vẫn bắt buộc chạy **Phase 1 (nghiên cứu & kiểm chứng)** + **Phase 2 (kịch bản)**, sau đó nhảy sang [ai_prompt_templates.md](./references/ai_prompt_templates.md) để điền biến loài vật vào bộ template có sẵn.
- Khi người dùng gọi **`/swarm`** (muốn chia đều tối đa cho các agent độc lập, cấm xuyên tường/xuyên khối/thiếu texture/camera giật), **đọc và kích hoạt ngay skill [sil3d-swarm-studio](../sil3d-swarm-studio/SKILL.md)** để điều phối **10 agent chuyên trách** và vòng lặp kiểm toán 3D `BVHTree` (`audit_3d_scene.py`) tới **0 lỗi `P0`/`P1`**.

---

## Danh mục tài nguyên trong Skill

| Thư mục | Tệp | Chức năng |
| :--- | :--- | :--- |
| `references/` | [video_analysis_protocol.md](./references/video_analysis_protocol.md) | **Bước 1 bắt buộc:** phân tích ngược video mẫu bằng `rea-video` (https://github.com/JuneYaooo/rea-video) → `research/reference_video_dna.md` |
| `references/` | [content_discovery_protocol.md](./references/content_discovery_protocol.md) | Giao thức Phase 0.5 / Wave 0B `content-scout`: tự tìm loài vật, sản phẩm, ma trận 100 điểm & chống trùng |
| `references/` | [biology_research_protocol.md](./references/biology_research_protocol.md) | Giao thức 2 subagent `bio-researcher` & `bio-fact-checker` + cờ đỏ 6 nhóm loài |
| `references/` | [script_formula.md](./references/script_formula.md) | Công thức 5 hồi, định mức `15s/45s/90s`, meta-prompt & 3 ví dụ đa loài |
| `references/` | [habitat_blueprints.md](./references/habitat_blueprints.md) | Bản thiết kế 3D cho 6 nhóm môi trường sống & cấu trúc kho tài nguyên chung |
| `references/` | [blender_npr_pipeline.md](./references/blender_npr_pipeline.md) | Luật API Blender 5.3+, chọn `bpy` vs `.glb`, rig, anti-clipping, lookdev |
| `references/` | [ai_prompt_templates.md](./references/ai_prompt_templates.md) | Prompt tham số hóa cho Keyframe, I2V Video & Text-to-3D Mesh |
| `scripts/` | [npr_core.py](./scripts/npr_core.py) | Module Blender 5.3+: cel shader, Freestyle, GPv3 Line Art, clamp bounds |
| `scripts/` | [import_clean_glb.py](./scripts/import_clean_glb.py) | Nhập/làm sạch `.glb` AI, chuẩn hóa kích thước, decimate, toonify |
| `scripts/` | [build_vo_and_subs.py](./scripts/build_vo_and_subs.py) | Edge-TTS / Whisper align + BGM + 4-pillar ding + `.srt`/`.ass`/`timings.json` |
| `scripts/` | [compose_sil3d_video.py](./scripts/compose_sil3d_video.py) | Burn-in pill kem + phụ đề karaoke tiếng Việt + encode MP4 chuẩn |
| `resources/` | [sil3d_palette.json](./resources/sil3d_palette.json) | Bảng 34 mã màu hex đo trực tiếp từ Sil 3D |
| `resources/` | [content_brief.schema.json](./resources/content_brief.schema.json) | JSON Schema kết quả tự tìm đề tài/sản phẩm/dàn ý kịch bản (`research/content_brief.json`) |
| `resources/` | [species_profile.schema.json](./resources/species_profile.schema.json) | JSON Schema hồ sơ sinh học & kiểm chứng |
| `resources/` | [storyboard.schema.json](./resources/storyboard.schema.json) | JSON Schema kịch bản máy đọc cho Blender & Audio/Post |
| `resources/` | [channel_config.template.json](./resources/channel_config.template.json) | Mẫu cấu hình kênh (watermark, giọng, font, đường dẫn kho asset) |

---

## Prompt gọi nhanh (copy 1 chạm)

Xem thêm đủ biến thể (solo, `/swarm` 10–11 agent, tự tìm đề tài/sản phẩm, 3 ví dụ loài, sửa bù) tại [quick_launch_prompts.md](../sil3d-swarm-studio/references/quick_launch_prompts.md).

```text
Dùng skill `sil3d-animal-video` làm một video giáo dục 3D NPR phong cách Sil 3D:
- Loài vật & góc nhìn: [VD: Đừng nuôi cá Betta trong bình thủy tinh tròn]
- Thời lượng: [Tự nhiên theo câu chuyện ~90–150s (đo TTS thật, KHÔNG ép 90s) / 15s-45s chỉ làm teaser]
- Ngôn ngữ & giọng: Tiếng Việt (vi-VN-NamMinhNeural)
- Chế độ sản xuất: [True 3D Blender NPR / Hybrid Tripo3D + Blender / AI Keyframe + I2V]
- Watermark kênh: [@TenKenhCuaBan]

Yêu cầu bắt buộc:
1. Chạy đủ 2 subagent độc lập `bio-researcher` -> `bio-fact-checker` và dừng chờ `VERIFIED_PASS` trước khi viết kịch bản.
2. Lưu `species_profile.json`, `fact_check_report.md`, `script.md`, `storyboard.json`, tài nguyên 3D, `master_audio.wav`, `subtitles.srt`, `subtitles.ass`, video MP4 cuối và báo cáo QA có SHA-256.
```

### Full quy trình từ Bước 1 (Phân tích video mẫu bằng `rea-video` trước → Làm video)

```text
Dùng skill `sil3d-animal-video` chạy đủ quy trình từ Bước 1:
- Video mẫu / viral cần phân tích trước: [đường dẫn ref.mp4 hoặc link video]
- Repo phân tích video: https://github.com/JuneYaooo/rea-video
- Loài vật / sản phẩm: [tự tìm bằng content-scout (animal_auto / product_angle) HOẶC ghi rõ đề tài]
- Chính sách chọn đề tài: [auto_pick / propose_first]
- Thời lượng: Tự nhiên theo câu chuyện (~90–150s, đo TTS thật, KHÔNG ép 90s)
- Watermark kênh: [@TenKenhCuaBan]

Thứ tự bắt buộc:
1. Chạy Phase 0.1 (`video-analyst` dùng `rea-video`) phân tích toàn bộ video mẫu và lưu `research/reference_video_dna.md` TRƯỚC khi làm bất kỳ bước nào khác.
2. Chạy Phase 0.5 (`content-scout`) bám theo `reference_video_dna.md` để chốt đề tài/sản phẩm (bỏ qua nếu đã ghi rõ đề tài).
3. Chạy Phase 1 (`bio-researcher` -> `bio-fact-checker`) đạt `VERIFIED_PASS` trước khi viết kịch bản và sản xuất video.
```

### Tự tìm con vật / sản phẩm & tự nghĩ kịch bản (Phase 0.5)

```text
Dùng skill `sil3d-animal-video` ở chế độ tự tìm đề tài (`content-scout`):
- Chế độ: [animal_auto / product_angle / series_batch]
- Chính sách chọn: [auto_pick (chốt Top 1 và làm luôn) / propose_first (xuất Top 5 cho tôi chọn trước)]
- Nhóm ưu tiên (tùy chọn): [tất cả 6 nhóm / thủy sinh / côn trùng / bò sát / thú nhỏ / chim / thú cưng lớn]
- Thời lượng: Tự nhiên theo câu chuyện (~90–150s, KHÔNG ép 90s)
- Watermark kênh: [@TenKenhCuaBan]

Yêu cầu bắt buộc:
1. Kiểm tra `assets_library/used_topics.json` chống trùng, chấm điểm thang 100 (>= 75) và lưu `research/content_brief.json` đúng `content_brief.schema.json`.
2. Không bỏ qua cổng khoa học: sau khi chốt đề tài vẫn chạy đủ `bio-researcher` -> `bio-fact-checker` (`VERIFIED_PASS`) trước khi viết `script.md`.
```
