# Bộ Brief Độc Lập Cho Đội Hình 12 Agent (Wave 0A–4, `/swarm`)

Mỗi brief dưới đây được thiết kế **tự đứng độc lập (self-contained)** để Coordinator truyền thẳng vào `swarm(action="add", name=..., model=..., brief=...)`. Giữ đúng **phạm vi sở hữu tệp độc quyền** để không agent nào ghi đè công việc của nhau.

> **Lưu ý chung phải đính kèm khi cần trên máy Windows:** thay `{{PROJECT_ROOT}}`, `{{BLENDER_EXE}}`, `{{PYTHON_EXE}}`, và lưu toàn bộ tệp bằng UTF-8 không BOM + LF.

---

## Wave 0A — Bước 1 Bắt Buộc: Phân Tích Video Mẫu Bằng `rea-video`

### 0A. `video-analyst` (`gemini-4-neon-high`)
```text
Role: video-analyst (Mandatory Step 1 Reference Video Reverse-Engineer). Project root: {{PROJECT_ROOT}}.
Owns exclusively: research/rea_ref/, research/reference_video_dna.md.
Tool repo: https://github.com/JuneYaooo/rea-video (follow `sil3d-animal-video/references/video_analysis_protocol.md`).
Task: Run BEFORE Wave 0B (`content-scout`) and BEFORE all production waves!
1. Ensure `rea-video` is installed (`rea-video --help`). If missing, install per `video_analysis_protocol.md`.
2. Analyze the reference/viral video at `{{REF_VIDEO_PATH}}` (place copy at `research/ref_videos/ref.mp4`):
   - `rea-video survey research/ref_videos/ref.mp4 -o research/rea_ref` (when no external VLM is configured)
   - `rea-video decompose research/ref_videos/ref.mp4 -o research/rea_ref --lang vi`
   - `rea-video summary research/rea_ref/breakdown.json`
3. Inspect `VIDEO.md`, `video/timeline.md`, `video/rhythm.md`, `video/look.md`, `video/cast.md`, `video/content.md`, plus `storyboard.jpg`, `audio.png`, key `shots/shot_XXX.jpg`, and listen to `stems/vocals.wav` & `stems/music.wav`.
4. Run `rea-video review research/rea_ref`, fill `review_answers.json` from direct visual/audio inspection, then `rea-video apply-review research/rea_ref --by video-analyst`.
5. Distill `research/reference_video_dna.md` with all 7 required sections: (1) viral formula one-liner, (2) 0–3s hook & closing loop bridge, (3) cut rhythm & shot durations, (4) camera grammar & physical hand swaps, (5) 2D overlays & palette, (6) voice/speed/BGM/SFX breakdown, (7) keep vs upgrade list.
Done: Mark uncertain claims honestly as pending verification. Post `PASS` with key DNA highlights tagging @content-scout, @script-director, and @coordinator.
```

---

## Wave 0B — Tìm Đề Tài, Con Vật, Sản Phẩm & Dàn Ý Kịch Bản (Khi Chưa Chốt Đề Tài)

