# Giao Thức Tự Tìm Đề Tài, Con Vật, Sản Phẩm & Dàn Ý Kịch Bản (`content-scout`)

Quy trình tự động cho **Phase 0.5** (`sil3d-animal-video`) / **Wave 0** (`sil3d-swarm-studio`) giúp hệ thống **tự săn ý tưởng viral**, tự chọn loài vật hoặc sản phẩm/phụ kiện thú cưng phù hợp, chống trùng lặp và dựng sẵn dàn ý kịch bản theo chuẩn **Sil 3D** trước khi chuyển vào cổng nghiên cứu & kiểm chứng sinh học.

---

## 1. Khi nào kích hoạt tự động

Kích hoạt **`content-scout`** khi xảy ra một trong các trường hợp:
- Người dùng **để trống** tên loài vật, sản phẩm, hoặc góc kịch bản.
- Người dùng yêu cầu kiểu: *"tự tìm con vật hot"*, *"tự tìm sản phẩm thú cưng để làm clip"*, *"tự nghĩ kịch bản viral rồi làm luôn"*.
- Người dùng cần **lịch nội dung cả chuỗi** (5–10 video liên tiếp).

> **Khi nào bỏ qua:** Nếu người dùng đã chốt sẵn loài vật + chủ đề + góc đánh cụ thể (VD: *"Đừng nuôi cá Betta trong bình thủy tinh tròn"*), bỏ qua Phase 0.5 / Wave 0 và đi thẳng vào **`bio-researcher`**.

---

## 2. Ba chế độ tìm kiếm nội dung (`mode`)

| Chế độ (`mode`) | Mục tiêu | Cách xây góc kịch bản kiểu Sil 3D |
| :--- | :--- | :--- |
| **`animal_auto`** | Tự tìm loài vật có sai lầm nuôi phổ biến & độ trực quan 3D cao | Phủ đều 6 nhóm trong [habitat_blueprints.md](./habitat_blueprints.md): côn trùng/giáp xác, cá/thủy sinh, bò sát/lưỡng cư, thú nhỏ, chim cảnh, thú cưng lớn/hoang dã |
| **`product_angle`** | Tự tìm **sản phẩm / phụ kiện / thức ăn / thiết bị thú cưng** đang bán chạy hoặc hay bị mua nhầm | Dựng vòng hậu quả: **`Sản phẩm sai → Biến cố thực tế trên hình → Giải mã giải phẫu/sinh học → Bàn tay vật lý đổi sang sản phẩm đúng`**. VD: bình thủy tinh tròn vs bể lọc `20L`, bánh xe chạy nhỏ vs bánh xe đường kính chuẩn, đèn UVB giả vs UVB thật, nắp lưới thép cứng vs lưới sợi mềm, bát nước sâu vs bình xịt sương, cát vệ sinh/vách ngăn/nhíp gắp/đồ chơi. **Tuyệt đối trung thực khoa học 100%, không thổi phồng hay quảng cáo lố.** |
| **`series_batch`** | Lập lịch **`5–10` đề tài/sản phẩm** cho cả tuần/tháng | Rải đều nhiều nhóm loài và sản phẩm khác nhau, không trùng góc đánh trong cùng một chuỗi |

---

## 3. Nguồn quét ưu tiên (`search_web`)

1. **Xu hướng video ngắn:** TikTok, Reels, YouTube Shorts về nuôi thú cưng, lỗi chăm sóc thường gặp, *"stop buying X for your pet"*, *"mẹo nuôi X đúng cách"*.
2. **Cộng đồng người nuôi thật:** Reddit (`r/bettafish`, `r/hamsters`, `r/mantids`, `r/isopods`, `r/reptiles`, `r/aquariums`, `r/cats`, `r/dogs`), diễn đàn và hội nhóm thú cưng Việt Nam (tập trung vào câu hỏi lặp đi lặp lại của người mới nuôi).
3. **Sản phẩm bị dùng sai trên sàn TMĐT:** Các phụ kiện bán chạy giá rẻ nhưng tiềm ẩn rủi ro sinh học (bể tròn, lồng hẹp, mùn cưa thơm, đèn giả nhiệt/UVB, hạt/thức ăn kém chuẩn).
4. **Cơ quan & hội thú y uy tín:** Kiểm tra nhanh khuyến cáo phúc lợi động vật để loại bỏ ý tưởng nguy hiểm hoặc gây hiểu lầm ngay từ vòng lọc đầu.

---

## 4. Chống trùng lặp (`assets_library/used_topics.json`)

