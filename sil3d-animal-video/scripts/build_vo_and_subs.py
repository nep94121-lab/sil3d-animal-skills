"""Universal Sil 3D audio + karaoke subtitle generator (.wav, timings.json, .srt, .ass).

Supports:
- Per-shot Vietnamese/multilingual TTS via `edge-tts` with retry backoff (handles WS 1006)
  plus optional per-shot `voice_rate` / `voice_pitch` micro-prosody overrides from storyboard.json.
- Natural breath-pause preservation (140-360 ms comma/period breaths, max_atempo=1.04) instead of
  aggressive 100 ms silence amputation.
- External recorded VO alignment (`--external-vo`) via `faster-whisper` using wave->numpy decode.
- Warm 8-bar multi-chord lo-fi marimba + Rhodes EP + continuous sub-bass + soft brushed shaker/rim
  groove (Fmaj9->Dm9->Bbmaj9->C13sus4 / Fmaj9->Am7->Gm9->C9, 96-100 BPM) with 4.4 kHz warmth LPF,
  -3 dB @ 1.4 kHz vocal-pocket dip, and dynamic envelope sidechain ducking (-4.5 dB under active VO).
- Wooden marimba harmonic "ding!" chimes, soft wooden cork-pop for "Đó là..." anchor beats,
  and subtle pop/whoosh SFX cues from storyboard.json.
- Loudnorm mastering to -14.0 LUFS / -1.0 dBTP (48 kHz stereo).
"""

from __future__ import annotations

import argparse
import asyncio
import json
import math
import os
import subprocess
import wave
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt


def fmt_srt_time(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def fmt_ass_time(sec: float) -> str:
    cs = int(round(max(0.0, sec) * 100))
    h, cs = divmod(cs, 360_000)
    m, cs = divmod(cs, 6_000)
    s, cs = divmod(cs, 100)
    return f"{h:d}:{m:02d}:{s:02d}.{cs:02d}"


def read_wav_float(path: str) -> Tuple[int, np.ndarray]:
    sr, data = wavfile.read(path)
    if data.dtype == np.int16:
        arr = data.astype(np.float32) / 32768.0
    elif data.dtype == np.int32:
        arr = data.astype(np.float32) / 2147483648.0
    else:
        arr = data.astype(np.float32)
    if arr.ndim == 2:
        arr = arr.mean(axis=1)
    return sr, arr


def write_wav_stereo(path: str, sr: int, left: np.ndarray, right: np.ndarray) -> None:
    stereo = np.stack([left, right], axis=1)
    stereo = np.clip(stereo, -0.999, 0.999)
    wavfile.write(path, sr, (stereo * 32767.0).astype(np.int16))


async def synth_edge_tts_with_retry(
    text: str, out_mp3: str, voice: str, rate: str, pitch: str, retries: int = 4
) -> List[Dict]:
    import edge_tts

    last_err = None
    for attempt in range(1, retries + 1):
        try:
            words: List[Dict] = []
            comm = edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch)
            with open(out_mp3, "wb") as f:
                async for chunk in comm.stream():
                    if chunk["type"] == "audio":
                        f.write(chunk["data"])
                    elif chunk["type"] == "WordBoundary":
                        start_s = chunk["offset"] / 10_000_000.0
                        dur_s = chunk["duration"] / 10_000_000.0
                        words.append({"word": chunk["text"], "start_s": start_s, "end_s": start_s + dur_s})
            if os.path.exists(out_mp3) and os.path.getsize(out_mp3) > 512:
                return words
        except Exception as e:
            last_err = e
            await asyncio.sleep(0.8 * attempt)
    raise RuntimeError(f"edge-tts failed after {retries} attempts for {text[:32]!r}: {last_err}")


def mp3_to_48k_wav(mp3_path: str, wav_path: str, sr: int = 48000, atempo: float = 1.0) -> None:
    cmd = ["ffmpeg", "-y", "-i", mp3_path]
    if abs(atempo - 1.0) > 1e-3:
        cmd += ["-af", f"atempo={atempo:.4f}"]
    cmd += ["-ac", "1", "-ar", str(sr), wav_path]
    subprocess.run(cmd, check=True, capture_output=True)


def preserve_natural_pauses(
    arr: np.ndarray,
    sr: int,
    silence_db: float = -40.0,
    min_keep_pause_s: float = 0.14,
    max_pause_s: float = 0.36,
    trim_edge_pad_s: float = 0.03,
) -> Tuple[np.ndarray, float]:
    """Trim dead leading/trailing air while preserving natural comma/period pauses (140-360 ms).

    Unlike aggressive silence compactors that amputate breaths to 100 ms, pauses inside
    [min_keep_pause_s, max_pause_s] are kept verbatim; only runaway internal silences
    exceeding `max_pause_s` are gently capped to `max_pause_s` with 12 ms crossfades.

    Returns (processed_audio, lead_trim_s) so word timestamps stay aligned.
    """
    if len(arr) == 0:
        return arr, 0.0
    thresh = 10.0 ** (silence_db / 20.0)
    win = max(1, int(round(sr * 0.010)))  # 10 ms analysis hop
    n_frames = len(arr) // win
    if n_frames < 4:
        return arr, 0.0

    frames = arr[: n_frames * win].reshape(n_frames, win)
    rms = np.sqrt(np.mean(frames ** 2, axis=1) + 1e-12)
    voiced = rms >= thresh
    if not np.any(voiced):
        return arr, 0.0

    pad_frames = max(1, int(round(trim_edge_pad_s / 0.010)))
    first_v = max(0, int(np.argmax(voiced)) - pad_frames)
    last_v = min(n_frames, n_frames - int(np.argmax(voiced[::-1])) + pad_frames)
    lead_trim_s = (first_v * win) / float(sr)

    trimmed = arr[first_v * win : last_v * win].copy()
    sub_voiced = voiced[first_v:last_v]
    max_pause_frames = max(int(round(max_pause_s / 0.010)), int(round(min_keep_pause_s / 0.010)))

    # Identify only excessive internal silences (> max_pause_s) and cap them gently
    out_chunks: List[np.ndarray] = []
    fade_n = min(int(round(sr * 0.012)), win * 2)
    i = 0
    total_f = len(sub_voiced)
    while i < total_f:
        if sub_voiced[i]:
            j = i
            while j < total_f and sub_voiced[j]:
                j += 1
            out_chunks.append(trimmed[i * win : j * win])
            i = j
        else:
            j = i
            while j < total_f and not sub_voiced[j]:
                j += 1
            run = j - i
            if run <= max_pause_frames:
                out_chunks.append(trimmed[i * win : j * win])
            else:
                keep_left = max_pause_frames // 2
                keep_right = max_pause_frames - keep_left
                seg_l = trimmed[i * win : (i + keep_left) * win].copy()
                seg_r = trimmed[(j - keep_right) * win : j * win].copy()
                if len(seg_l) >= fade_n and len(seg_r) >= fade_n and fade_n > 1:
                    ramp = np.linspace(1.0, 0.0, fade_n, dtype=np.float32)
                    seg_l[-fade_n:] *= ramp
                    seg_r[:fade_n] *= (1.0 - ramp)
                out_chunks.append(seg_l)
                out_chunks.append(seg_r)
            i = j

    if not out_chunks:
        return trimmed, lead_trim_s
    return np.concatenate(out_chunks).astype(np.float32), lead_trim_s


