"""
Studio v8.0 Optical-Flow Motion & Dead-Frame QA Gate (ported from @caesarscales 33,000-frame study)
Measures real camera motion (RANSAC affine optical flow) + non-camera local character/world motion
while masking out the burned-in caption band so caption pops NEVER count as fake motion!

Usage:
  python -m ytb_flow.qa_motion <video.mp4>
"""

from __future__ import annotations

import json
import subprocess
import sys
import cv2
import numpy as np


def probe_fps(video_path: str) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "json", video_path],
        capture_output=True,
        text=True,
    ).stdout
    try:
        rate = json.loads(out)["streams"][0]["r_frame_rate"]
        a, b = map(float, rate.split("/"))
        return a / max(b, 1.0)
    except Exception:
        return 24.0


def analyze_video(video_path: str):
    fps = probe_fps(video_path)
    w, h = 180, 320
    proc = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-i", video_path, "-vf", f"scale={w}:{h}:flags=area", "-pix_fmt", "gray", "-f", "rawvideo", "-"],
        stdout=subprocess.PIPE,
    )
    ys, xs = np.mgrid[4 : h - 4 : 6, 4 : w - 4 : 6]
    pts = np.stack([xs.ravel(), ys.ravel()], 1).astype(np.float32)
    # Mask lower-third caption band (68%..88% of height) so caption pops don't fake motion
    cap_mask = np.zeros((h, w), dtype=bool)
    cap_mask[int(0.66 * h) : int(0.88 * h)] = True
    keep = ~cap_mask[ys, xs].ravel()

    cam_mags, loc_fracs, rots, scales = [], [], [], []
    prev = None
    while True:
        buf = proc.stdout.read(w * h)
        if len(buf) < w * h:
            break
        f = np.frombuffer(buf, np.uint8).reshape(h, w)
        if prev is None:
            prev = f
            continue
        flow = cv2.calcOpticalFlowFarneback(prev, f, None, 0.5, 3, 15, 3, 5, 1.2, 0)
        fv = flow[ys, xs].reshape(-1, 2)
        A, _ = cv2.estimateAffinePartial2D(pts[keep], pts[keep] + fv[keep], method=cv2.RANSAC, ransacReprojThreshold=0.8)
        if A is None:
            A = np.array([[1, 0, 0], [0, 1, 0]], np.float32)
        sc = float(np.hypot(A[0, 0], A[1, 0]))
        rot = float(np.degrees(np.arctan2(A[1, 0], A[0, 0])))
        gx = A[0, 0] * np.arange(w)[None, :] + A[0, 1] * np.arange(h)[:, None] + A[0, 2] - np.arange(w)[None, :]
        gy = A[1, 0] * np.arange(w)[None, :] + A[1, 1] * np.arange(h)[:, None] + A[1, 2] - np.arange(h)[:, None]
        res = np.hypot(flow[..., 0] - gx, flow[..., 1] - gy)
        mov = (res > 0.45) & ~cap_mask

        cam_mag = max(float(np.mean(np.hypot(gx, gy))), abs(sc - 1.0) * 90.0)
        loc_frac = float(mov.sum() / (~cap_mask).sum())
        cam_mags.append(cam_mag)
        loc_fracs.append(loc_frac)
        rots.append(rot)
        scales.append(sc)
        prev = f

    cam = np.array(cam_mags)
    loc = np.array(loc_fracs)
    dead = (cam <= 0.06) & (loc <= 0.008)
    runs, r = [], 0
    for d in dead:
        r = r + 1 if d else 0
        runs.append(r)

    # Composition change cadence (36x64 RGB histogram deltas)
    raw_rgb = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", video_path, "-vf", "scale=36:64:flags=area", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"],
        capture_output=True,
    ).stdout
    v_rgb = np.frombuffer(raw_rgb, np.uint8).reshape(-1, 64, 36, 3).astype(np.float32)
    hist = np.array([np.concatenate([np.histogram(fr[..., c], 16, (0, 256))[0] for c in range(3)]) / (64 * 36) for fr in v_rgb])
    step = max(4, int(round(fps * 0.25)))
    d_step = np.abs(hist[step:] - hist[:-step]).sum(1)
    events, i = 0, 0
    while i < len(d_step):
        if d_step[i] > 0.75:
            events += 1
            i += step
        else:
            i += 1

    dur = len(cam) / max(fps, 1.0)
    metrics = [
        ("Anything moving %", 100.0 * float(np.mean(~dead)), ">=", 94.0),
        ("Dead frames %", 100.0 * float(np.mean(dead)), "<=", 5.0),
        ("Longest dead stretch (s)", (max(runs) if runs else 0) / max(fps, 1.0), "<=", 0.70),
        ("Camera moving %", 100.0 * float(np.mean(cam > 0.06)), ">=", 80.0),
        ("Composition change every (s)", dur / max(events, 1), "<=", 3.20),
    ]
    print(f"[QA-MOTION] Video: {video_path} ({len(cam)} frames @ {fps:.1f}fps, {dur:.1f}s)")
    fails = 0
    for name, val, op, tgt in metrics:
        ok = (val >= tgt) if op == ">=" else (val <= tgt)
        fails += 0 if ok else 1
        print(f"  {'PASS' if ok else 'WARN'}  {name:30s} {val:7.2f}   (target {op} {tgt})")
    print(f"[QA-MOTION] Overall: {'PASS' if fails == 0 else f'{fails} METRIC(S) BELOW TARGET'}")
    return fails


if __name__ == "__main__":
    analyze_video(sys.argv[1])