Trước khi chấm điểm, `content-scout` **bắt buộc** đọc `assets_library/used_topics.json` (nếu chưa có thì tạo mới rỗng dạng `{"topics": []}`).

Cấu trúc mỗi bản ghi lịch sử:

```json
{
  "topics": [
    {
      "topic_slug": "betta-round-bowl-trap",
      "species_id": "betta_splendens",
      "product_focus": "bình thủy tinh tròn -> bể lọc 20L có sưởi",
      "date": "2027-01-02",
      "status": "selected"
    }
  ]
}
```

- Trùng cả `species_id` lẫn góc `wrong_product -> right_product` → loại bỏ ngay (`novelty_10 = 0`).
- Trùng loài nhưng **khác hẳn góc sản phẩm/sai lầm** → giảm điểm `novelty_10` xuống `4–6` và ghi rõ lý do trong `selection_rationale`.
- Khi chốt ứng viên (hoặc khi người dùng chọn xong từ bảng Top 5), ghi thêm bản ghi mới vào `assets_library/used_topics.json`.

---

## 5. Ma trận chấm điểm Viral Sil 3D (Thang 100 điểm — ngưỡng chọn `>= 75`)

| Tiêu chí (key trong JSON) | Điểm tối đa | Điều kiện đạt điểm cao |
| :--- | :---: | :--- |
| `common_mistake_25` | **`25`** | Sai lầm phổ biến / phản trực giác, người xem nhận ra ngay trong 3 giây đầu (*"ơ nhà mình cũng để vậy!"*) |
| `visual_3d_20` | **`20`** | Dễ dựng 3D NPR cel-shaded, có đủ **`4–5` biến đổi hiện trường** và thao tác tay vật lý rõ ràng trước ống kính |
| `bio_twist_20` | **`20`** | Có cơ chế giải phẫu/sinh học bất ngờ gắn trực tiếp với `fact_trigger` nhìn thấy ngay trên màn hình |
| `science_safety_15` | **`15`** | Có nguồn học thuật/thú y uy tín, không dính vùng cấm hoặc gây hại vật nuôi |
| `product_engagement_10` | **`10`** | Lồng ghép tự nhiên sản phẩm sai vs đúng và có con số/chi tiết kéo bình luận |
| `novelty_10` | **`10`** | Không trùng loài hoặc góc đánh trong `assets_library/used_topics.json` |

- Tổng `total_100` phải bằng tổng 6 thành phần. Chỉ đề xuất/chọn ứng viên đạt **`total_100 >= 75`**.

---

## 6. Hai chính sách chọn đề tài (`selection_policy`)

| Chính sách | Hành vi | Giá trị `handoff_status` |
| :--- | :--- | :--- |
| **`auto_pick`** *(mặc định khi chạy `/goal` hoặc `/swarm` tự động)* | Tự chọn ứng viên **#1 điểm cao nhất** (không trùng lịch sử), cập nhật `assets_library/used_topics.json`, bàn giao thẳng sang **`bio-researcher`** | `"READY_FOR_BIO_RESEARCH"` |
| **`propose_first`** *(khi người dùng muốn duyệt trước)* | Xuất bảng **Top 5 ứng viên** gồm: loài vật, sản phẩm sai → đúng, hook `3s`, `4–5` biến đổi dự kiến, `fact_triggers`, tổng điểm `/100`. Chưa tự chạy sản xuất; chờ người dùng chọn số `1..5` rồi mới cập nhật `used_topics.json` và chuyển sang **`bio-researcher`** | `"AWAITING_USER_CHOICE"` |

---

## 7. Đầu ra bắt buộc & ranh giới cổng khoa học cứng

- Tệp đầu ra: **`research/content_brief.json`**, tuân thủ chặt [content_brief.schema.json](../resources/content_brief.schema.json).
- **Ranh giới bất di bất dịch:** `content-scout` chỉ đề xuất **dàn ý, giả thuyết, góc sản phẩm và hướng kịch bản**. **Tuyệt đối không** dùng số liệu chưa kiểm chứng từ `content_brief.json` để viết thẳng `script.md` — mọi đề tài đều phải đi qua cổng cứng:

```text
content-scout (content_brief.json)
   ↓
bio-researcher (species_profile.json — >= 2 nguồn/thông số)
   ↓
bio-fact-checker (fact_check_report.md — kiểm tra lại cả claim về sản phẩm sai/đúng!)
   ⛔ GATE: VERIFIED_PASS
   ↓
script-director (script.md + storyboard.json)
```