def _midi_hz(midi_note: float) -> float:
    return 440.0 * (2.0 ** ((midi_note - 69.0) / 12.0))


def _biquad_peaking_sos(f0: float, gain_db: float, q_val: float, sr: int) -> np.ndarray:
    a_lin = 10.0 ** (gain_db / 40.0)
    w0 = 2.0 * math.pi * f0 / float(sr)
    cos_w0 = math.cos(w0)
    alpha = math.sin(w0) / (2.0 * max(0.1, q_val))
    b0 = 1.0 + alpha * a_lin
    b1 = -2.0 * cos_w0
    b2 = 1.0 - alpha * a_lin
    a0 = 1.0 + alpha / a_lin
    a1 = -2.0 * cos_w0
    a2 = 1.0 - alpha / a_lin
    return np.array([[b0 / a0, b1 / a0, b2 / a0, 1.0, a1 / a0, a2 / a0]], dtype=np.float64)


def _add_wood_marimba_note(
    buf: np.ndarray,
    sr: int,
    t0: float,
    freq: float,
    amp: float,
    rng: np.random.Generator,
    dur_s: float = 0.58,
) -> None:
    i0 = int(round(t0 * sr))
    if i0 < 0 or i0 >= len(buf):
        return
    ln = min(int(round(dur_s * sr)), len(buf) - i0)
    if ln <= 4:
        return
    lt = np.arange(ln, dtype=np.float32) / float(sr)
    atk = np.minimum(lt / 0.004, 1.0)
    # Realistic wooden marimba bar partials: 1.0*f0, 2.0*f0 (soft body), 3.98*f0 (woody overtone)
    sig = (
        0.72 * np.sin(2.0 * math.pi * freq * lt) * np.exp(-lt * 6.0)
        + 0.12 * np.sin(2.0 * math.pi * 2.0 * freq * lt) * np.exp(-lt * 11.0)
        + 0.18 * np.sin(2.0 * math.pi * 3.98 * freq * lt) * np.exp(-lt * 26.0)
    )
    # 4 ms mallet click burst (filtered around 900-2400 Hz)
    m_len = min(int(round(0.008 * sr)), ln)
    if m_len >= 8:
        mallet_noise = rng.normal(0.0, 1.0, m_len).astype(np.float32)
        sos_m = butter(2, [900.0 / (0.5 * sr), 2400.0 / (0.5 * sr)], btype="band", output="sos")
        mallet_f = sosfilt(sos_m, mallet_noise).astype(np.float32)
        m_env = np.exp(-np.arange(m_len, dtype=np.float32) / max(1.0, 0.0018 * sr))
        sig[:m_len] += 0.22 * mallet_f * m_env
    buf[i0 : i0 + ln] += (sig * atk * amp).astype(np.float32)


def _add_rhodes_chord(
    buf: np.ndarray,
    sr: int,
    t0: float,
    midi_notes: Sequence[int],
    dur_s: float,
    amp: float,
) -> None:
    i0 = int(round(t0 * sr))
    if i0 < 0 or i0 >= len(buf):
        return
    ln = min(int(round((dur_s + 0.22) * sr)), len(buf) - i0)
    if ln <= 16:
        return
    lt = np.arange(ln, dtype=np.float32) / float(sr)
    # Warm sustained envelope: 35 ms attack, gentle sustain, 220 ms release
    atk = np.minimum(lt / 0.035, 1.0)
    rel_start = max(0.05, dur_s)
    rel = np.where(lt <= rel_start, np.exp(-(lt * 0.45)), np.exp(-(rel_start * 0.45)) * np.exp(-(lt - rel_start) / 0.095))
    trem = 1.0 - 0.12 * 0.5 * (1.0 - np.cos(2.0 * math.pi * 2.2 * lt))

    chord = np.zeros(ln, dtype=np.float32)
    detune_ratio = 2.0 ** (2.5 / 1200.0)  # +/- 2.5 cents warm chorus
    for idx, m in enumerate(midi_notes):
        f0 = _midi_hz(m)
        f_det = f0 * (detune_ratio if idx % 2 == 0 else (1.0 / detune_ratio))
        tine = 0.07 * np.sin(2.0 * math.pi * 3.0 * f0 * lt) * np.exp(-lt * 8.5)
        body = (
            0.55 * np.sin(2.0 * math.pi * f0 * lt)
            + 0.30 * np.sin(2.0 * math.pi * f_det * lt)
            + 0.15 * np.sin(2.0 * math.pi * 2.0 * f0 * lt) * np.exp(-lt * 2.2)
            + tine
        )
        chord += body.astype(np.float32)
    chord /= max(1.0, math.sqrt(len(midi_notes)))
    buf[i0 : i0 + ln] += (chord * atk * rel * trem * amp).astype(np.float32)


