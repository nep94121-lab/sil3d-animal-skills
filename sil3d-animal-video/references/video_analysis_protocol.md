# Giao Thức Bước 1 Bắt Buộc: Phân Tích Video Mẫu Bằng `rea-video`

- **Repo phân tích video chính thức:** https://github.com/JuneYaooo/rea-video (skill **`rea-video`**)
- **Vị trí trong quy trình:** **Phase 0.1** (`sil3d-animal-video`) / **Wave 0A** (`sil3d-swarm-studio`, agent **`video-analyst`**)

---

## 1. Nguyên tắc Bước 1 bắt buộc

Mọi dự án bắt đầu từ video mẫu / video viral tham chiếu — hoặc khi mở phong cách/format mới, muốn nâng cấp nhịp dựng, góc máy, hiệu ứng — **PHẢI chạy phân tích video bằng `rea-video` TRƯỚC TIÊN** để khóa hồ sơ **`research/reference_video_dna.md`**.

Thứ tự bắt buộc toàn hệ thống:

```text
Bước 1: video-analyst (rea-video — https://github.com/JuneYaooo/rea-video)
        → research/reference_video_dna.md
   ↓
Bước 2: content-scout (tự tìm con vật, sản phẩm & dàn ý kịch bản nếu chưa chốt)
        → research/content_brief.json
   ↓
Bước 3: bio-researcher → bio-fact-checker  ⛔ GATE: VERIFIED_PASS
        → research/species_profile.json + research/fact_check_report.md
   ↓
Bước 4: Kịch bản & Storyboard → Texture → 3D/Physics/Camera → Audio/Sub/MP4 → QA 2 lớp
```

> **Khi nào được phép tái sử dụng:** Nếu đang làm tập tiếp theo trong **cùng một series** đã có sẵn `research/reference_video_dna.md` đã khóa và không đổi format, có thể tái sử dụng tệp DNA đó thay vì chạy lại. Hễ có video mẫu mới hoặc cần nâng cấp nhịp/góc máy thì **bắt buộc chạy lại Bước 1**.

---

## 2. Cài đặt nhanh `rea-video` (1 lần duy nhất)

Cần **`ffmpeg`** và **Python `>= 3.10`**:

```bash
# Mac / Linux / môi trường có git + pip
pip install "rea-video[ocr] @ git+https://github.com/JuneYaooo/rea-video"
# Tùy chọn thêm nhận diện lời thoại tự động (không cần VLM ngoài):
pip install "rea-video[ocr,asr] @ git+https://github.com/JuneYaooo/rea-video"
rea-video --help
```

```powershell
# Windows (PowerShell)
winget install Gyan.FFmpeg
git clone https://github.com/JuneYaooo/rea-video
cd rea-video
pip install ".[ocr]"
rea-video --help
```

---

## 3. Quy trình 5 bước thực thi `rea-video`

1. **Đưa video mẫu vào dự án:**
   - Đặt file video viral / tham chiếu tại `research/ref_videos/ref.mp4` (nếu có nhiều tập cùng kênh, đánh số `ref_01.mp4`, `ref_02.mp4`...).
2. **Quét tổng quan & tách cấu trúc:**
   ```bash
   # Bước quét cắt cảnh / khung hình khi không bật VLM ngoài
   rea-video survey research/ref_videos/ref.mp4 -o research/rea_ref

   # Tách lớp hình, âm thanh (vocals/music/sfx), OCR, nhịp cắt & xuất báo cáo
   rea-video decompose research/ref_videos/ref.mp4 -o research/rea_ref --lang vi

   # Xem bản tóm tắt gọn (kiểm tra dòng `VLM:` và các shot độ tin cậy thấp)
   rea-video summary research/rea_ref/breakdown.json
   ```
3. **Đọc theo tầng tiết kiệm token (không đọc thẳng `breakdown.json`):**
   - Đọc `research/rea_ref/VIDEO.md` trước (thẻ tóm tắt + bản đồ tệp).
   - Đi tiếp vào `video/timeline.md`, `video/rhythm.md`, `video/look.md`, `video/cast.md`, `video/content.md`.
   - Mở trực tiếp `storyboard.jpg`, `audio.png`, `shots/shot_XXX.jpg` để kiểm tra thị giác; nghe `stems/vocals.wav` & `stems/music.wav` để đối chiếu giọng, nhạc và SFX.
4. **Bắt buộc tự xem ảnh复核/review & hợp nhất kết quả:**
   ```bash
   rea-video review research/rea_ref
   # Mở các ảnh trong review_tasks.json, điền đánh giá vào review_answers.json
   rea-video apply-review research/rea_ref --by video-analyst
   rea-video summary research/rea_ref/breakdown.json
   ```
   > Nguyên tắc trung thực: mọi kết luận (quay thật / AI / 3D / 2D, nguồn giọng, nguồn nhạc) đều phải có bằng chứng; phần chưa chắc chắn ghi rõ `"chờ xác nhận"`.
5. **Xuất hồ sơ DNA dùng chung: `research/reference_video_dna.md`** (bắt buộc đủ 7 mục bên dưới).

---

## 4. Cấu trúc bắt buộc của `research/reference_video_dna.md`

1. **Một câu chốt cấu trúc & công thức viral:** Loài/chủ đề gì, giữ chân người xem bằng cơ chế tâm lý nào.
2. **Hook `0–3 s` & câu cầu lặp kết:** Hình ảnh mở màn, câu thoại đầu, và câu nối vòng lặp cuối (VD: `"...Vậy mà hồi đầu..."`).
3. **Bảng nhịp cắt & thời lượng (`rhythm`):** Tổng thời lượng, số vết cắt, độ dài trung bình/ngắn nhất/dài nhất mỗi cảnh, kiểu chuyển cảnh.
4. **Ngữ pháp góc máy & chuyển động / thao tác tay:** Cách đặt camera, tiêu cự, chuyển cảnh liền mạch vs cắt có động cơ, các cảnh bàn tay vật lý đổi đạo cụ.
5. **Lớp phủ 2D & bảng màu:** Kiểu pill tiêu đề, mũi tên chỉ bộ phận, phụ đề karaoke (vị trí Y, màu chữ/highlight, độ dày viền), màu nền và màu nhấn.
6. **Phân tích âm thanh:** Chất giọng (nam/nữ, vùng miền, ước lượng tốc độ đọc, nguồn khả dĩ), BGM (BPM, thể loại, mức ducking dưới giọng), SFX đặt ở sự kiện nào.
7. **Điểm giữ lại & điểm nâng cấp:** Liệt kê rõ những gì giữ nguyên từ video gốc và những điểm sẽ làm tốt hơn ở bản mới (bổ sung cho `content-scout`, `script-director`, `lighting-camera-td`, `audio-sub-engineer` và `visual-final-qa`).

---

## 5. Cách các bước sau sử dụng `reference_video_dna.md`

- **`content-scout` (Bước 2):** Bám sát công thức hook, số biến đổi hiện trường và độ trực quan 3D của video mẫu khi chấm điểm đề tài / sản phẩm.
- **`script-director`:** Áp đúng nhịp cắt, độ dài câu, cấu trúc nhân–quả và điểm nâng cấp đã chốt.
- **`lighting-camera-td`:** Giữ nhất quán ngữ pháp góc máy, macro và chuyển động mượt.
- **`audio-sub-engineer`:** Khớp mood BGM/BPM, vị trí SFX và kiểu phụ đề karaoke.
- **`visual-final-qa`:** Dùng `reference_video_dna.md` + ảnh mẫu `storyboard.jpg` để chấm đối chiếu cuối cùng.
