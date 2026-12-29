# Công Thức Kịch Bản Sil 3D Phổ Quát (Áp Dụng Cho Mọi Loài Vật)

Kịch bản gốc của **Sil 3D** (*"Đừng Nuôi Isopod Trong Hộp Sạch !"*, `91.67 s`, `~291.3` âm tiết/phút) có thể nhân bản sang **bất kỳ loài vật nào** nhờ hai khung cố định: **Công thức 5 hồi** và **3 sân khấu lặp lại**.

---

## 1. Công thức 5 hồi giữ chân người xem (Viral Educational Loop)

| Hồi | Tỷ lệ thời lượng | Vai trò tâm lý | Công thức câu chữ chuẩn |
| :--- | :---: | :--- | :--- |
| **1. Hook phản trực giác** | `0–10%` | Dừng ngón tay ngay 2 giây đầu | *"Nếu bạn [hành động quen], đừng vội [sai lầm phổ biến nhất]. Trông thì [ổn] đấy, nhưng chỉ sau [1 đêm / vài ngày]..."* |
| **2. Vòng lặp 4 trụ cột** | `10–65%` | Giải thích khoa học + tạo cảm giác "nâng cấp level" | Lặp lại chu trình: *Sai lầm / Biến cố → Giải mã trên Đĩa sứ trắng → Sửa → Chốt **`1..4`** kèm chuông `"ding!"`* |
| **3. Cú Twist đảo ngược** | `65–74%` | Khoảnh khắc "à há!" đáng share | *"Hóa ra lỗi không nằm ở [thứ tưởng sai], lỗi là [tư duy ngược]. Thứ bạn gọi là [X], chúng gọi là [Y]."* |
| **4. Phần thưởng & Con số Wow** | `74–92%` | Dopamine + kéo bình luận | Kết quả phát triển rực rỡ (sinh sản, lên màu, khỏe mạnh) + **1 con số kiểm chứng thú vị** (tuổi, số chân, nhịp tim, giờ ngủ...) |
| **5. Kết ngược & Seamless Loop** | `92–100%` | Tăng lượt xem lặp tự nhiên | *"Vậy nếu [đàn/bé] cứ [tệ dần], đừng [cách sai], hãy [cách đúng], **thế nên...**"* → cắt thẳng về cảnh mở màn `00:00` |

---

## 2. Định mức thời lượng, số cảnh & độ dài thoại (`Natural Story-Driven Duration Law`)

**KHÔNG BAO GIỜ ép một câu chuyện hoàn chỉnh vào trần cứng `90 s`!** Thời lượng cuối cùng **PHẢI do câu chuyện quyết định**: đo thời lượng đọc `edge-tts` tự nhiên (`max_atempo <= 1.02`, không tua gấp!) cộng đủ khoảng thở cho **thao tác tay nhấc/đổi đạo cụ vật lý trước ống kính** và nhịp hệ quả (khung tự nhiên điển hình của Sil 3D là **`~90–150 s`**, ví dụ `vid_02` Rắn ngô = **`121.3 s`**, `vid_01` Isopod = `91.7 s`, `vid_06` Gà con = `148.9 s`). Chế độ **`15s` và `45s` CHỈ dùng làm teaser/clip nhá hàng**!

| Chế độ | Vai trò | Số cảnh / vòng hệ quả | Số biến đổi môi trường | Tốc độ đọc (Tiếng Việt) | Tổng âm tiết | Loop bridge cuối |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **`15s` (Teaser-only)** | Nhá hàng 1 hook | `4` cảnh (`3.5–4.0 s`) | `1` điểm nhấn | `~250–270` syl/m | `~40–48` | Không bắt buộc |
| **`45s` (Teaser-only)** | Tóm tắt ngắn 1 vấn đề | `8–10` beat (`3.5–5.5 s`) | `1–2` điểm nhấn | `~245–265` syl/m | `~185–210` | Khuyến nghị (`1.0–1.8 s`) |
| **`~90–150 s` (MẶC ĐỊNH — `Natural Story-Driven Duration`, VD `vid_02 = 121.3 s`)** | **Video giáo dục hoàn chỉnh chuẩn Sil 3D** | **`6–9` vòng hệ quả có đất thở (~`12–16 s`/vòng)** | **`4–5` biến đổi đa thông số + mọi giải phẫu đều có cò kích hoạt** | **`240–270` syl/m tự nhiên** (`max_atempo <= 1.02`, pause `180–420 ms`) | **Đo từ TTS thật (`~390–620` âm tiết)** | **Bắt buộc (`"...Vậy mà hồi đầu..."` / `"...thế nên..."`)** |