def _add_warm_sub_bass(
    buf: np.ndarray,
    sr: int,
    t0: float,
    freq: float,
    dur_s: float,
    amp: float,
) -> None:
    i0 = int(round(t0 * sr))
    if i0 < 0 or i0 >= len(buf):
        return
    ln = min(int(round(dur_s * sr)), len(buf) - i0)
    if ln <= 16:
        return
    lt = np.arange(ln, dtype=np.float32) / float(sr)
    # Continuous sustained warm bass (holds 80-90% of note length instead of vanishing quickly)
    atk = np.minimum(lt / 0.018, 1.0)
    tail_s = min(0.14, dur_s * 0.20)
    rel = np.minimum(np.maximum((dur_s - lt) / max(1e-4, tail_s), 0.0), 1.0)
    sustain_decay = np.exp(-lt / 1.55)
    # Fundamental sine + 22% soft triangle-like odd harmonics + gentle 2nd harmonic warmth
    phase = 2.0 * math.pi * freq * lt
    tri_soft = (2.0 / math.pi) * np.arcsin(np.sin(phase))
    sig = 0.78 * np.sin(phase) + 0.22 * tri_soft + 0.12 * np.sin(2.0 * phase)
    sos_b = butter(2, 240.0 / (0.5 * sr), btype="low", output="sos")
    sig_f = sosfilt(sos_b, sig).astype(np.float32)
    buf[i0 : i0 + ln] += (sig_f * atk * rel * sustain_decay * amp).astype(np.float32)


def _add_brushed_shaker(
    buf: np.ndarray,
    sr: int,
    t0: float,
    amp: float,
    rng: np.random.Generator,
    sos_shaker: np.ndarray,
) -> None:
    i0 = int(round(t0 * sr))
    if i0 < 0 or i0 >= len(buf):
        return
    ln = min(int(round(0.075 * sr)), len(buf) - i0)
    if ln <= 8:
        return
    lt = np.arange(ln, dtype=np.float32) / float(sr)
    noise = rng.normal(0.0, 1.0, ln).astype(np.float32)
    filt = sosfilt(sos_shaker, noise).astype(np.float32)
    env = np.minimum(lt / 0.006, 1.0) * np.exp(-lt / 0.032)
    buf[i0 : i0 + ln] += (filt * env * amp).astype(np.float32)


def _add_wood_rim(
    buf: np.ndarray,
    sr: int,
    t0: float,
    amp: float,
    rng: np.random.Generator,
    sos_rim: np.ndarray,
) -> None:
    i0 = int(round(t0 * sr))
    if i0 < 0 or i0 >= len(buf):
        return
    ln = min(int(round(0.045 * sr)), len(buf) - i0)
    if ln <= 8:
        return
    lt = np.arange(ln, dtype=np.float32) / float(sr)
    noise = rng.normal(0.0, 1.0, ln).astype(np.float32)
    wood = sosfilt(sos_rim, noise).astype(np.float32)
    knock = 0.55 * np.sin(2.0 * math.pi * 880.0 * lt) + 0.35 * np.sin(2.0 * math.pi * 1340.0 * lt)
    env = np.minimum(lt / 0.0015, 1.0) * np.exp(-lt / 0.015)
    buf[i0 : i0 + ln] += ((0.65 * wood + 0.35 * knock) * env * amp).astype(np.float32)


def _add_soft_kick(buf: np.ndarray, sr: int, t0: float, amp: float) -> None:
    i0 = int(round(t0 * sr))
    if i0 < 0 or i0 >= len(buf):
        return
    ln = min(int(round(0.16 * sr)), len(buf) - i0)
    if ln <= 8:
        return
    lt = np.arange(ln, dtype=np.float32) / float(sr)
    freq = 48.0 + 47.0 * np.exp(-lt * 26.0)
    phase = 2.0 * math.pi * np.cumsum(freq) / float(sr)
    env = np.minimum(lt / 0.004, 1.0) * np.exp(-lt * 16.0)
    buf[i0 : i0 + ln] += (np.sin(phase) * env * amp).astype(np.float32)


