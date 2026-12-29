# Bộ Prompt Tham Số Hóa Đa Loài (Keyframe / Video I2V / Mesh 3D)

Dùng tài liệu này khi bạn chọn **Route B** (tạo mesh 3D thô từ AI đưa vào Blender) hoặc **Route C** (tạo ảnh keyframe + video AI ngắn thay vì render Blender). Thay các biến `{{...}}` lấy trực tiếp từ `research/species_profile.json` và `production/storyboard.json`.

---

## 1. Master Style Lock Prefix & Negative Prompt

Dán đoạn prefix này vào **mọi** prompt sinh ảnh để giữ đúng 100% chất **Sil 3D**:

```text
Vertical 9:16 stylized 3D NPR cel-shaded educational diorama, crisp Blender EEVEE toon shading with flat 2-tone stepped shadows, Standard vibrant daylight color management, uniform 3px dark charcoal-brown ink outlines (#140703) on every silhouette and crease, matte illustrated internal textures, clean deep focus with everything sharp, bright even natural daylight, uncluttered top 15% and bottom 20% safe margins, no embedded text, no watermark.
```

Negative Prompt chuẩn:

```text
photorealistic, hyperrealistic, raytracing, dramatic dark shadows, subsurface scattering, glossy realistic skin, heavy bokeh blur, shallow depth of field, motion blur, anime eyes, manga screentone, watercolor bleed, messy sketchy lines, flickering outlines, morphing geometry, extra limbs, missing legs, distorted glass frame, warped vent holes, random UI text, subtitles, watermark
```

---

## 2. Ba ảnh neo nhất quán (3 Anchors — Midjourney v7 / FLUX / Nano Banana / GPT Image)

> **Mẹo khóa phong cách:**
> - **Midjourney v7:** Giữ `--ar 9:16 --v 7 --s 350`. Sau khi có 3 ảnh neo `ANCHOR_WILD`, `ANCHOR_ENCLOSURE`, `ANCHOR_PLATE`, gắn `--sref [URL]` và `--oref [URL]` cho các cảnh tiếp theo.
> - **FLUX.1 Kontext / Nano Banana / GPT Image:** Bỏ các cờ `--ar --v --s --sref --oref`, chọn khung `9:16` trên giao diện và nạp ảnh neo làm ảnh tham chiếu (Image-to-Image / Edit Context).

### Ảnh neo A — `ANCHOR_WILD` (Sân khấu môi trường tự nhiên / Hook & Loop)
```text
Vertical 9:16 stylized 3D NPR cel-shaded educational diorama, low 3/4 eye-level natural habitat shot. {{HABITAT_STAGE_A}}. Foreground focal subject: {{SPECIES_DESCRIPTION}} with accurate anatomy ({{ANATOMY_COUNT_RULE}}), neutral matte palette ({{SPECIES_HEX_COLORS}}). Ground/water details richly illustrated with clean stylized textures. Background: soft layered foliage (#497A30) and bright daylight haze (#DECEB8). Flat 2-tone stepped cel-shading, uniform 3px dark charcoal-brown ink outlines (#140703), clean deep focus, uncluttered top 15% and bottom 20% margins, no text, no watermark. --ar 9:16 --v 7 --s 350
```

### Ảnh neo B — `ANCHOR_ENCLOSURE` (Sân khấu chuồng/bể/hộp trên bàn gỗ mật ong)
```text
Vertical 9:16 stylized 3D NPR cel-shaded educational diorama, elevated front 3/4 establishing shot on a warm honey wood-plank table (#D5985B, #AA6C33) with dark seams and elliptical knots (#582B0A). Centered enclosure: {{ENCLOSURE_STAGE_B}} framed in clean slate-blue trim (#5483A3, shadow #2F5978) with crisp diagonal translucent cream glass reflection strips (#F4E4CD). Inside: {{PROPER_OR_MISTAKE_SETUP}}, featuring {{SPECIES_DESCRIPTION}} ({{SPECIES_HEX_COLORS}}). Background: cream-sage botanical wallpaper (#A6A08D) with faint leaf stems and a bright sunlit garden window with white picket fence (#C3BEA8). Flat 2-tone stepped cel-shading, uniform 3px dark ink outlines (#140703), clean deep focus, uncluttered top and bottom margins, no text, no watermark. --ar 9:16 --v 7 --s 350 --sref [ANCHOR_WILD]
```

### Ảnh neo C — `ANCHOR_PLATE` (Sân khấu đĩa sứ trắng giải thích khoa học/giải phẫu)
```text
Vertical 9:16 stylized 3D NPR cel-shaded educational diorama, top-down macro shot centered on a clean cream-white double-rimmed ceramic plate (or shallow white rimmed glass dish for aquatics) resting on a warm honey wood-plank table (#D5985B, #582B0A). Top corner peeks a spiral-bound field sketchbook with faint pencil line art and a yellow pencil. Center hero: {{ANATOMY_STAGE_C}} showing accurate biology ({{ANATOMY_HIGHLIGHT_COLOR}}). Flat 2-tone stepped cel-shading, uniform 3px dark charcoal-brown ink outlines (#140703), bright even daylight, clean deep focus, zero text, zero arrows, zero numbers (added in post), uncluttered top and bottom margins. --ar 9:16 --v 7 --s 350 --sref [ANCHOR_WILD]
```