### 2.1. Bốn Luật Vàng Kể Chuyện & Sản Xuất V6 (`vid_02` + `vid_01` Master Standard)
1. **Luật Thời Lượng Tự Nhiên Theo Câu Chuyện (`Natural Story-Driven Duration Law`):**
   - Viết xong kịch bản hoàn chỉnh rồi **đo thời lượng đọc TTS tự nhiên (Audio-First, `max_atempo <= 1.03`) + thời gian diễn hoạt thao tác tay** (`nhấc lên → mang ra → đặt vào`), chốt tổng thời lượng theo bội số ô nhịp sạch (`~90–150 s`, VD `121.3 s` ở `vid_02`) — **tuyệt đối không cắt xén hay ép tốc độ để nhồi về `90 s`!**
2. **Luật Đồng Đều Tốc Độ Giọng & Kết Trầm Gọn (`Uniform Voice Speed & Calm Outro Law` — Cổng `P0 VOICE_RATE_DRIFT` / `OUTRO_SPEEDUP`):**
   - **Audio-First Timeline Rule:** LUÔN tổng hợp/đo `edge-tts` ở **MỘT mức `rate` đồng đều duy nhất** xuyên suốt mọi beat (VD `+6%` đến `+12%` cố định từ Beat 1 tới Beat cuối) **TRƯỚC** khi khóa `start_s / end_s` và tổng số frame!
   - **CẤM thủ thuật `native_rate_map`:** Tuyệt đối không dùng bảng đẩy tốc độ từng beat (`+30%..+100%`) ở các đoạn sau/đoạn kết để "lách" `atempo`!
   - **Ngưỡng số cứng:** `max_tts_rate_pct <= +14%`, `rate_spread_pct = max(rate) - min(rate) <= 4%` (ưu tiên `0%`), `max_atempo <= 1.03`, và **`outro_rate_pct <= median_rate_pct` & `outro_atempo <= 1.00`** (beat kết tuyệt đối không tăng tốc!).
   - **Văn phong kết gọn, trầm lắng thu về:** Viết đoạn kết súc tích kiểu *"ồ..."* lắng đọng trước khi nối cầu lặp — nếu đọc dài hơn dự tính thì **rút gọn chữ tự nhiên HOẶC cộng thêm `+1–2` ô nhịp (`+2.5–5.0 s`)** vào timeline, **KHÔNG BAO GIỜ tăng tốc giọng đọc!**
3. **Luật Thao Tác Tay Vật Lý Trước Ống Kính (`Physical In-Camera Hand/Prop Swap Law` — Cổng `P0 LAZY_POP_SWAP`):**
   - Mọi thay đổi vật dụng trong kịch bản (đậy/nhấc nắp lưới thép ↔ nắp lưới mềm, đổi hộp thấp ↔ hộp cao, đặt/nhấc bát nước, trượt vách ngăn mờ, thò nhíp gắp dế thừa) **PHẢI** viết rõ động từ tay vật lý và lên kịch bản cửa sổ frame **`approach → grip → lift/slide → exit/enter → lower → settle/bounce`**, **giữ camera ngay trên cảnh đổi đồ** — cấm 100% kiểu nhảy biến hình `pop-swap`!
