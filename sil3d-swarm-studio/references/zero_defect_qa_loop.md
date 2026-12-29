# Vòng Lặp Kiểm Định Không Lỗi (`Zero-Defect QA Loop`)

Bất kỳ khi nào `geometry-physics-auditor` (`#9`) hoặc `visual-final-qa` (`#10`) trả về **`ISSUES`**, Coordinator thực hiện vòng lặp sửa lỗi đích danh theo bảng này **cho đến khi CẢ HAI báo `PASS` (0 lỗi `P0` và 0 lỗi `P1`)**.

---

## 1. Phân loại mức độ nghiêm trọng

| Mức | Định nghĩa | Quy tắc chặn |
| :-: | :--- | :--- |
| **`P0` (BLOCKER)** | Xuyên tường/kính, khối xuyên khối, vật bay lơ lửng/lún, thiếu material/texture/UV, sai `Standard` color management, mất đèn, camera xuyên tường, sai thông số sinh học, **`VOICE_RATE_DRIFT` / `OUTRO_SPEEDUP`** (dùng `native_rate_map` đẩy tốc độ giọng ở các beat sau/kết, hoặc vi phạm `max_tts_rate_pct <= +14%`, `rate_spread_pct <= 4%`, `max_atempo <= 1.03`, `outro_rate_pct <= median_rate_pct`, `outro_atempo <= 1.00`, hoặc nghe bằng tai thấy beat cuối bị tua nhanh!), **`LAZY_POP_SWAP`** (đổi nắp/hộp/bát nước/vách ngăn/đạo cụ bằng cách nhảy biến hình 1 frame thay vì diễn hoạt bàn tay vật lý `nhấc lên → mang ra → đặt vào` ngay trước ống kính!), **`VISUAL_CLAIM_MISMATCH`** (nói có chi tiết đếm số/gọi tên nhưng hình không rõ/bị che/quá nhỏ `<50%` width hoặc bị overlay đè lên), **`ARROW_TARGET_MISS`** (mũi tên 2D không được đo pixel trên PNG thật nên chỉ vào ô lưới trống/khoảng không thay vì đúng bộ phận đích!), **`ACTION_PROOF_MISSING`** (giảng giải pháp trước khi cho thấy hệ quả sai lầm, nhồi fun-fact không có sự kiện kích hoạt, hoặc thiếu cảnh hoạt động/quy trình 3D thực + Counterfactual `✗` vs `✓`), khung đen/đứng hình, mất audio | **Chặn cứng 100% — bắt buộc sửa ngay** |
| **`P1` (MAJOR)** | Camera giật (`CAM_JERK`), zoom quá nhanh gây chóng mặt, bóng đổ đổi hướng đột ngột giữa 2 cut, pill che lỗ thông hơi/nhân vật, dấu tiếng Việt lỗi/tofu, lệch sync thoại >0.15 s | **Bắt buộc sửa trước khi bàn giao** |
| **`P2` (MINOR)** | Gợi ý làm đẹp thêm (hạt bụi, chi tiết vi mô xa nền) | Ghi vào mục cải tiến nếu cần, không chặn xuất bản |

---

## 2. Bảng định tuyến mã lỗi tự động → Đúng Agent sửa