---

## 3. Template biến cố & giải pháp (Sân khấu B)

### Cảnh sai lầm / tác nhân gây hại (`MISTAKE_PROP`)
```text
Vertical 9:16 stylized 3D NPR cel-shaded educational diorama, front-left 3/4 view of the exact same {{ENCLOSURE_STAGE_B}} on the honey wood table (#D5985B). {{MISTAKE_PROP_ACTION}} affecting {{SPECIES_DESCRIPTION}} inside ({{STRESS_VISUAL_CUE}}). Maintain exact enclosure geometry, glass highlight strips (#F4E4CD), cream-sage wallpaper (#A6A08D), flat 2-tone stepped cel-shading, uniform 3px dark charcoal-brown ink outlines (#140703), crisp deep focus, no text, no watermark. --ar 9:16 --v 7 --s 350 --sref [ANCHOR_ENCLOSURE] --oref [ANCHOR_ENCLOSURE]
```

### Cảnh nâng cấp 4 trụ cột (`PILLAR_SETUP`)
```text
Vertical 9:16 stylized 3D NPR cel-shaded educational diorama, clean elevated 3/4 hero view of the exact same {{ENCLOSURE_STAGE_B}} upgraded with {{PILLAR_PROPS}}. Inside, {{SPECIES_DESCRIPTION}} thrives calmly in the balanced environment with crisp color zone contrast. Flat 2-tone stepped cel-shading, uniform 3px dark ink outlines (#140703), bright even daylight, clean top 15% and bottom 20% safe margins, no text, no watermark. --ar 9:16 --v 7 --s 350 --sref [ANCHOR_ENCLOSURE] --oref [ANCHOR_ENCLOSURE]
```

---

## 4. Template Video Image-to-Video (Kling / Seedance / Veo 3.1 / Runway)

**Nguyên tắc vàng:** *Không mô tả lại bối cảnh đã có trong ảnh đầu vào.* Chỉ mô tả **1 chuyển động camera + 1 hành động cụ thể + lệnh khóa hình học/viền mực**, đặt `Motion Scale` thấp–vừa (`3–5/10`).

### Universal I2V (Kling / Seedance / Runway)
```text
Slow, smooth subtle push-in camera. Inside the frame, {{ONE_CLEAR_ANIMAL_ACTION}} while {{ONE_SUBTLE_PROP_OR_ENV_MOTION}}. Maintain strict source geometry, accurate limb count, flat 2-tone cel-shaded colors, crisp uniform dark charcoal-brown ink outlines, and fixed matte textures. Zero morphing, zero warping, zero flickering outlines, temporal consistency locked.
```

### Veo 3.1 (có gợi ý âm thanh nền)
```text
Smooth {{CAMERA_ANGLE_AND_MOVE}} shot of the stylized 3D cel-shaded educational diorama. {{ONE_CLEAR_ANIMAL_ACTION}} and {{ONE_SUBTLE_PROP_OR_ENV_MOTION}}. Bright even daylight matching the source image, flat stepped cel-shading, fixed dark ink contour lines, zero structural warping or style shift. Audio: {{CONTEXTUAL_FOLEY_SFX}}, quiet warm lo-fi marimba background tone.
```

---

## 5. Template Text-to-3D Mesh đưa vào Blender (Tripo3D / Meshy / Hunyuan3D)

Tốt nhất là sinh ảnh **1 góc trực diện/turnaround nền trắng trơn** trước rồi chọn *Image-to-3D*. Nếu dùng *Text-to-3D*:

### Hero Animal Asset
```text
Stylized 3D game asset of a single cute educational {{SPECIES_EN}}, symmetrical clean silhouette, chunky rounded toy-model proportions, anatomically accurate ({{ANATOMY_COUNT_RULE}}), neutral flat matte base colors ({{SPECIES_HEX_COLORS}}), even studio lighting, plain solid white background, no base pedestal, clean quad-friendly topology, minimal noise, no tiny wispy hairs
```

### Enclosure / Prop Asset
```text
Stylized 3D cartoon educational prop of {{PROP_EN}}, rounded simplified geometry, clean bevels, flat matte toy-like surfaces ({{PROP_HEX_COLORS}}), no printed text or labels, even neutral lighting, plain solid white background, clean watertight mesh
```

Sau khi tải file `.glb`, chạy ngay script [import_clean_glb.py](../scripts/import_clean_glb.py) để căn tâm đáy `Z=0`, chuẩn kích thước mét, giảm lưới hợp lý và thay `Principled BSDF` bằng **Toon Shader + Freestyle** chuẩn Sil 3D.