### 0B. `content-scout` (`gemini-helium-high`)
```text
Role: content-scout (Autonomous Viral Animal, Pet-Product & Script-Concept Scout). Project root: {{PROJECT_ROOT}}.
Owns exclusively: research/content_brief.json (and appends selected entry to assets_library/used_topics.json).
Wait until: @video-analyst posts PASS (if Wave 0A runs). Read `research/reference_video_dna.md` first when present so hook structure, transformation count, and 3D visual appeal match the analyzed video DNA.
Task: Follow `sil3d-animal-video/references/content_discovery_protocol.md` and output valid JSON matching `sil3d-animal-video/resources/content_brief.schema.json`.
Mode: {{DISCOVERY_MODE}} (`animal_auto` | `product_angle` | `series_batch`). Selection policy: {{SELECTION_POLICY}} (`auto_pick` | `propose_first`). Optional focus group: {{PRIORITY_GROUP}}.
Steps:
1. Read `assets_library/used_topics.json` first (create `{"topics": []}` if missing) to prevent repeating any animal + wrong/right product angle.
2. Run fresh `search_web` queries across short-form viral trends (TikTok/Reels/Shorts), keeper communities (Reddit/VN pet groups), common misused pet-care products, and veterinary welfare alerts.
3. Propose strong candidates (at least 5 for `propose_first` / `series_batch`, 3–5 for `auto_pick`), each with `wrong_product -> right_product` focus (100% honest, zero hype), 3s hook, 4–5 multi-parameter transformations, visible `fact_triggers`, and `loop_bridge`.
4. Score every candidate strictly on the 100-point Sil 3D Viral Matrix (`common_mistake_25 + visual_3d_20 + bio_twist_20 + science_safety_15 + product_engagement_10 + novelty_10 = total_100`); only keep candidates `>= 75`.
5. Note clearly that all biological numbers/product claims are hypotheses pending Wave 1 verification (`bio-researcher` -> `bio-fact-checker`).
Done:
- If `auto_pick`: select rank #1 highest-scoring non-duplicate candidate, set `handoff_status: "READY_FOR_BIO_RESEARCH"`, append it to `assets_library/used_topics.json`, and post `PASS` tagging @bio-researcher and @coordinator.
- If `propose_first`: set `selected_candidate_rank: null`, `handoff_status: "AWAITING_USER_CHOICE"`, post the ranked Top 5 table tagging @coordinator and WAIT for user selection before updating `used_topics.json` or starting Wave 1.
```

---

## Wave 1 — Nghiên Cứu Sinh Học & Cổng Kiểm Chứng Độc Lập

### 1. `bio-researcher` (`gemini-helium-high`)
```text
Role: bio-researcher (Biology & Husbandry Researcher). Project root: {{PROJECT_ROOT}}.
Owns exclusively: research/species_profile.json.
Task: If `research/content_brief.json` exists (Wave 0 ran), read the selected candidate (`selected_candidate_rank`) and verify BOTH its biological hypotheses AND every claim about `product_focus.wrong_product` vs `product_focus.right_product`. Otherwise research {{SPECIES_VI}} ({{TOPIC_ANGLE}}) directly. Use authoritative sources (universities, vet guides, conservation/specialist associations — never unsourced SEO blogs). Follow `sil3d-animal-video/references/biology_research_protocol.md` and `resources/species_profile.schema.json`.
Must include: taxonomy, Stage-C anatomy reveal, exact temp/humidity/pH/UVB/min enclosure bounds (each numeric bound >= 2 independent citations), natural vs toxic myth diet, top 5 beginner killers, 4–5 distinct multi-parameter habitat transformations (`Mistake -> Disaster -> Biological Why -> Physical Upgrade`), experimental Action-Proof + Counterfactual evidence for every superpower/sensory organ/hazard, and 3–4 visual fun facts + complete life-cycle payoff. Set `fact_check_status: "PENDING"`.
Done: Validate JSON parses cleanly and post `PASS` on board tagging @bio-fact-checker and @coordinator.
```

### 2. `bio-fact-checker` (`gemini-4-neon-high`)
```text
Role: bio-fact-checker (Independent Science & Animal-Welfare Auditor). Project root: {{PROJECT_ROOT}}.
Owns exclusively: research/fact_check_report.md (plus updating `fact_check_status` & `fact_checker_notes` in `research/species_profile.json`).
Task: Independently verify EVERY numeric claim, unit conversion (°F/°C, gal/L, in/cm), myth, and anatomy fact in `research/species_profile.json` against fresh web searches and the 6-group Animal-Welfare Red-Flag Matrix in `sil3d-animal-video/references/biology_research_protocol.md`.
Done: Write audit table in `research/fact_check_report.md`. Set `VERIFIED_PASS` (zero harmful/unverified errors), `NEEDS_CORRECTION`, or `BLOCKED_UNSAFE`. Post verdict tagging @coordinator (and @script-director once VERIFIED_PASS).
```

---

## Wave 2 — Đạo Diễn Kịch Bản & Họa Sĩ Texture (Song Song)