4. **Luật Lý Do Trước Sự Thật & Văn Phong Kể Chuyện Đời Thường (`Earned Reason-Before-Fact & Conversational Storytelling Law`):**
   - **KHÔNG BAO GIỜ** giảng giải pháp trước khi quay cảnh người nuôi làm sai và chịu hệ quả thật (*Naive-Owner Consequence-Loop*).
   - **0 câu nhồi *"Bật mí cho bạn!" / "Fun Fact!"* rời rạc** và **0 câu *"Đó là..."* lặp máy móc như báo cáo!** Mọi kiến thức giải phẫu/sinh học (5 mắt, trầy mắt, lột xác treo ngược, 10 cặp lỗ thở `spiracles`, 1 tai ngực né dơi, bọc trứng `ootheca`) **BẮT BUỘC có một sự kiện nhìn thấy ngay trên màn hình kích hoạt trước** (khai báo tường minh bằng trường `fact_trigger` trong `storyboard.json`!).
   - Dùng cầu nối trò chuyện tự nhiên kiểu `vid_02`: *"Thế là bạn..."*, *"Hôm sau..."*, *"Vài tuần sau..."*, *"Thật ra..."*, *"Nhưng..."*, *"Vậy mà chiều xuống..."*, kết thúc bằng **`"...Vậy mà hồi đầu..."`** nối êm về `00:00`!
5. **Hoạt Ảnh Quy Trình Thực (`Real Process Animations`) + Cổng `P0 ACTION_PROOF_MISSING` / `P0 VISUAL_CLAIM_MISMATCH` / `P0 ARROW_TARGET_MISS`:**
   - Phủ đủ **`4–5` biến đổi môi trường đa thông số**; mọi quy trình sống (lột xác chui khỏi vỏ 3D, đa dạng mồi sống + `gut-load`, uống giọt sương, dế đói cắn bọ ngựa mềm, móng kẹt lưới thép, dơi săn siêu âm `✗` vs `✓`) phải diễn hoạt từng bước trong 3D.
   - Mọi chi tiết giải phẫu đếm số/gọi tên (`"5 mắt"`, `"6 chân"`, `"1 tai giữa ngực"`, `"móc chắc"`) phải điêu khắc sắc nét, macro `≥ 50%` width (`65–75%` cận mặt), và **MỌI mũi tên 2D phải được đo pixel trực tiếp trên PNG đã render thật** để chạm đúng bộ phận mục tiêu (`0` `P0 ARROW_TARGET_MISS`).

---

## 3. Ba ví dụ chứng minh tính phổ quát (Isopod / Cá Betta / Hamster)

| Thành phần | Isopod *(Giáp xác cạn)* | Cá Betta *(Thủy sinh)* | Hamster Syria *(Thú nhỏ)* |
| :--- | :--- | :--- | :--- |
| **Hook phản trực giác** | Đừng thả vào hộp nhựa lót khăn giấy sạch | Đừng nuôi cá Betta trong bình thủy tinh tròn | Đừng mua lồng sắt nhỏ lót mùn cưa thông |
| **Sân khấu A (Tự nhiên)** | Gốc chậu cây / đất vườn lá rụng | Vùng ruộng lúa / đầm nước tĩnh đầy bèo | Thảo nguyên đất khô có hang đào sâu |
| **Sân khấu B (Hộp/bể/lồng)** | Hộp mica khung xanh 6 lỗ thông hơi | Bể kính rimless có lọc mút & sưởi | Thùng mica lớn lót giấy dày 20 cm |
| **Sân khấu C (Đĩa/khay khoa học)** | Lật bụng lộ mang hồng & đếm chân `12 → 14` | Phóng to cơ quan mê cung (labyrinth) & thước pH/amoniac | So sánh sợi mùn gỗ thông gây hại mũi vs giấy & bánh xe chuẩn |
| **4 Trụ cột `"ding!"`** | `1. Hai vùng ẩm` · `2. Lớp nền` · `3. Canxi` · `4. Lớp lá mục` | `1. Bể ≥20 lít` · `2. Lọc & Cycle` · `3. Nước ấm 26°C` · `4. Cây & chỗ nấp` | `1. Sàn rộng` · `2. Lót sâu 20 cm` · `3. Bánh xe ≥28 cm` · `4. Bát cát tắm` |
| **Cú Twist đảo ngược** | *"Thứ bạn gọi là rác, chúng gọi là bữa tối."* | *"Cá không chết vì đói, nó chết vì nước trong suốt nhưng đầy amoniac."* | *"Nó không phải 'hamster tăng động', nó đang gặm song sắt vì phát điên do lồng chật."* |
| **Kết quả / Con số Wow** | Bầy con trắng bằng hạt vừng; `12 → 14 chân` | Cá đực nhả tổ bọt giữ trứng; vây bung rực rỡ | Đào hang ngầm ngủ sâu; túi má nhét lượng thức ăn `~20%` trọng lượng |
| **Kết loop** | *"Đừng lau sạch hơn, để nó bừa chút, thế nên..."* | *"Đừng mua bình tròn nhỏ, hãy nuôi nước trước khi nuôi cá, thế nên..."* | *"Đừng mua lồng sặc sỡ nhỏ, hãy cho nó nền đào hang, thế nên..."* |

