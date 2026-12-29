# Giao Thức Nghiên Cứu Sinh Học & Kiểm Chứng Độc Lập (2 Subagents)

Tài liệu này quy định cứng **cổng chặn khoa học** cho mọi video động vật theo phong cách Sil 3D. **Không được phép** viết kịch bản hay dựng 3D nếu chưa hoàn thành đủ cả 2 vai trò **tách biệt nhau**:

1. **`bio-researcher`** — Thu thập dữ liệu sinh học, tập tính, thông số nuôi và dẫn nguồn uy tín.
2. **`bio-fact-checker`** — Subagent **độc lập**, có nhiệm vụ phản biện, đối chiếu chéo từng con số và chặn đứng mọi hướng dẫn sai hoặc gây hại vật nuôi.

---

## 1. Hợp đồng đầu ra bắt buộc (`research/species_profile.json`)

Tuân thủ chặt [species_profile.schema.json](../resources/species_profile.schema.json). Mọi thông số số học (nhiệt độ, độ ẩm, kích thước bể/lồng tối thiểu, pH, chu kỳ thay nước, tuổi thọ, số chân/ngón/lứa đẻ) phải ghi **cả giá trị đơn vị chuẩn lẫn ≥ 2 nguồn tham chiếu độc lập** (ưu tiên sách thú y, tài liệu đại học/extension, hiệp hội nuôi dưỡng uy tín, báo cáo sinh học — tránh copy bài bán hàng/blog rác không dẫn chứng).

### Các nhóm trường bắt buộc:
- **Phân loại & nhận diện:** tên tiếng Việt, tên khoa học, lớp/bộ/họ, nhóm môi trường sống (1 trong 6 archetype).
- **Đặc điểm giải phẫu gây "wow" (`anatomy_hooks`):** cơ quan đặc thù để đưa lên **Sân khấu C (đĩa sứ trắng)** (ví dụ: tấm mang hồng dưới đuôi isopod, cơ quan mê cung thở khí của cá Betta, túi má của hamster, lưới mắt/lưỡi tắc kè hoa).
- **Thông số sống chuẩn (`husbandry_bounds`):** nhiệt độ ban ngày/ban đêm (°C), độ ẩm (%), ánh sáng/UVB, pH/độ cứng (nếu thủy sinh), kích thước chuồng/bể tối thiểu (L hoặc cm), lớp nền/độ dày, thông gió/lọc nước, nhiệt độ nguy hiểm/ngưỡng gây chết.
- **Chế độ ăn tự nhiên vs lầm tưởng độc hại (`natural_vs_myth_diet`):** thức ăn chính, nguồn khoáng/canxi/vitamin, thực phẩm cấm/độc.
- **5 sai lầm phổ biến nhất của người mới (`top_mistakes`):** nguyên nhân chết/stress phổ biến kèm cơ chế sinh học rõ ràng.
- **4–5 trụ cột biến đổi môi trường (`four_pillars` / `multi_parameter_transformations`):** tối thiểu **4–5 biến đổi độc lập** phủ đủ không gian/nền, nhiệt-ẩm-thông gió, nước uống, dinh dưỡng và tập tính xã hội (mỗi mục ghi đủ `mistake → live_disaster → biological_why → physical_upgrade → keeper_rule`).
- **Siêu năng lực, chứng minh hành động & phản chứng (`action_proof_claims`):** với mỗi cơ quan/siêu năng lực/nguy cơ trọng tâm (VD: tai siêu âm né dơi, 5 mắt săn mồi 3D, lỗ thở `spiracles`, cơ quan mê cung), bắt buộc ghi rõ **cơ chế hoạt động trực quan** VÀ **phản chứng Counterfactual** (*"nếu thiếu cơ quan đó hoặc nuôi sai thì điều gì xảy ra?"*, dẫn ≥2 nguồn khoa học thực nghiệm) để đáp ứng cổng **`P0 ACTION_PROOF_MISSING`**.
- **Sinh sản, vòng đời & 3–4 sự thật thú vị (`reproduction_and_trivia`):** tuổi thọ, vòng đời hoàn chỉnh (đẻ trứng/túi trứng/`ootheca`/ấp/nở/lớn) và **3–4 fun-fact trực quan** chính xác 100% phục vụ **Hồi Fun-Fact & Life-Cycle Payoff** trong video chuẩn `90–150 s`.
- **Trạng thái kiểm chứng (`fact_check_status`):** `PENDING` | `VERIFIED_PASS` | `NEEDS_CORRECTION` | `BLOCKED_UNSAFE`.

---

## 2. Brief mẫu giao cho Subagent 1: `bio-researcher`

