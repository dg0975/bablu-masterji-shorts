#!/usr/bin/env python3
"""Join the daily hybrid video: skit opening + Masterji class (explainer) + skit ending.

usage: python3 scripts/join_hybrid.py <skit storyboard.json> <skit render dir> <class short.mp4> <out.mp4>

The skit render (work/short.mp4 + work/timeline.json) has exactly one shot whose cast includes
Masterji; that shot is replaced by the class video. Everything before it is the opening, everything
after it the ending (callback punchline, loop line, end card). Prints the parts and total length.
"""
import json, subprocess, sys
from pathlib import Path

sb_path, skit_dir, class_mp4, out = sys.argv[1:5]
sb = json.load(open(sb_path))
tl = json.load(open(Path(skit_dir) / "timeline.json"))
skit_mp4 = str(Path(skit_dir) / "short.mp4")

idx = [i for i, s in enumerate(sb["scenes"]) if any(c.get("id") == "masterji" for c in s.get("cast", []))]
if len(idx) != 1:
    sys.exit(f"need exactly one skit shot with Masterji (found {idx})")
i = idx[0]
if i == 0 or i == len(sb["scenes"]) - 1:
    sys.exit("the Masterji shot must sit between an opening shot and an ending shot")
cut_a = tl["scenes"][i]["start"]
cut_b = tl["scenes"][i]["end"]
dur_c = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                       "-of", "csv=p=0", class_mp4]).decode())
fc = (f"[0:v]trim=0:{cut_a},setpts=PTS-STARTPTS[v0];"
      f"[0:a]atrim=0:{cut_a},asetpts=PTS-STARTPTS,afade=t=out:st={max(cut_a-0.2,0):.3f}:d=0.2[a0];"
      f"[1:v]setpts=PTS-STARTPTS[v1];"
      f"[1:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.15,afade=t=out:st={max(dur_c-0.2,0):.3f}:d=0.2[a1];"
      f"[0:v]trim={cut_b},setpts=PTS-STARTPTS[v2];"
      f"[0:a]atrim={cut_b},asetpts=PTS-STARTPTS,afade=t=in:d=0.15[a2];"
      f"[v0][a0][v1][a1][v2][a2]concat=n=3:v=1:a=1[v][a]")
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", skit_mp4, "-i", class_mp4,
                "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium",
                "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out],
               check=True)
total = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                       "-of", "csv=p=0", out]).decode())
print(f"HYBRID {out}: opening {cut_a:.1f}s + class {dur_c:.1f}s + ending {tl['duration'] - cut_b:.1f}s = {total:.1f}s")