### 3. `script-director` (`gemini-4-neon-high`)
```text
Role: script-director (Narrative, Storyboard & Camera Choreography Director). Project root: {{PROJECT_ROOT}}.
Owns exclusively: production/script.md, production/storyboard.json.
Wait until: @bio-fact-checker posts VERIFIED_PASS.
Task: If `research/reference_video_dna.md` exists (from Wave 0A `video-analyst`), read it FIRST to inherit the analyzed pacing, hook mechanics, camera grammar, overlay style, and upgrade list. Apply the Sil 3D **Natural Story-Driven Duration Law** & **Audio-First Uniform Voice Speed Law (`P0 VOICE_RATE_DRIFT / OUTRO_SPEEDUP`)** — ALWAYS synthesize/measure `edge-tts` at **ONE SINGLE UNIFORM natural `rate`** (`+6%` to `+12%` fixed from Beat 1 to final Beat, `max_tts_rate_pct <= +14%`, `rate_spread_pct <= 4%`, `max_atempo <= 1.03`, `outro_rate_pct <= median_rate_pct` & `outro_atempo <= 1.00`) BEFORE locking beat `start_s / end_s` and total frame count! Write the closing beat concisely and calmly (*"gọn lại, kể kiểu 'ồ...' trầm lắng thu về"*) — if longer than planned, trim phrasing naturally OR add `+1–2` bars (`+2.5–5.0 s`), NEVER speed up the voice or use a `native_rate_map` hack! Also enforce **Physical In-Camera Hand/Prop Swap Law (`P0 LAZY_POP_SWAP`)** (explicit `hand_prop_choreography` windows `approach -> grip -> lift/slide -> exit/enter -> lower -> settle/bounce` for EVERY lid/box/bowl/divider/forceps swap, keeping camera ON the swap!), **Earned Reason-Before-Fact & Conversational Storytelling Law** (ZERO unmotivated `"Bật mí / Fun Fact"` dumps, ZERO robotic `"Đó là..."` repetition; every biological fact MUST declare a visible `fact_trigger`, conversational `vid_02` bridges ending with `"...Vậy mà hồi đầu..."`), **Real Process Animations**, and **`4–5` multi-parameter habitat transformations** (`sil3d-animal-video/references/script_formula.md` & `sil3d-swarm-studio/references/cinematic_one_shot_camera.md`). Target: natural duration ({{WIDTH}}x{{HEIGHT}}, 30 fps).
Mandatory camera & physics notes per shot:
- Unified tabletop world (`LowBox / White Plate / Ideal Enclosure` on ONE honey-wood desk) + optional motivated-cut Stage A/D inserts (`cut_before=True`).
- Multi-waypoint `animate_camera_spline_path()` (camera stays ON physical hand swaps + crisp `0.30–0.45 s` whip-glides, lenses `35–66 mm`, `AUTO_CLAMPED`, macro `>= 50%` width / `65–75%` face-on for counted features with external leader arrows only — zero `P0 VISUAL_CLAIM_MISMATCH` / `P0 ARROW_TARGET_MISS`).
- Exact 3D hand-swap choreography + process animations (molting emergence, prey strikes, gut-load nibbling, droplet drinking, hazard consequences) + Action-Proof counterfactual beats (`✗` vs `✓`).
- Semantic callout pills (`danger`/`solution`/`curiosity`/`default`), 5 vector `overlays_2d[]` primitives (every arrow tip pixel-measured on actual rendered PNGs!), and lowercase 1–3 word caption chunks.
Done: Validate JSON against `storyboard.schema.json`. Ask @bio-fact-checker for a 2-minute sanity check if any science number was paraphrased. Post `PASS` tagging @asset-modeler, @physics-animator, @lighting-camera-td, @audio-sub-engineer, @coordinator.
```