```text
Bạn là bio-researcher (chuyên gia nghiên cứu sinh học & chăm sóc động vật).
Loài vật cần nghiên cứu: {{SPECIES_VI}} ({{SCIENTIFIC_NAME_IF_KNOWN}})
Góc độ video dự kiến: {{TOPIC_ANGLE}}

Nhiệm vụ (dùng search_web tìm nguồn uy tín — đại học, thú y, tài liệu chuyên ngành, hiệp hội bảo tồn/nuôi dưỡng; KHÔNG lấy thông tin từ bài SEO bán hàng vô căn cứ):
1. Thu thập đầy đủ thuộc tính sống và môi trường tự nhiên: phân loại học (hay bị nhầm với loài nào?), cơ quan hô hấp/giải phẫu đặc trưng, nhiệt độ, độ ẩm, ánh sáng/UVB, pH/chất lượng nước (nếu thủy sinh), kích thước chuồng/bể tối thiểu, lớp nền, lưu thông khí/lọc, tập tính ngày/đêm, tuổi thọ.
2. Phân tích chế độ ăn tự nhiên vs thực phẩm cấm/độc/thường bị hiểu nhầm.
3. Liệt kê 5 sai lầm giết chết/gây stress vật nuôi phổ biến nhất (nêu rõ cơ chế sinh học: ngạt, sốc nhiệt, ngộ độc amoniac, mất nước, rụng lông, MBD...).
4. Chọn **4–5 trụ cột biến đổi môi trường sống độc lập** (phủ đủ không gian, nhiệt độ/độ ẩm/thông gió, nước uống, thức ăn và tập tính xã hội; mỗi mục nêu đủ `Sai lầm → Thảm họa → Lý do sinh học → Nâng cấp vật lý`).
5. Thu thập **chứng minh hành động + phản chứng Counterfactual** cho mọi siêu năng lực/cơ quan đặc trưng (*hoạt động như thế nào + nếu thiếu/bị hỏng sẽ ra sao*, ưu tiên nghiên cứu thực nghiệm) cùng **3–4 fun-fact trực quan + vòng đời sinh sản đầy đủ** (cho Hồi Fun-Fact & Life-Cycle Payoff của video `90–150 s`).
6. Ghi toàn bộ kết quả vào `research/species_profile.json` đúng chuẩn `resources/species_profile.schema.json`. Mọi thông số số học BẮT BUỘC có ít nhất 2 URL nguồn độc lập (ghi rõ title, url, accessed_date). Để `fact_check_status: "PENDING"`.
7. Phân biệt rõ: dữ liệu đã xác minh từ ≥2 nguồn vs dữ liệu còn tranh luận giữa các trường phái nuôi (ghi vào `notes` / `debate`). Không bịa số.
```

---

## 3. Brief mẫu giao cho Subagent 2: `bio-fact-checker` (ĐỘC LẬP)

```text
Bạn là bio-fact-checker (kiểm định viên khoa học & phúc lợi động vật ĐỘC LẬP).
KHÔNG tin tưởng mặc định bất kỳ con số hay lời khuyên nào trong `research/species_profile.json`. Hãy tự tra cứu chéo độc lập bằng `search_web`!

Đầu vào cần kiểm:
- `research/species_profile.json` (hoặc thêm `production/script.md` ở vòng rà soát 2)
- Danh mục cờ đỏ phúc lợi động vật (mục 4 của `biology_research_protocol.md`)

Kiểm tra bắt buộc:
1. Nhấn từng URL/con số quan trọng (nhiệt độ, độ ẩm, kích thước bể/lồng tối thiểu, pH, UVB, độc tố thức ăn, số lượng cá thể tối thiểu nếu là loài sống đàn). Có sai đơn vị (°F nhầm °C, inch nhầm cm, gallon Mỹ nhầm lít), thổi phồng hoặc quá thấp gây hại không?
2. Có nhầm lẫn sinh học phổ biến nào không? (Ví dụ: nhầm cuốn chiếu với isopod, nhầm cá Betta thở khí là sống được trong chén nhỏ không lọc/không sưởi, nhầm hamster Syria nuôi chung được với nhau...)
3. Đối chiếu đủ tất cả mục trong Ma trận cờ đỏ của nhóm loài tương ứng.
4. Viết `research/fact_check_report.md` gồm bảng: `Mục kiểm | Giá trị trong draft | Nguồn đối chiếu độc lập | Đánh giá (OK / SAI / THIẾU NGUỒN) | Sửa đề xuất`.
5. Chốt đúng 1 trong 3 trạng thái vào `fact_check_status` của `species_profile.json`:
   - `VERIFIED_PASS`: 0 lỗi nghiêm trọng, ≥2 nguồn cho mọi ngưỡng sinh tồn, sạch cờ đỏ phúc lợi.
   - `NEEDS_CORRECTION`: chỉ rõ từng dòng cần sửa; chặn không cho sang Phase 2 cho tới khi sửa và tái kiểm.
   - `BLOCKED_UNSAFE`: nếu nội dung cổ súy hành vi ngược đãi, buôn bán loài nguy cấp/bị cấm hoặc hướng dẫn độc hại.
```