def synthesize_marimba_bgm(duration_s: float, sr: int = 48000, bpm: int = 98) -> np.ndarray:
    """Warm 8-bar multi-chord lo-fi marimba + Rhodes EP + sub-bass + brushed shaker/rim groove.

    Progression (F major, 96-100 BPM):
      Bars 1-4 (Section A): Fmaj9 -> Dm9 -> Bbmaj9 -> C13sus4
      Bars 5-8 (Section B): Fmaj9 -> Am7 -> Gm9    -> C9
    Subsequent 8-bar cycles introduce chord-inversion shifts and syncopated marimba counter-melodies
    so no two 4-bar or 8-bar sections are bit-identical.
    EQ chain: HPF 55 Hz -> Warm +2 dB @ 180 Hz -> Vocal-pocket dip -3 dB @ 1.4 kHz -> LPF 4.4 kHz.
    """
    n = int(round(duration_s * sr))
    if n <= 0:
        return np.zeros(0, dtype=np.float32)

    out = np.zeros(n, dtype=np.float32)
    beat_s = 60.0 / float(max(60, min(140, bpm)))
    bar_s = beat_s * 4.0
    n_bars = int(math.ceil(duration_s / bar_s)) + 1

    # 8-bar F major progression: (name, bass_midi, bass_5th_midi, pad_midi_list, marimba_scale_midi)
    chords_8bar = [
        # Section A (Bars 0..3)
        ("Fmaj9",   41, 48, [53, 57, 60, 64, 67], [65, 69, 72, 74, 76, 79]),
        ("Dm9",     38, 45, [50, 53, 57, 60, 64], [62, 65, 69, 72, 74, 76]),
        ("Bbmaj9",  46, 41, [58, 60, 62, 65, 69], [62, 65, 69, 70, 72, 74]),
        ("C13sus4", 36, 43, [55, 58, 62, 65, 69], [60, 65, 67, 70, 72, 74]),
        # Section B (Bars 4..7)
        ("Fmaj9_b", 41, 48, [57, 60, 64, 67, 72], [69, 72, 74, 76, 79, 81]),
        ("Am7",     45, 40, [52, 55, 57, 60, 64], [64, 67, 69, 72, 76, 79]),
        ("Gm9",     43, 38, [50, 53, 55, 58, 62], [62, 65, 67, 70, 74, 77]),
        ("C9",      36, 43, [52, 58, 60, 62, 67], [64, 67, 70, 72, 74, 79]),
    ]

    # Distinct melodic step patterns per section/cycle (8th-note grid 0..7)
    patterns_a = [
        [(0, 0), (1.5, 2), (3, 3), (4.5, 4), (6, 2), (7, 1)],
        [(0, 1), (2, 3), (3.5, 4), (5, 2), (6.5, 0)],
        [(0, 2), (1.5, 4), (3, 5), (4.5, 3), (6, 1), (7, 2)],
        [(0, 3), (2, 2), (3.5, 1), (5, 4), (6.5, 3)],
    ]
    patterns_b = [
        [(0, 4), (1, 3), (2.5, 2), (4, 5), (5.5, 3), (7, 1)],
        [(0, 2), (1.5, 0), (3, 3), (4.5, 5), (6, 4), (7, 2)],
        [(0, 3), (1, 5), (2.5, 4), (4, 2), (5.5, 1), (7, 0)],
        [(0, 1), (1.5, 3), (3, 4), (4.5, 2), (6, 5), (7, 3)],
    ]

    rng = np.random.default_rng(20260405)
    sos_shaker = butter(2, [3200.0 / (0.5 * sr), 7200.0 / (0.5 * sr)], btype="band", output="sos")
    sos_rim = butter(2, [600.0 / (0.5 * sr), 1900.0 / (0.5 * sr)], btype="band", output="sos")

    for bar_idx in range(n_bars):
        bar_t0 = bar_idx * bar_s
        if bar_t0 >= duration_s:
            break
        cycle = bar_idx // 8
        in_8 = bar_idx % 8
        _cname, bass_m, bass_5th, pad_notes, mel_scale = chords_8bar[in_8]

        # Shift pad voicing subtly on odd 8-bar cycles for continuous evolution
        if cycle % 2 == 1:
            pad_voicing = [pad_notes[0] + 12] + pad_notes[1:]
        else:
            pad_voicing = list(pad_notes)

        # Layer 2: Warm Rhodes / Electric Piano Pad holding full bar
        _add_rhodes_chord(out, sr, bar_t0, pad_voicing, dur_s=bar_s * 0.94, amp=0.175)

        # Layer 3: Continuous Sub/Warm Bass on beats 1 and 3 + passing 5th on beat 4.5
        bass_hz = _midi_hz(bass_m)
        bass5_hz = _midi_hz(bass_5th)
        _add_warm_sub_bass(out, sr, bar_t0, bass_hz, dur_s=beat_s * 1.90, amp=0.115)
        _add_warm_sub_bass(out, sr, bar_t0 + beat_s * 2.0, bass_hz, dur_s=beat_s * 1.45, amp=0.100)
        if in_8 % 2 == 1 or cycle > 0:
            _add_warm_sub_bass(out, sr, bar_t0 + beat_s * 3.5, bass5_hz, dur_s=beat_s * 0.52, amp=0.075)

        # Layer 1: Woody Marimba / Kalimba melody + cycle variation
        pat = patterns_a[in_8] if in_8 < 4 else patterns_b[in_8 - 4]
        for step_8, deg in pat:
            # Swing + humanize (+/- 8 ms)
            swing_off = (0.04 * beat_s) if (step_8 % 1.0) > 0.25 else 0.0
            human_s = float(rng.uniform(-0.008, 0.008))
            t_note = max(0.0, bar_t0 + step_8 * (beat_s * 0.5) + swing_off + human_s)
            m_idx = (deg + (cycle % 3)) % len(mel_scale)
            note_midi = mel_scale[m_idx] + (12 if (cycle >= 1 and in_8 >= 4 and step_8 >= 4.0) else 0)
            vel = float(rng.uniform(0.85, 1.15))
            _add_wood_marimba_note(out, sr, t_note, _midi_hz(note_midi), amp=0.225 * vel, rng=rng)

        # Extra syncopated kalimba counter-sparkle on cycle >= 1
        if cycle >= 1:
            extra_steps = [(2.5, 5), (5.5, 4)] if (bar_idx % 2 == 0) else [(1.0, 4), (6.5, 5)]
            for estep, edeg in extra_steps:
                t_ex = bar_t0 + estep * (beat_s * 0.5) + float(rng.uniform(-0.006, 0.006))
                _add_wood_marimba_note(
                    out, sr, t_ex, _midi_hz(mel_scale[edeg % len(mel_scale)] + 12), amp=0.115, rng=rng, dur_s=0.38
                )

        # Layer 4: Soft Brushed Shaker (56% swing 8ths) + Warm Wood Rim (beats 2 & 4) + Soft Kick (1 & 3)
        for s8 in range(8):
            swing = (0.06 * beat_s) if (s8 % 2 == 1) else 0.0
            t_sh = bar_t0 + s8 * (beat_s * 0.5) + swing + float(rng.uniform(-0.004, 0.004))
            sh_amp = (0.068 if s8 % 2 == 0 else 0.042) * (1.12 if in_8 >= 4 else 1.0)
            _add_brushed_shaker(out, sr, t_sh, amp=sh_amp, rng=rng, sos_shaker=sos_shaker)

        for rim_beat in (1.0, 3.0):
            t_rim = bar_t0 + rim_beat * beat_s + float(rng.uniform(-0.005, 0.005))
            _add_wood_rim(out, sr, t_rim, amp=0.095, rng=rng, sos_rim=sos_rim)
        if in_8 in (3, 7):
            # Subtle turnaround rim ghost note on beat 4.5
            _add_wood_rim(out, sr, bar_t0 + 3.5 * beat_s, amp=0.055, rng=rng, sos_rim=sos_rim)

        _add_soft_kick(out, sr, bar_t0, amp=0.055)
        _add_soft_kick(out, sr, bar_t0 + 2.0 * beat_s, amp=0.045)

    # Master BGM EQ: HPF 55 Hz -> Warm +2 dB @ 180 Hz -> Vocal Pocket -3 dB @ 1.4 kHz -> LPF 4.4 kHz
    sos_hpf = butter(2, 55.0 / (0.5 * sr), btype="high", output="sos")
    sos_warm = _biquad_peaking_sos(180.0, +2.0, 0.85, sr)
    sos_pocket = _biquad_peaking_sos(1400.0, -3.0, 1.0, sr)
    sos_lpf = butter(2, 4400.0 / (0.5 * sr), btype="low", output="sos")

    shaped = sosfilt(sos_hpf, out.astype(np.float64))
    shaped = sosfilt(sos_warm, shaped)
    shaped = sosfilt(sos_pocket, shaped)
    shaped = sosfilt(sos_lpf, shaped).astype(np.float32)

    # Normalize cleanly with headroom (zero clipping)
    peak = float(np.max(np.abs(shaped)) + 1e-9)
    if peak > 0.78:
        shaped *= 0.78 / peak

    fade_in = min(int(0.25 * sr), n)
    fade_out = min(int(0.50 * sr), n)
    if fade_in > 0:
        shaped[:fade_in] *= np.linspace(0.0, 1.0, fade_in, dtype=np.float32)
    if fade_out > 0:
        shaped[-fade_out:] *= np.linspace(1.0, 0.0, fade_out, dtype=np.float32)
    return shaped


