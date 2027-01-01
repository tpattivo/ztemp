#!/usr/bin/env python3
"""Procedural upbeat background music for the film (120 BPM, Am-F-C-G).

Layers: warm pad, 8th-note pluck arpeggio, sub bass, kick, hi-hat, clap.
Drum energy follows the run timeline (run/<id>/01_script/timeline.json): lighter on title / reflection / credits.
Pure numpy synthesis (scipy-free), deterministic, no samples or licensing headaches.
"""
import sys
import json
import math
import os
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runlib

ROOT = runlib.ROOT
SR = 48000
BPM = 120.0
BEAT = 60.0 / BPM        # 0.5 s
BAR = BEAT * 4           # 2 s

CHORDS = [
    [110.00, 261.63, 329.63, 440.00],   # Am
    [87.31, 220.00, 261.63, 349.23],    # F
    [130.81, 164.81, 196.00, 261.63],   # C
    [98.00, 246.94, 293.66, 392.00],    # G
]
BASS = [55.00, 43.65, 65.41, 49.00]


def env_ad(n, decay):
    t = np.arange(n) / SR
    return np.exp(-t * decay)


def freq_filter(x, lo=None, hi=None):
    """Zero-phase FFT filter (numpy only; no scipy in the default Python 3.13 env)."""
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    w = np.ones_like(f)
    if hi is not None:
        w *= 1.0 / (1.0 + (f / hi) ** 8)
    if lo is not None:
        w *= 1.0 - 1.0 / (1.0 + (f / lo) ** 8)
    return np.fft.irfft(X * w, n)


def bandpass(x, lo, hi):
    return freq_filter(x, lo=lo, hi=hi)


def lowpass(x, hz, order=2):
    return freq_filter(x, hi=hz)


def highpass(x, hz, order=2):
    return freq_filter(x, lo=hz)


def moving_average(x, w):
    """Edge-padded box average of width w (replaces scipy.ndimage.uniform_filter1d)."""
    pad_l = w // 2
    pad_r = w - 1 - pad_l
    xp = np.pad(x, (pad_l, pad_r), mode="edge")
    cs = np.concatenate(([0.0], np.cumsum(xp)))
    return (cs[w:] - cs[:-w]) / w