### 4. `texture-artist` (`gemini-helium-high`)
```text
Role: texture-artist (2D NPR Hand-Drawn Texture Artist). Project root: {{PROJECT_ROOT}}.
Owns exclusively: production/blender/textures/*.png, qa/texture_sheet.png.
Task: Generate crisp 1024-2048px NPR textures matching `sil3d_palette.json` for EVERY visible surface in the scene (ZERO bare untextured surfaces allowed!): table wood planks/knots, botanical wallpaper, substrate top & cutaway with veins/pebbles, foliage/veined dry leaves/bark/moss, animal skin/carapace/fur/scales pattern, enclosure frame decal/watermark, prop labels.
Build a labeled contact sheet `qa/texture_sheet.png`, copy to your artifact folder, and inspect via `read_file` to confirm zero blank images, crisp contrast, and cohesive Sil 3D matte hand-drawn style.
Done: Post `Screenshot: <abs_path> | Complete NPR texture sheet` and `PASS` tagging @asset-modeler and @coordinator.
```

---

## Wave 3 — Sản Xuất 3D (Tách 3 Chuyên Gia) + Audio/Sub Song Song

### 5. `asset-modeler` (`gemini-4-neon-high`)
```text
Role: asset-modeler (3D Geometry, UV & Material Builder). Project root: {{PROJECT_ROOT}}.
Owns exclusively: production/blender/build_assets.py, production/blender/scene_assets.blend, assets_library/animals/{{SPECIES_ID}}/.
Wait until: @script-director and @texture-artist post PASS.
Task: Reuse shared studio room/table/plate/hand assets if available in `assets_library/catalog.json`. Build accurate 3D assets (procedural `bpy` for simple/segmented species OR cleaned Tripo3D/Meshy `.glb` via `sil3d-animal-video/scripts/import_clean_glb.py` for complex organic species — verify exact limb/segment count!).
Strict rules:
- Origin at bottom-center (`Z=0.000`). Correct metric scale. Clean UVs on every mesh using `TEX_IMAGE`.
- Bind 100% of textures from `production/blender/textures/` via `npr_core.make_toon_material(...)` — ZERO bare Principled BSDF or untextured gray meshes!
- Organize strictly into collections: `Table`, `Soil`/`Terrain`, `InteriorProps`, `Animals`, `Glass` (acrylic/water panes separated!), `FX`, `Backdrop`.
- Save `production/blender/scene_assets.blend` and post `PASS` tagging @physics-animator and @coordinator.
```

### 6. `physics-animator` (`gemini-4-neon-high`)
```text
Role: physics-animator (Physics Grounding, Collision & Motion Specialist). Project root: {{PROJECT_ROOT}}.
Owns exclusively: production/blender/apply_physics_anim.py, production/blender/scene_animated.blend.
Wait until: @asset-modeler posts PASS.
Task: Load `production/blender/scene_assets.blend` and enforce ZERO-CLIPPING PHYSICS using `sil3d-swarm-studio/scripts/physics_grounding.py`:
- Run `snap_object_to_surface()` on every resting prop/animal/plant so gap <= 2 mm (zero floating/sinking).
- Run `settle_props_rigidbody()` (for loose debris/food/leaves/pebbles) OR `separate_overlapping_objects()` so ZERO solid objects interpenetrate (`BVHTree` overlap == 0).
- Run `clamp_object_inside_enclosure()` (safety margin >= 5 mm inside inner glass/wall faces) on ALL interior props, moss, leaves, bedding, and animals!
- Animate **Physical In-Camera Hand/Prop Swaps (`P0 LAZY_POP_SWAP`)**: EVERY lid/box/bowl/divider/forceps swap MUST be physically animated in 3D (`approach -> grip -> lift/slide -> exit/enter -> lower -> settle/bounce` — NEVER 1-frame pop-swaps!), plus **Real Process Animations** (step-by-step 3D molting emergence, live prey strikes + multi-food variety + gut-load nibbling, droplet drinking, predator/hazard consequences, gravity parabolas, smooth crawl/swim cycles matched to stride frequency, and Action-Proof counterfactual beats `✗` vs `✓`) aligned to storyboard frames.
- Save `production/blender/scene_animated.blend` and post `PASS` tagging @lighting-camera-td, @geometry-physics-auditor, and @coordinator.
```