def apply_sidechain_ducking(
    bgm: np.ndarray,
    vo: np.ndarray,
    sr: int,
    base_bgm_db: float = -19.0,
    duck_db: float = 4.5,
    attack_ms: float = 25.0,
    release_ms: float = 320.0,
) -> np.ndarray:
    """Level-match BGM under active VO and apply smooth envelope sidechain ducking.

    During active VO, BGM sits at `base_bgm_db` below active VO RMS; during natural VO pauses,
    BGM smoothly blooms up by `+duck_db` (attack 25 ms, release 320 ms).
    """
    n = min(len(bgm), len(vo))
    if n <= 0:
        return bgm.copy()
    hop = max(1, int(round(sr * 0.005)))  # 5 ms envelope hops
    n_hops = max(1, (n + hop - 1) // hop)
    hop_rms = np.zeros(n_hops, dtype=np.float32)
    for idx in range(n_hops):
        s0 = idx * hop
        s1 = min(n, s0 + hop)
        seg = vo[s0:s1]
        hop_rms[idx] = float(np.sqrt(np.mean(seg ** 2) + 1e-12))

    # Measure active VO RMS (ignore silent hops)
    active_mask = hop_rms > 0.012
    active_vo_rms = float(np.sqrt(np.mean(hop_rms[active_mask] ** 2))) if np.any(active_mask) else float(np.sqrt(np.mean(vo ** 2)) + 1e-8)
    bgm_rms = float(np.sqrt(np.mean(bgm[:n] ** 2)) + 1e-8)

    # Calibrate un-ducked BGM to `base_bgm_db + duck_db` so ducked active level hits `base_bgm_db`
    gap_target_rms = active_vo_rms * (10.0 ** ((base_bgm_db + duck_db) / 20.0))
    scaled = bgm.astype(np.float32) * (gap_target_rms / bgm_rms)

    # Smooth asymmetric attack/release follower on 5 ms hop envelope
    dt = hop / float(sr)
    a_att = 1.0 - math.exp(-dt / max(1e-4, attack_ms / 1000.0))
    a_rel = 1.0 - math.exp(-dt / max(1e-4, release_ms / 1000.0))
    env = np.zeros(n_hops, dtype=np.float32)
    cur = 0.0
    for idx in range(n_hops):
        x = float(hop_rms[idx])
        cur += (a_att if x > cur else a_rel) * (x - cur)
        env[idx] = cur

    lo = active_vo_rms * 0.08
    hi = active_vo_rms * 0.38
    duck_amt = np.clip((env - lo) / max(1e-6, hi - lo), 0.0, 1.0)
    gain_hops = (10.0 ** ((-duck_db * duck_amt) / 20.0)).astype(np.float32)

    hop_centers = np.minimum(np.arange(n_hops, dtype=np.float32) * hop + hop * 0.5, float(n - 1))
    sample_idx = np.arange(n, dtype=np.float32)
    gain_curve = np.interp(sample_idx, hop_centers, gain_hops).astype(np.float32)

    out = scaled.copy()
    out[:n] *= gain_curve
    return out


def add_chime_ding(buf: np.ndarray, sr: int, t_s: float, gain: float = 0.14) -> None:
    """Warm 2-note wooden marimba harmonic interval (F5->C6) for pillar/solution highlights."""
    rng = np.random.default_rng(int(round(max(0.0, t_s) * 1000)) + 19)
    _add_wood_marimba_note(buf, sr, t_s, 698.46, amp=gain * 0.85, rng=rng, dur_s=0.45)
    _add_wood_marimba_note(buf, sr, t_s + 0.085, 1046.50, amp=gain, rng=rng, dur_s=0.55)


def add_cork_pop(buf: np.ndarray, sr: int, t_s: float, gain: float = 0.11) -> None:
    """Gentle wooden cork-pop (220->460 Hz, 45 ms decay) for 'Đó là...' anchor beats."""
    i0 = int(round(t_s * sr))
    if i0 < 0 or i0 >= len(buf):
        return
    ln = min(int(round(0.11 * sr)), len(buf) - i0)
    if ln <= 8:
        return
    lt = np.arange(ln, dtype=np.float32) / float(sr)
    # Upward pitch sweep 220 -> 460 Hz characteristic of a soft hollow wooden cork pop
    freq = 460.0 - 240.0 * np.exp(-lt * 46.0)
    phase = 2.0 * math.pi * np.cumsum(freq) / float(sr)
    env = np.minimum(lt / 0.003, 1.0) * np.exp(-lt / 0.045)
    rng = np.random.default_rng(int(round(max(0.0, t_s) * 1000)) + 41)
    air = rng.normal(0.0, 1.0, ln).astype(np.float32)
    sos_pop = butter(2, [400.0 / (0.5 * sr), 1800.0 / (0.5 * sr)], btype="band", output="sos")
    wood_air = sosfilt(sos_pop, air).astype(np.float32) * np.exp(-lt / 0.012)
    sig = 0.82 * np.sin(phase) + 0.14 * np.sin(2.0 * phase) * np.exp(-lt / 0.018) + 0.18 * wood_air
    buf[i0 : i0 + ln] += (sig * env * gain).astype(np.float32)


def add_soft_pop(buf: np.ndarray, sr: int, t_s: float, gain: float = 0.10) -> None:
    i0 = int(round(t_s * sr))
    if i0 < 0 or i0 >= len(buf):
        return
    ln = min(int(0.09 * sr), len(buf) - i0)
    lt = np.arange(ln, dtype=np.float32) / sr
    freq = 280.0 + 360.0 * np.exp(-lt * 28.0)
    phase = 2 * math.pi * np.cumsum(freq) / sr
    env = np.minimum(lt / 0.004, 1.0) * np.exp(-lt * 32.0)
    buf[i0 : i0 + ln] += (np.sin(phase) * env * gain).astype(np.float32)


def add_soft_whoosh(buf: np.ndarray, sr: int, t_s: float, gain: float = 0.06) -> None:
    i0 = int(round(t_s * sr))
    if i0 < 0 or i0 >= len(buf):
        return
    ln = min(int(0.22 * sr), len(buf) - i0)
    rng = np.random.default_rng(int(t_s * 1000) + 7)
    noise = rng.normal(0.0, 1.0, ln).astype(np.float32)
    kernel = np.ones(15, dtype=np.float32) / 15.0
    smooth = np.convolve(noise, kernel, mode="same")
    env = np.sin(np.linspace(0.0, math.pi, ln, dtype=np.float32)) ** 2
    buf[i0 : i0 + ln] += smooth * env * gain


def _find_dola_beat_time(shot_words: List[Dict], t0: float, fallback_s: float) -> float:
    """Locate the start timestamp of 'đó là' inside shot_words if present."""
    for idx in range(len(shot_words) - 1):
        w1 = shot_words[idx]["word"].strip(".,!?:;\"'()").lower()
        w2 = shot_words[idx + 1]["word"].strip(".,!?:;\"'()").lower()
        if w1 == "đó" and w2 == "là":
            return t0 + float(shot_words[idx]["start_s"])
    return fallback_s


def export_srt_and_ass(chunks: List[Dict], srt_path: str, ass_path: str, width: int, height: int, y_center: int) -> None:
    with open(srt_path, "w", encoding="utf-8", newline="\n") as f:
        for idx, c in enumerate(chunks, 1):
            f.write(f"{idx}\n{fmt_srt_time(c['start_s'])} --> {fmt_srt_time(c['end_s'])}\n{c['text']}\n\n")

    margin_v = max(40, height - y_center - 42)
    header = (
        "[Script Info]\n"
        "ScriptType: v4.00+\n"
        f"PlayResX: {width}\n"
        f"PlayResY: {height}\n"
        "WrapStyle: 2\n"
        "ScaledBorderAndShadow: yes\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Sil3D,Be Vietnam Pro ExtraBold,72,&H00FAFBFF,&H0070DAFB,&H00090910,&H00000000,"
        f"-1,0,0,0,100,100,0,0,1,7,1,2,60,60,{margin_v},1\n\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    lines = [header]
    for c in chunks:
        words = c.get("words") or []
        if words:
            k_parts = []
            for w in words:
                cs = max(1, int(round((w["end_s"] - w["start_s"]) * 100)))
                k_parts.append(f"{{\\kf{cs}}}{w['word']}")
            txt = " ".join(k_parts)
        else:
            txt = c["text"]
        lines.append(f"Dialogue: 0,{fmt_ass_time(c['start_s'])},{fmt_ass_time(c['end_s'])},Sil3D,,0,0,0,,{txt}\n")
    with open(ass_path, "w", encoding="utf-8", newline="\n") as f:
        f.writelines(lines)


def align_external_vo_with_whisper(wav_path: str, language: str = "vi") -> List[Dict]:
    from faster_whisper import WhisperModel

    with wave.open(wav_path, "rb") as wf:
        sr = wf.getframerate()
        raw = wf.readframes(wf.getnframes())
        audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if sr != 16000:
        tmp16 = wav_path + ".16k.wav"
        subprocess.run(["ffmpeg", "-y", "-i", wav_path, "-ac", "1", "-ar", "16000", tmp16], check=True, capture_output=True)
        with wave.open(tmp16, "rb") as wf:
            raw = wf.readframes(wf.getnframes())
            audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        os.remove(tmp16)

    model = WhisperModel("small", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(audio, language=language, word_timestamps=True)
    words = []
    for s in segments:
        for w in (s.words or []):
            words.append({"word": w.word.strip(), "start_s": round(w.start, 3), "end_s": round(w.end, 3)})
    return words


def chunk_words(words: List[Dict], max_words: int = 2) -> List[Dict]:
    chunks = []
    for i in range(0, len(words), max_words):
        grp = words[i : i + max_words]
        chunks.append({
            "text": " ".join(w["word"] for w in grp).lower(),
            "start_s": round(grp[0]["start_s"], 3),
            "end_s": round(grp[-1]["end_s"], 3),
            "words": grp,
        })
    return chunks


def parse_tts_rate_pct(rate_val: object) -> float:
    """Parse an edge-tts rate string (e.g. '+10%', '-2%', '+0%') or numeric percentage into float."""
    if isinstance(rate_val, (int, float)):
        return float(rate_val)
    s = str(rate_val).strip().rstrip("%").strip()
    return float(s) if s else 0.0


def validate_uniform_tts_rates(
    shot_rates_pct: Sequence[float],
    shot_atempos: Sequence[float],
    max_rate_pct: float = 14.0,
    max_spread_pct: float = 4.0,
    max_atempo: float = 1.03,
) -> Dict[str, object]:
    """Enforce Law #4: Uniform Voice Speed & Calm Outro (`P0 VOICE_RATE_DRIFT / OUTRO_SPEEDUP`).

    Checks:
      - max_tts_rate_pct <= max_rate_pct (default +14%)
      - rate_spread_pct = max - min <= max_spread_pct (default 4%)
      - max(shot_atempos) <= max_atempo (default 1.03)
      - outro_rate_pct <= median_rate_pct (ending beat MUST NOT speed up)
      - outro_atempo <= 1.00 (ending beat MUST NOT apply speed-up atempo)

    Returns a structured dict suitable for direct logging into `audio_qc_report.json`.
    """
    rates = [parse_tts_rate_pct(r) for r in shot_rates_pct]
    atempos = [float(a) for a in shot_atempos]
    if not rates or not atempos:
        return {
            "pass": False,
            "violations": ["EMPTY_SHOT_LIST: shot_rates_pct and shot_atempos must be non-empty"],
            "min_tts_rate_pct": 0.0,
            "max_tts_rate_pct": 0.0,
            "rate_spread_pct": 0.0,
            "median_rate_pct": 0.0,
            "outro_rate_pct": 0.0,
            "outro_atempo": 1.0,
        }

    min_r = float(min(rates))
    max_r = float(max(rates))
    spread = round(max_r - min_r, 4)
    median_r = float(np.median(np.array(rates, dtype=np.float64)))
    outro_r = float(rates[-1])
    max_at = float(max(atempos))
    outro_at = float(atempos[-1])

    violations: List[str] = []
    if max_r > max_rate_pct + 1e-6:
        violations.append(f"P0 VOICE_RATE_DRIFT: max_tts_rate_pct={max_r:+.2f}% > +{max_rate_pct:.2f}%")
    if spread > max_spread_pct + 1e-6:
        violations.append(f"P0 VOICE_RATE_DRIFT: rate_spread_pct={spread:.2f}% > {max_spread_pct:.2f}%")
    if max_at > max_atempo + 1e-6:
        violations.append(f"P0 VOICE_RATE_DRIFT: max_atempo={max_at:.4f} > {max_atempo:.4f}")
    if outro_r > median_r + 1e-6:
        violations.append(f"P0 OUTRO_SPEEDUP: outro_rate_pct={outro_r:+.2f}% > median_rate_pct={median_r:+.2f}%")
    if outro_at > 1.0 + 1e-6:
        violations.append(f"P0 OUTRO_SPEEDUP: outro_atempo={outro_at:.4f} > 1.0000")

    return {
        "pass": len(violations) == 0,
        "violations": violations,
        "min_tts_rate_pct": round(min_r, 3),
        "max_tts_rate_pct": round(max_r, 3),
        "rate_spread_pct": round(spread, 3),
        "median_rate_pct": round(median_r, 3),
        "outro_rate_pct": round(outro_r, 3),
        "outro_atempo": round(outro_at, 4),
    }


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--storyboard", required=True)
    p.add_argument("--out-dir", required=True)
    p.add_argument("--voice", default="")
    p.add_argument("--rate", default="")
    p.add_argument("--pitch", default="")
    p.add_argument("--bgm-db", type=float, default=-19.0)
    p.add_argument("--duck-db", type=float, default=4.5)
    p.add_argument("--max-atempo", type=float, default=1.03)
    p.add_argument("--target-lufs", type=float, default=-14.0)
    p.add_argument("--external-vo", default="", help="Optional recorded mono WAV path")
    args = p.parse_args()

    with open(args.storyboard, "r", encoding="utf-8") as f:
        sb = json.load(f)

    os.makedirs(args.out_dir, exist_ok=True)
    seg_dir = os.path.join(args.out_dir, "segments")
    os.makedirs(seg_dir, exist_ok=True)

    meta = sb["meta"]
    sr = 48000
    duration_s = float(meta["duration_s"])
    n_samples = int(round(duration_s * sr))
    vo_buf = np.zeros(n_samples, dtype=np.float32)
    sfx_buf = np.zeros(n_samples, dtype=np.float32)

    voice_cfg = sb.get("voice", {})
    voice = args.voice or voice_cfg.get("edge_voice", "vi-VN-NamMinhNeural")
    default_rate = args.rate or voice_cfg.get("rate", "+0%")
    default_pitch = args.pitch or voice_cfg.get("pitch", "+0Hz")
    lang = sb.get("channel", {}).get("language", "vi")

    all_words: List[Dict] = []
    shot_rates_pct: List[float] = []
    shot_atempos: List[float] = []
    if args.external_vo:
        ext_48 = os.path.join(args.out_dir, "vo_ext_48k.wav")
        mp3_to_48k_wav(args.external_vo, ext_48, sr=sr)
        _, arr = read_wav_float(ext_48)
        ln = min(len(arr), n_samples)
        vo_buf[:ln] = arr[:ln]
        all_words = align_external_vo_with_whisper(ext_48, language=lang)
        tts_engine = "external_vo+faster_whisper"
    else:
        for shot in sb["shots"]:
            seg_text = shot.get("narration_segment", "").strip()
            if not seg_text:
                continue
            sid = shot["id"]
            shot_rate = shot.get("voice_rate") or default_rate
            shot_pitch = shot.get("voice_pitch") or default_pitch
            mp3_p = os.path.join(seg_dir, f"shot_{sid:02d}_raw.mp3")
            wav_p = os.path.join(seg_dir, f"shot_{sid:02d}_48k.wav")
            shot_words = asyncio.run(synth_edge_tts_with_retry(seg_text, mp3_p, voice, shot_rate, shot_pitch))
            mp3_to_48k_wav(mp3_p, wav_p, sr=sr)
            _, raw_arr = read_wav_float(wav_p)
            # Preserve natural comma/period pauses (140-360 ms); never amputate to 100 ms
            arr, lead_trim_s = preserve_natural_pauses(raw_arr, sr, min_keep_pause_s=0.14, max_pause_s=0.36)

            slot_dur = max(0.3, float(shot["end_s"]) - float(shot["start_s"]) - 0.12)
            actual_dur = len(arr) / float(sr)
            tempo_applied = 1.0
            if actual_dur > slot_dur and args.max_atempo > 1.0:
                tempo_applied = min(float(args.max_atempo), actual_dur / slot_dur)
                if tempo_applied > 1.005:
                    wav_fit_p = os.path.join(seg_dir, f"shot_{sid:02d}_fit.wav")
                    mp3_to_48k_wav(mp3_p, wav_fit_p, sr=sr, atempo=tempo_applied)
                    _, raw_fit = read_wav_float(wav_fit_p)
                    arr, lead_trim_s = preserve_natural_pauses(raw_fit, sr, min_keep_pause_s=0.14, max_pause_s=0.36)

            shot_rates_pct.append(parse_tts_rate_pct(shot_rate))
            shot_atempos.append(round(float(tempo_applied), 4))

            t0 = float(shot["start_s"]) + 0.08
            i0 = int(round(t0 * sr))
            ln = min(len(arr), n_samples - i0)
            if ln > 0:
                vo_buf[i0 : i0 + ln] += arr[:ln]
            adj_words: List[Dict] = []
            for w in shot_words:
                ws = max(0.0, (w["start_s"] / tempo_applied) - lead_trim_s)
                we = max(ws + 0.02, (w["end_s"] / tempo_applied) - lead_trim_s)
                w_item = {
                    "word": w["word"],
                    "start_s": round(t0 + ws, 3),
                    "end_s": round(t0 + we, 3),
                    "shot_id": sid,
                }
                all_words.append(w_item)
                adj_words.append({"word": w["word"], "start_s": ws, "end_s": we})

            if shot.get("is_pillar_ding"):
                add_chime_ding(sfx_buf, sr, float(shot["end_s"]) - 0.55)
            if shot.get("is_dola_beat") or ("đó là" in seg_text.lower()):
                dola_t = _find_dola_beat_time(adj_words, t0, float(shot["start_s"]) + 0.35)
                add_cork_pop(sfx_buf, sr, dola_t)
            pill = shot.get("callout_pill")
            if pill and pill.get("text"):
                add_soft_pop(sfx_buf, sr, float(pill.get("start_s", shot["start_s"] + 0.2)))
            if sid > 1 and shot.get("transition_whoosh", True) and shot.get("cut_before", True):
                add_soft_whoosh(sfx_buf, sr, float(shot["start_s"]))
        tts_engine = f"edge-tts ({voice})"

    # Explicit 4-pillar dings & cork pops from audio config if listed
    for dt in sb.get("audio", {}).get("pillar_ding_times_s", []):
        add_chime_ding(sfx_buf, sr, float(dt))
    for ct in sb.get("audio", {}).get("cork_pop_times_s", []):
        add_cork_pop(sfx_buf, sr, float(ct))

    bgm_bpm = int(sb.get("audio", {}).get("bgm_bpm", 98))
    bgm_raw = synthesize_marimba_bgm(duration_s, sr=sr, bpm=bgm_bpm)
    bgm_buf = apply_sidechain_ducking(
        bgm_raw,
        vo_buf,
        sr=sr,
        base_bgm_db=args.bgm_db,
        duck_db=args.duck_db,
        attack_ms=25.0,
        release_ms=320.0,
    )

    raw_mix_p = os.path.join(args.out_dir, "_pre_loudnorm.wav")
    master_p = os.path.join(args.out_dir, "master_audio.wav")
    write_wav_stereo(os.path.join(args.out_dir, "vo_track.wav"), sr, vo_buf, vo_buf)
    write_wav_stereo(os.path.join(args.out_dir, "bgm_track.wav"), sr, bgm_buf, bgm_buf)
    write_wav_stereo(os.path.join(args.out_dir, "sfx_track.wav"), sr, sfx_buf, sfx_buf)
    mix = vo_buf + bgm_buf + sfx_buf
    write_wav_stereo(raw_mix_p, sr, mix, mix)

    subprocess.run(
        [
            "ffmpeg", "-y", "-i", raw_mix_p,
            "-af", f"loudnorm=I={args.target_lufs}:TP=-1.0:LRA=7",
            "-ar", str(sr), "-ac", "2",
            master_p,
        ],
        check=True,
        capture_output=True,
    )
    os.remove(raw_mix_p)

    chunks = chunk_words(all_words, max_words=2)
    timings = {
        "tts_engine": tts_engine,
        "duration_s": duration_s,
        "words": all_words,
        "chunks": chunks,
    }
    timings_p = os.path.join(args.out_dir, "timings.json")
    with open(timings_p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(timings, f, ensure_ascii=False, indent=2)
        f.write("\n")

    y_center = int(sb.get("typography", {}).get("caption", {}).get("y_center_px", 1420))
    srt_p = os.path.join(args.out_dir, "subtitles.srt")
    ass_p = os.path.join(args.out_dir, "subtitles.ass")
    export_srt_and_ass(chunks, srt_p, ass_p, int(meta["width"]), int(meta["height"]), y_center)

    if shot_rates_pct:
        rate_qc = validate_uniform_tts_rates(shot_rates_pct, shot_atempos, max_atempo=float(args.max_atempo))
        qc_p = os.path.join(args.out_dir, "audio_qc_report.json")
        with open(qc_p, "w", encoding="utf-8", newline="\n") as f:
            json.dump({"tts_engine": tts_engine, "duration_s": duration_s, "rate_guardrail": rate_qc}, f, ensure_ascii=False, indent=2)
            f.write("\n")
        if not rate_qc["pass"]:
            print("AUDIO_QC_WARN:", "; ".join(rate_qc["violations"]))

    print(f"AUDIO_DONE: engine={tts_engine} words={len(all_words)} chunks={len(chunks)} master={master_p}")


if __name__ == "__main__":
    main()