---

## 4. Ma trận cờ đỏ phúc lợi động vật (Red-Flag Audit Matrix)

Nếu **bất kỳ** nội dung draft nào đề xuất hoặc bình thường hóa các sai lầm sau (trừ khi nêu rõ là **"SAI LẦM CẤM LÀM"**), `bio-fact-checker` **phải chặn (`NEEDS_CORRECTION` / `BLOCKED_UNSAFE`)**:

| Nhóm loài | Các lỗi chí mạng / cờ đỏ thường gặp cần rà kỹ |
| :--- | :--- |
| **1. Côn trùng & Giáp xác cạn** *(Isopod, kiến, bọ cánh cứng, nhện, cuốn chiếu)* | Nuôi hộp kín hoàn toàn không lỗ thông hơi; ướt đẫm 100% không có vùng khô (gradient ẩm); dùng đất vườn có thuốc trừ sâu/phân bón; thiếu nguồn canxi (mai mực/vỏ trứng); thiếu lá mục/gỗ mục; đặt trực tiếp dưới nắng nóng gây sốc nhiệt. |
| **2. Thủy sinh** *(Cá Betta, cá vàng, tép cảnh, ốc, axolotl)* | Cổ súy bình tròn nhỏ / bể không lọc / không cycle vi sinh nitơ; bỏ quên khử clo nước máy; nuôi chung cá Betta đực; thay 100% nước một lúc gây sốc pH/nhiệt; axolotl đặt nước ấm (>20°C) hoặc sỏi nhỏ dễ nuốt nghẹn; cá vàng nuôi bể quá nhỏ. |
| **3. Bò sát & Lưỡng cư** *(Geckos, rồng Úc, tắc kè hoa, rùa, ếch)* | Thiếu đèn UVB & canxi/D3 (gây MBD mềm xương); thiếu vùng nóng–lạnh (thermal gradient); thả lưỡng cư vào nước máy có clo; dùng cát canxi dễ gây tắc ruột cho loài không hợp; chạm tay bẩn trực tiếp lên da ếch/kỳ nhông. |
| **4. Thú nhỏ** *(Hamster, nhím kiểng, chuột lang, thỏ)* | Nhốt chung 2 con hamster Syria (cắn chết nhau); lồng quá chật / thiếu lớp lót sâu để đào hang; dùng mùn cưa gỗ thông/tuyết tùng (chứa phenol hại hô hấp); dùng bánh xe nan sắt/lưới hở (gãy chân) hoặc quá nhỏ (cong cột sống); dùng bóng chạy tròn kín; tắm nước cho hamster; thiếu cỏ khô (timothy hay) cho chuột lang/thỏ. |
| **5. Chim cảnh** *(Vẹt, yến, manh manh, chào mào)* | Lồng tròn/quá hẹp không sải cánh; chỉ dùng 1 cỡ cầu đứng bằng nhựa trơn (gây loét bàn chân); dùng chảo chống dính Teflon/hương nến gần chim (khí cực độc); thiếu đồ chơi mài mỏ/kiếm ăn; khẩu phần 100% hạt hướng dương gây gan nhiễm mỡ. |
| **6. Thú cưng lớn & Hoang dã** *(Chó, mèo, động vật tự nhiên)* | Đưa thức ăn độc (sô-cô-la, nho, hành tỏi, xylitol cho chó; hoa bách hợp/hành/paracetamol cho mèo); cổ súy nuôi nhốt động vật hoang dã quý hiếm/bị cấm; khuyên chữa bệnh bằng mẹo dân gian thay vì khám thú y khi có triệu chứng nguy kịch. |

---

## 5. Vòng rà soát lần 2 (sau khi viết kịch bản Phase 2)

Sau khi `script.md` hoàn tất, chạy lại kiểm tra ngắn (2–3 phút) với câu hỏi duy nhất:
1. Câu thoại rút gọn có vô tình biến *"khoảng 24–27°C"* thành con số sai lệch hoặc thiếu ngữ cảnh sống còn không?
2. Callout pill (2–4 chữ) có khiến người xem hiểu nhầm ngược nghĩa không (ví dụ: `"Đừng cho ăn X"` nhưng bị cắt còn `"Ăn X"`)?
3. Con số thú vị dùng kéo bình luận có chính xác với **đúng loài cụ thể** trong video (không lấy số của loài họ hàng gán bừa)?