---

## 4. Meta-Prompt tạo kịch bản phổ quát (copy 1 chạm)

Thay 4 biến `{{...}}` rồi đưa vào AI viết kịch bản (chỉ chạy sau khi `species_profile.json` đã đạt `VERIFIED_PASS`):

```text
Bạn là biên kịch video giáo dục 3D theo đúng phong cách kênh "Sil 3D" (khung dọc 9:16, nhịp nhanh ~290 âm tiết/phút, dí dỏm, gãy gọn, chuẩn khoa học).

Thông tin đầu vào:
- Loài vật & góc nhìn: {{ANIMAL_AND_TOPIC}}
- Thời lượng mục tiêu: {{DURATION}} (15s / 45s / 90s)
- Ngôn ngữ: {{LANGUAGE}} (mặc định: Tiếng Việt giọng nam miền Bắc tự nhiên)
- Dữ liệu sinh học ĐÃ KIỂM CHỨNG (tuyệt đối không bịa thêm số ngoài file này):
{{SPECIES_PROFILE_JSON}}

Yêu cầu cấu trúc bắt buộc:
1. Chỉ sử dụng đúng 3 sân khấu lặp lại:
   - Sân khấu A: Môi trường tự nhiên (dùng mở đầu Hook & nối Loop cuối).
   - Sân khấu B: Hộp/bể/lồng nuôi mô phỏng trên bàn gỗ mật ong cạnh cửa sổ vườn.
   - Sân khấu C: Đĩa sứ trắng (hoặc khay kính trắng) + sổ tay phác thảo + mũi tên chỉ dẫn để giải thích giải phẫu/nguyên nhân khoa học.
2. Đủ 5 hồi: Hook phản trực giác → Vòng lặp sai lầm/giải thích/sửa lỗi chốt trụ cột đánh số có chuông "ding!" (4 trụ cột nếu 90s, 2–3 nếu 45s, 1 nếu 15s) → Cú twist đảo ngược nhận thức → Kết quả sống động + 1 con số bất ngờ → Câu kết ngược + từ treo "thế nên..." để nối seamless loop về 00:00.
3. Callout Pill trên đầu mỗi cảnh: tối đa 2–5 chữ, dễ đọc lướt trong 0.5 giây, TUYỆT ĐỐI không cắt chữ làm ngược nghĩa cảnh báo.
4. Phụ đề karaoke dưới: chia sẵn thành chunk 1–3 chữ thường, đánh dấu từ khóa nhấn màu vàng `#FBDA70`.