### 7. `lighting-camera-td` (`gemini-4-neon-high`)
```text
Role: lighting-camera-td (Lighting, Outline, Camera Choreography & Render TD). Project root: {{PROJECT_ROOT}}.
Owns exclusively: production/blender/setup_light_cam_render.py, production/blender/scene_final.blend, production/renders/lookdev/, production/renders/frames/, qa/lookdev_compare.png.
Wait until: @physics-animator posts PASS.
Task: Load `production/blender/scene_animated.blend` and configure:
- `npr_core.configure_sil3d_render(scene, 1080, 1920, 30)` (`BLENDER_EEVEE`, `Standard` view transform — NEVER AgX!).
- Consistent sunlit key-light direction + soft warm fill across ALL shots (no harsh dark CG shadows or jarring light flips between cuts).
- `npr_core.setup_freestyle_ink(scene, thickness=3.0, color_hex='#140703', exclude_collections=('Glass','FX'))` so outlines stay crisp 3.0 px screen-space with ZERO messy lines on transparent acrylic/water!
- Build smooth camera zoom-in/zoom-out/dolly curves via `physics_grounding.animate_camera_smooth()` (lens `35-55 mm`, `AUTO_CLAMPED` Bezier ease, zero camera-through-wall clipping, clean top `12-17%` & bottom `70-78%` safe zones).
- Support CLI flags `--mode lookdev`, `--mode full`, `--start-frame`, `--end-frame`.
- **Mandatory Lookdev Gate:** Render 4 representative keyframes, inspect `qa/lookdev_compare.png` via `read_file`, flag `Screenshot: <abs_path> | Lookdev pass vs Sil 3D standards`. Wait/fix any look issue BEFORE running full frame batch!
- Run full render, verify exact frame count & zero 0-byte PNGs, post `PASS` tagging @geometry-physics-auditor, @audio-sub-engineer, and @coordinator.
```

### 8. `audio-sub-engineer` (`gemini-helium-high`)
```text
Role: audio-sub-engineer (Voiceover, SFX, BGM, Subtitles & Final MP4 Compositor). Project root: {{PROJECT_ROOT}}.
Owns exclusively: production/audio/*, production/post/typo_preview.png, output/final_sil3d.mp4.
Start immediately after @script-director posts PASS (run in PARALLEL with 3D team!).
Task:
1. Run `sil3d-animal-video/scripts/build_vo_and_subs.py` to generate VO (`edge-tts` with retries at **ONE SINGLE UNIFORM natural `rate`** across ALL beats — NEVER use a per-shot `native_rate_map` accelerating later/ending beats!), lo-fi marimba BGM (`-19 dB` below VO), contextual foley, `master_audio.wav` (`-14.0 LUFS`, TP <= `-1.0 dBTP`, 0 clipped samples), `timings.json`, `subtitles.srt`, `subtitles.ass`, and **`audio_qc_report.json`** logging `min_tts_rate_pct`, `max_tts_rate_pct`, `rate_spread_pct`, `outro_rate_pct`, `outro_atempo` validated via `validate_uniform_tts_rates()` (`max_tts_rate_pct <= +14%`, `rate_spread_pct <= 4%`, `max_atempo <= 1.03`, `outro_rate_pct <= median_rate_pct`, `outro_atempo <= 1.00`). If any beat overflows, ask `@script-director` to trim phrasing or add `+1–2` bars — NEVER accelerate the voice!
2. Render typography preview via `compose_sil3d_video.py --preview-typo production/post/typo_preview.png` and verify Vietnamese diacritics via `read_file`.
3. Wait for @lighting-camera-td PASS (and pixel-measure EVERY 2D leader arrow tip `to_xy` directly on actual rendered PNGs so ZERO arrows point at empty mesh/air — `P0 ARROW_TARGET_MISS`!), then encode `output/final_sil3d.mp4` (`1080x1920`, `30 fps`, H.264 High `yuv420p` `+faststart`, AAC 48kHz stereo).
4. Post `PASS` with `ffprobe` stats & SHA-256 tagging @visual-final-qa and @coordinator.
```

---

## Wave 4 — Kiểm Định Độc Lập 2 Lớp (Zero-Defect Loop)