def main(argv=None):
    run_id, _rest = runlib.pop_run_arg(list(argv if argv is not None else __import__("sys").argv[1:]))
    rid, p, run_cfg, _script = runlib.load_run(run_id)
    tl = json.load(open(os.path.join(p["01_script"], "timeline.json"), encoding="utf-8"))
    duration = float(tl["duration"])
    total_n = int(math.ceil(duration / BAR) * BAR * SR)
    left = np.zeros(total_n)
    right = np.zeros(total_n)

    num_bars = total_n // int(BAR * SR)
    # per-sample energy curve from the beat map (drums/pad level)
    energy = np.ones(total_n)
    for b in tl["beats"]:
        val = {"B0": 0.55, "B1": 0.85, "B12": 0.30, "B14": 0.80, "B15": 0.15}.get(b["id"], 1.0)
        s = int(b["start"] * SR)
        e = min(total_n, int(b["end"] * SR))
        if e > s:
            energy[s:e] = val
    # smooth energy transitions (0.4 s)
    w = int(0.4 * SR)
    energy = moving_average(energy, w)

    rng = np.random.default_rng(7)
    bar_n = int(BAR * SR)
    for bi in range(num_bars):
        chord = CHORDS[bi % 4]
        bass_note = BASS[bi % 4]
        st = bi * bar_n
        t = np.arange(bar_n) / SR

        # ---- pad (whole bar, slow attack)
        pad_l = np.zeros(bar_n)
        pad_r = np.zeros(bar_n)
        for i, f in enumerate(chord[1:]):
            v = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t + 0.4)
            pad_l += v * 0.055
            pad_r += np.sin(2 * np.pi * (f * (1.003 if i % 2 else 0.997)) * t + 0.6) * 0.055
        penv = np.minimum(1.0, t / 0.25) * np.minimum(1.0, (BAR - t) / 0.35)
        left[st:st + bar_n] += pad_l * penv
        right[st:st + bar_n] += pad_r * penv

        # ---- pluck arpeggio (8th notes)
        pattern = [1, 2, 3, 2, 1, 3, 2, 3]
        step = BEAT / 2
        for si, pi in enumerate(pattern):
            s0 = st + int(si * step * SR)
            if s0 >= total_n:
                break
            plen = min(int(step * 1.1 * SR), total_n - s0)
            pt = np.arange(plen) / SR
            f = chord[pi] * 2.0
            pl = (np.sin(2 * np.pi * f * pt) + 0.25 * np.sin(2 * np.pi * 2 * f * pt)) * np.exp(-pt * 11.0) * 0.12
            pan = 0.35 * (1 if si % 2 else -1)
            left[s0:s0 + plen] += pl * (1 - pan)
            right[s0:s0 + plen] += pl * (1 + pan)

        # ---- bass: beats 1 and 3, plus pick-up on 4.5
        for bpos, dec in [(0.0, 6.5), (2.0, 6.5), (3.5, 9.0)]:
            s0 = st + int(bpos * BEAT * SR)
            if s0 >= total_n:
                continue
            blen = min(int(BEAT * 0.95 * SR), total_n - s0)
            bt = np.arange(blen) / SR
            bv = (np.sin(2 * np.pi * bass_note * bt) + 0.5 * np.sin(2 * np.pi * bass_note * 2 * bt)) * np.exp(-bt * dec) * 0.22
            left[s0:s0 + blen] += bv
            right[s0:s0 + blen] += bv

    # ---- drum bus (separate array so energy curve can gate it)
    drums = np.zeros(total_n)
    kick_len = int(0.22 * SR)
    kt = np.arange(kick_len) / SR
    kick_phase = 2 * np.pi * (48 * kt + (150 - 48) * 0.055 * (1 - np.exp(-kt / 0.055)))
    kick = np.sin(kick_phase) * np.exp(-kt * 14.0) * 0.62
    hat_len = int(0.05 * SR)
    ht = np.arange(hat_len) / SR
    hat = highpass(rng.standard_normal(hat_len), 7500) * np.exp(-ht * 90.0) * 0.10
    clap_len = int(0.16 * SR)
    ct = np.arange(clap_len) / SR
    clap = bandpass(rng.standard_normal(clap_len), 1200, 3800) * np.exp(-ct * 32.0) * 0.30

    n_beats = int(duration / BEAT) + 1
    for k in range(n_beats):
        s0 = int(k * BEAT * SR)
        if s0 >= total_n:
            break
        # kick on every beat
        n = min(kick_len, total_n - s0)
        drums[s0:s0 + n] += kick[:n]
        # hat every 8th, accent offbeats
        for hoff, hg in [(0.0, 0.45), (0.5, 1.0)]:
            hs = int((k + hoff) * BEAT * SR)
            if hs < total_n:
                m = min(hat_len, total_n - hs)
                drums[hs:hs + m] += hat[:m] * hg
        # clap on 2 and 4
        if k % 4 in (1, 3):
            m = min(clap_len, total_n - s0)
            drums[s0:s0 + m] += clap[:m]

    drum_curve = 0.25 + 0.75 * energy
    left += drums * drum_curve * 0.9
    right += np.roll(drums, 7) * drum_curve * 0.9

    left = lowpass(left, 9000, 2)
    right = lowpass(right, 9000, 2)
    left = left[:int(duration * SR)]
    right = right[:int(duration * SR)]

    # fades
    fi = int(0.35 * SR)
    fo = int(1.6 * SR)
    left[:fi] *= np.linspace(0, 1, fi)
    right[:fi] *= np.linspace(0, 1, fi)
    left[-fo:] *= np.linspace(1, 0, fo)
    right[-fo:] *= np.linspace(1, 0, fo)

    st = np.stack([left, right], axis=-1)
    peak = np.max(np.abs(st)) or 1.0
    st = st / peak * 0.82
    out = np.clip(st * 32767, -32767, 32767).astype(np.int16)

    path = os.path.join(p["02_audio"], "music.wav")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(out.tobytes())
    print(f"music: {path}  {duration:.2f}s  peak {peak:.3f}")


if __name__ == "__main__":
    main()