| Mã lỗi (`audit_3d_scene.py` / QA) | Mức | Agent chịu trách nhiệm sửa | Hành động khắc phục bắt buộc |
| :--- | :-: | :--- | :--- |
| `CLIP_WALL` | P0 | `physics-animator` | Gọi `clamp_object_inside_enclosure()` + thu nhỏ bán kính/dịch lưới vào trong ≥ 5 mm |
| `MESH_OVERLAP` | P0 | `physics-animator` | Chạy `separate_overlapping_objects()` hoặc `settle_props_rigidbody()` (lặp đến 0 overlap) |
| `FLOATING` / `SINKING` | P0 | `physics-animator` | Gọi `snap_object_to_surface()` xuống đúng mặt nền bằng raycast evaluated depsgraph |
| `NO_MATERIAL` | P0 | `asset-modeler` | Gán đúng material `npr_core.make_toon_material()` |
| `BARE_UNTEXTURED` | P0 | `texture-artist` → `asset-modeler` | Vẽ thêm texture PNG nét minh họa, unwrap UV và nối vào toon shader |
| `MISSING_IMAGE` | P0 | `texture-artist` / `asset-modeler` | Đóng gói lại đường dẫn texture tồn tại trên đĩa hoặc pack vào `.blend` |
| `MISSING_UV` | P0 | `asset-modeler` | Unwrap UV (`smart_project` / `box` / `planar`) sạch sẽ rồi apply transform |
| `BAD_COLOR_MGMT` | P0 | `lighting-camera-td` | Đặt `view_transform = 'Standard'`, `look = 'None'` |
| `NO_LIGHT` | P0 | `lighting-camera-td` | Thêm/bật `SUN` key light + ambient warm fill |
| `CAM_CLIP_WALL` | P0 | `lighting-camera-td` | Kéo camera ra ngoài tối thiểu 3–5 cm khỏi tường/kính/bàn |
| `CAM_LENS_OOB` | P1 | `lighting-camera-td` | Chỉnh `lens_mm` về khoảng `35–55 mm` |
| `CAM_JERK` | P1 | `lighting-camera-td` | Áp lại `animate_camera_spline_path()` / `animate_camera_smooth()` với đường cong Bezier `AUTO_CLAMPED` |
| `VOICE_RATE_DRIFT` / `OUTRO_SPEEDUP` | **P0** | `audio-sub-engineer` + `script-director` | **Audio-First:** khóa **1 mức `edge-tts rate` đồng đều duy nhất** (`max_tts_rate_pct <= +14%`, `rate_spread_pct <= 4%`, `max_atempo <= 1.03`, `outro_rate_pct <= median_rate_pct` & `outro_atempo <= 1.00`), ghi đủ 5 chỉ số vào `audio_qc_report.json` qua `validate_uniform_tts_rates()`. CẤM `native_rate_map` đẩy `+30%..+100%`! Nếu beat kết dài quá thì viết gọn trầm lắng (*"ồ..."*) hoặc thêm `+1–2` ô nhịp (`+2.5–5.0 s`), không bao giờ tua nhanh giọng! |
| `LAZY_POP_SWAP` | **P0** | `physics-animator` + `lighting-camera-td` | Diễn hoạt trọn vẹn thao tác bàn tay vật lý 3D (**`approach → grip → lift/slide → exit/enter → lower → settle/bounce`**) cho mọi lần đổi nắp/hộp/bát nước/vách ngăn/nhíp, và **giữ camera ngay trên cảnh đổi đồ** — cấm 100% trò nhảy biến hình `pop-swap` 1 frame! |
| `VISUAL_CLAIM_MISMATCH` / `ARROW_TARGET_MISS` | **P0** | `asset-modeler` + `texture-artist` + `lighting-camera-td` + `audio-sub-engineer` | Mọi chi tiết giải phẫu/vật lý có đếm số hoặc gọi tên (`"5 mắt"`, `"6 chân"`, `"1 tai giữa ngực"`, `"móc chắc"`) phải điêu khắc rõ hình khối, tương phản cao, **0** râu/đạo cụ/overlay che khuất, macro **`≥ 50%`** width (`65–75%` cận mặt), và **MỌI đầu mũi tên 2D (`to_xy`) PHẢI đo tọa độ pixel trực tiếp trên PNG đã render thật** để chạm đúng mục tiêu (móng bám lưới, viền mắt đơn, mặt đồng hồ, hàm dế — cấm chỉ vào lưới trống/khoảng không!). |
| `ACTION_PROOF_MISSING` | **P0** | `script-director` + `physics-animator` + `lighting-camera-td` | Bắt buộc **Luật Lý Do Trước Sự Thật (`Earned Reason-Before-Fact`)** & **Vòng Lặp Hệ Quả** — cấm giảng giải pháp trước khi quay hệ quả sai lầm, cấm nhồi *"Bật mí / Fun Fact"* rời rạc không có `fact_trigger`, cấm lặp *"Đó là..."* máy móc! Mọi quy trình (lột xác chui vỏ 3D, đa dạng mồi + `gut-load`, uống giọt sương, thiên địch/siêu năng lực) phải diễn hoạt 3D từng bước kèm Counterfactual (`✗` vs `✓`). |
| `PILL_OVERLAP` / `BROKEN_DIACRITIC` | P1 | `audio-sub-engineer` | Chỉnh `y_top_px`/kích thước pill hoặc đổi font tiếng Việt chuẩn |
| `AUDIO_SYNC_DRIFT` / `CLIPPING` | P1 | `audio-sub-engineer` | Cân lại `timings.json` / `loudnorm=I=-14:TP=-1.0` |
| `BIO_ERROR` | P0 | `bio-fact-checker` + `script-director` | Sửa đúng khoa học rồi cập nhật lại lời thoại/pill/caption |

> **Ghi chú Chuẩn V6 (`Natural Story-Driven Duration` `~90–150 s` + Law #4 Uniform Voice Speed):** Ngoài ma trận kỹ thuật trên, `visual-final-qa` kiểm tra thêm: (1) **`P0 VOICE_RATE_DRIFT / OUTRO_SPEEDUP` = 0** (kiểm cả `audio_qc_report.json` lẫn **nghe trực tiếp bằng tai toàn bộ `master_audio.wav`**, đặc biệt đoạn kết phải gọn trầm lắng thu về, không tăng tốc!), (2) thời lượng tự nhiên theo câu chuyện (`max_atempo <= 1.03`, không ép `90 s`), (3) **`P0 LAZY_POP_SWAP` = 0**, (4) **Earned Reason-Before-Fact**, (5) **`P0 ARROW_TARGET_MISS` = 0**, và (6) đủ **`4–5` biến đổi đa thông số + Hoạt ảnh quy trình thực 3D** đối chiếu [cinematic_one_shot_camera.md](./cinematic_one_shot_camera.md) và [script_formula.md](../../sil3d-animal-video/references/script_formula.md).

---

## 3. Quy trình 5 bước của mỗi vòng sửa (Surgical Re-render)

1. Coordinator đăng rõ danh sách mã lỗi kèm frame bị lỗi và tag `@<owning-agent>`.
2. Agent chủ sở hữu **chỉ sửa đúng module của mình** (không đụng file agent khác) và chạy kiểm chứng cục bộ trước khi báo xong.
3. `lighting-camera-td` **chỉ render bù đúng khoảng frame của shot bị sửa** (`--start-frame X --end-frame Y`) để tiết kiệm thời gian nhưng vẫn giữ nguyên 100% chất lượng.
4. `audio-sub-engineer` chạy lại `compose_sil3d_video.py` xuất đè `output/final_sil3d.mp4` (~15 s).
5. **CẢ `geometry-physics-auditor` LẪN `visual-final-qa`** chạy kiểm định lại từ đầu trên file `.blend` và MP4 mới. Lặp tiếp nếu còn bất kỳ lỗi `P0`/`P1` nào.