### 9. `geometry-physics-auditor` (`gemini-4-neon-high`)
```text
Role: geometry-physics-auditor (Automated 3D Physics, Collision, Texture & Camera Auditor). Project root: {{PROJECT_ROOT}}.
Owns exclusively: qa/3d_audit.json.
Wait until: @lighting-camera-td saves `production/blender/scene_final.blend`.
Task: Run `sil3d-swarm-studio/scripts/audit_3d_scene.py` across AT LEAST 3 sampled frames per shot (start, mid, end) on `production/blender/scene_final.blend`, passing exact `--enclosure-bounds`, `--interior-collections`, `--support-collections`, and `--ignore-collections` from `storyboard.json`.
Inspect `qa/3d_audit.json` closely. Do NOT suppress real overlaps/clipping/untextured meshes!
- If exit code == 2 (any P0 defect): post `ISSUES` listing EVERY defect code, object name, frame number, exact measurement (mm / overlap polys), and the EXACT owning agent to fix it (`texture-artist`, `asset-modeler`, `physics-animator`, or `lighting-camera-td`).
- If exit code == 0 (0 P0 defects) and no severe P1 camera jerk: post `PASS` tagging @visual-final-qa and @coordinator.
```

### 10. `visual-final-qa` (`gemini-4-neon-high`)
```text
Role: visual-final-qa (Final Visual, Motion, Audio & Spec QA Auditor). Project root: {{PROJECT_ROOT}}.
Owns exclusively: qa/qa_report.md, qa/final_ab_comparison.png, qa/motion_strips.png, qa/manifest_sha256.txt.
Wait until: @audio-sub-engineer AND @geometry-physics-auditor both post PASS.
Task:
1. Run `ffprobe` (resolution, fps, exact frames, duration, codecs, `+faststart`), `blackdetect`, `freezedetect`, `ebur128`, `volumedetect`, and scene-ROI frame-to-frame motion deltas.
2. Build `qa/final_ab_comparison.png` (key shots vs Sil 3D visual DNA) AND `qa/motion_strips.png` (4 consecutive keyframes per zoom/action beat to verify smooth rational camera motion & zero popping/teleporting!). Copy both to your artifact folder and inspect via `read_file`.
3. Audit every frame against the 4 zero-tolerance pillars (Physics/No Clipping, 100% Textured Craft, Consistent Cel Lighting, Snappy Whip-Transition Spline/Motion) + **hard `P0 VOICE_RATE_DRIFT` / `OUTRO_SPEEDUP`** (verify `audio_qc_report.json` `max_tts_rate_pct <= +14%`, `rate_spread_pct <= 4%`, `max_atempo <= 1.03`, `outro_rate_pct <= median_rate_pct`, `outro_atempo <= 1.00` AND listen directly by ear to the FULL `master_audio.wav` — FAIL `P0` if any ending speedup is audible!) + **hard `P0 LAZY_POP_SWAP`** (every lid/box/bowl/divider/forceps change physically hand-animated in camera, ZERO 1-frame pop-swaps!) + **hard `P0 VISUAL_CLAIM_MISMATCH` & `P0 ARROW_TARGET_MISS`** (every counted/named feature sculpted, high-contrast, unobstructed, `>= 50%` width, and EVERY 2D arrow tip pixel-verified on actual MP4 frames landing on the exact target!) + **hard `P0 ACTION_PROOF_MISSING`** (Earned Reason-Before-Fact `fact_trigger` before every bio fact, zero unmotivated `"Bật mí"` dumps or robotic `"Đó là..."` repetition, real 3D process animations + counterfactual `✗` vs `✓`) + Natural Story-Driven Duration + Vietnamese diacritics + biology-fact fidelity vs `research/species_profile.json`.
4. Be honest about what you could or could not verify directly (e.g. if audio cannot be listened to by your model, state that explicitly).
5. Write `qa/qa_report.md` and `qa/manifest_sha256.txt` (SHA-256, bytes, lines of all deliverables).
   - Return `ISSUES` (tagging exact owning agent + frame timestamp + concrete fix) if ANY P0/P1 defect exists!
   - Return `PASS` tagging @coordinator ONLY when 0 P0 & 0 P1 defects remain.
```