Đầu ra:
- (a) Lời thoại liền mạch đã đếm đúng tổng số âm tiết.
- (b) Bảng phân cảnh đầy đủ: Cảnh # | Thời gian | Lời thoại | Sân khấu (A/B/C) & Góc máy | Hành động 3D | Callout Pill | SFX / Chuông ding!.
- (c) Gợi ý chữ Thumbnail 4–6 từ gây tò mò & 1 dòng nguồn trích dẫn khoa học cho phần mô tả video.
```

---

## 5. Checklist Giữ Chân Người Xem & Nhịp Thở (Đúc Kết 6 Video Sil 3D)

Đối chiếu với ngữ pháp quay phim tại [cinematic_one_shot_camera.md](../../sil3d-swarm-studio/references/cinematic_one_shot_camera.md) và đặc tả âm thanh trong `build_vo_and_subs.py`:

| Tiêu chí Retention | Ngưỡng chuẩn Sil 3D | Lưu ý triển khai bắt buộc |
| :--- | :---: | :--- |
| **Mật độ gọi `"bạn"`** | **`5.5 – 7.5 lần/phút`** (`4–6` lần trong video `45s`) | Bắt buộc xuất hiện ngay trong **3 giây Hook đầu (`12–17 từ`)**. Chuyển câu bị động kiểu sách giáo khoa sang trải nghiệm trực tiếp (*"Bạn nhấc nắp ra..."*, *"Bạn nhìn kỹ..."*). |
| **Độ dài mệnh đề & câu** | **`5.0 – 6.5 từ/mệnh đề`** (`43–52 mệnh đề/phút`; `10–14 từ/câu`) | Câu ngắn gãy gọn để giọng đọc có khoảng thở tự nhiên và khớp micro-beat `1.5–2.5 s` của camera. |
| **Leo thang xung đột → sửa (KHÔNG liệt kê `1-2-3`)** | Chuỗi nhân-quả liên hoàn | **Cấm** kể kiểu gạch đầu dòng khô cứng (*"Một là... Hai là... Ba là..."*). Dùng mạch: *Thử cách bản năng → Sự cố ập tới → 1 câu sinh học giải mã → Nâng cấp → Sự cố/bất ngờ tiếp theo!* |
| **Khoảng thở tự nhiên (Natural Pauses)** | Teaser: phẩy `140–210 ms`, chấm `240–360 ms` · **Chuẩn đầy đủ (`90–150 s`):** **`200–480 ms`** (`210–240` syl/m) | **Tuyệt đối không cắt cụt khoảng lặng xuống `100 ms`!** Giới hạn `max_atempo <= 1.04` (`<= 1.02` cho Deep-Focus); nếu thoại dài quá khung thời gian thì rút gọn chữ thay vì ép tốc độ. |
| **Luật Đa Thông Số (`Isopod Multi-Parameter Law`)** | **`4–5`** biến đổi môi trường sống riêng biệt | Mỗi biến đổi phải đi đủ `Mistake → Live Disaster → Biological Why → Live Physical Upgrade → Pillar Anchor`; cấm sa đà 1 thông số mà lướt qua nhiệt/ẩm/thông gió/nước/thức ăn/xã hội. |
| **Chứng minh Hành động (`P0 ACTION_PROOF_MISSING`)** | Action-Proof + Counterfactual (`✗` vs `✓`) | Mọi siêu năng lực/cơ quan/nguy cơ đều phải quay cảnh hoạt động thật + hậu quả nếu thiếu/làm sai! |
| **Hồi Fun-Fact & Vòng Đời (`Life-Cycle Payoff`)** | **`3–4`** fun-fact trực quan + vòng đời | Kết thúc phần khám phá bằng cảnh vòng đời giàu cảm xúc (túi trứng, bọc trứng `ootheca`, con non nở, đếm số chân/mắt) trước khi nối loop. |
| **Luật Vòng Lặp Hệ Quả (`Naive-Owner Consequence-Loop`)** | `Action → Consequence → Bio Why → Fix → New Consequence` | **Cấm tuyệt đối giảng giải pháp trước khi quay cảnh người nuôi mới làm sai và chịu hệ quả thật** (lưới thép kẹt móng trước khi đổi lưới mềm; dế đói cắn bọ ngựa mềm trước khi gắp dế!). |
| **Hoạt Ảnh Quy Trình Thực (`Real Process Animations`)** | 100% quy trình sống diễn hoạt 3D | Lột xác chui khỏi vỏ 3D, đa dạng mồi sống + `gut-load` rau củ, uống giọt nước, thiên địch/nguy hại phải chuyển động từng bước — cấm prop tĩnh! |
| **Chứng minh hình ảnh & Đo mũi tên (`P0 VISUAL_CLAIM_MISMATCH` / `P0 ARROW_TARGET_MISS`)** | Macro `≥ 50%` width, `0` che khuất, đo pixel PNG thật | Mọi chi tiết đếm số/gọi tên (`"5 mắt"`, `"móc chắc"`) phải điêu khắc rõ; **mọi đầu mũi tên 2D phải đo tọa độ pixel trực tiếp trên PNG đã render** để chạm đúng bộ phận thật — cấm chỉ vào lưới trống/khoảng không! |
| **Văn phong kể chuyện có cò kích hoạt (`Earned Reason-Before-Fact`)** | **`0`** *"Bật mí / Fun Fact"* rời rạc · **`0`** lặp *"Đó là..."* máy móc | Mọi sự thật sinh học phải được kích hoạt bởi 1 biến cố nhìn thấy ngay trước đó (`fact_trigger`); dùng cầu nối đời thường kiểu `vid_02` (*"Thế là bạn..."*, *"Hôm sau..."*, *"Thật ra..."*, *"Vậy mà hồi đầu..."*). |
| **Thao tác tay vật lý (`P0 LAZY_POP_SWAP`)** | Diễn hoạt tay `nhấc lên → mang ra → đặt vào` trước ống kính | Cấm cắt nhảy biến hình đạo cụ! Camera phải giữ trên cảnh bàn tay nhấc/đổi nắp, hộp, bát nước, vách ngăn, nhíp có nhịp nảy ổn định. |
| **Đồng đều tốc độ giọng & Kết trầm gọn (`P0 VOICE_RATE_DRIFT` / `OUTRO_SPEEDUP`)** | `max_tts_rate_pct <= +14%` · `rate_spread_pct <= 4%` (`0%` ưu tiên) · `max_atempo <= 1.03` · `outro_rate_pct <= median` & `outro_atempo <= 1.00` | **Audio-First:** khóa 1 mức `rate` duy nhất toàn bài TRƯỚC khi chốt timeline; **cấm `native_rate_map` đẩy `+30%..+100%`** ở beat cuối! Đoạn kết kể gọn trầm lắng (*"ồ..."*) — dài thì rút chữ hoặc thêm `+1–2` ô nhịp (`+2.5–5.0 s`). |
| **Micro-prosody từng cảnh (`storyboard.json`)** | `voice_pitch` theo vai trò shot; `voice_rate` **đồng đều `rate_spread <= 4%`** | Chỉ thay đổi nhẹ `voice_pitch` (`-5Hz..+4Hz`) để tạo điểm nhấn cảm xúc; **tuyệt đối không** đẩy `voice_rate` tăng vọt ở nửa sau hay beat kết! |
| **So sánh trực quan sờ được** | Neo theo vật quen thuộc | Thay vì chỉ đọc số trừu tượng, ghép hình ảnh đời thường (*"dày bằng 2 thẻ ngân hàng"*, *"nhỏ như hạt vừng"*, *"cao gấp 3.5 lần thân"*) + `overlays_2d[]` (`arrow`, `red_x`, `callout_badge`, `caliper`, `zoom_ring`). |
| **BGM ấm + Sidechain Ducking** | 8 ô nhịp F major (`96–100 BPM`), duck `-4.5 dB` | Dùng `synthesize_marimba_bgm()` (`Fmaj9→Dm9→Bbmaj9→C13sus4 / Fmaj9→Am7→Gm9→C9`, LPF `4.4 kHz`, vocal-pocket dip `-3 dB @ 1.4 kHz`) + `apply_sidechain_ducking()`. |

---

## 6. Checklist nối Seamless Loop Bắt Buộc (`45s` & `90s`)
- **5/6 video Sil 3D đều có vòng lặp nối đầu-cuối** (video duy nhất không nối loop cũng có lượt xem thấp nhất).
- Khung `00:00.00–00:00.50` và `f_end` **phải khớp chính xác vị trí camera, ánh sáng và đạo cụ (`f_end == f1`)** để không nháy khựng.
- Chọn 1 trong 3 mẫu cầu nối ngôn từ đã kiểm chứng:
  1. *"...đừng [sai lầm], hãy [đúng], **thế nên...**"* → nối thẳng về *"Nếu bạn..."* (`1.5M views`).
  2. *"...**và đó là lý do vì sao...**"* → nối thẳng về *"Nếu bạn..."*.
  3. *"...cứ [đúng] rồi để yên. **Vậy mà hồi đầu...**"* → nối thẳng về *"Bạn mua..."* (`684K views`).
- Nhạc nền lo-fi marimba cuối file hạ mềm đúng phách để quay về phách 1 không giật tiếng.
