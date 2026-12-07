"""Look at a reference video (style research only, never copying its story or characters).
Reads watch-request.txt (one YouTube URL), asks Gemini (it reads public YouTube links directly)
for a shot-by-shot description of the visual style, and tries to save ~16 frames with yt-dlp.
Writes watchout/report.json and watchout/frames/*.jpg. Keys come only from env; never printed."""
import json, os, subprocess, sys, urllib.request
from pathlib import Path

url = Path("watch-request.txt").read_text().strip().split()[0]
out = Path("watchout"); (out / "frames").mkdir(parents=True, exist_ok=True)
keys = [k.strip() for k in (os.environ.get("GEMINI_API_KEY", ""), os.environ.get("GEMINI_API_KEY_2", "")) if k.strip()]
PROMPT = """You are helping a small creator understand the VISUAL STYLE of this short video, so they can make
their own original videos with a similar level of quality (not copy it). Watch the whole video and answer in English, JSON only:
{"summary": "...one paragraph...",
 "art_style": "how the images are made: real footage / AI generated stills / AI video / 2D animation / 3D / comic etc., with evidence",
 "motion": "how things move: camera pans/zooms on still images, character animation, lip-sync, effects",
 "characters": "how people look (realistic, cartoon, consistency across shots)",
 "lighting_colour": "...", "text_on_screen": "captions, hook text, fonts, positions",
 "audio": "voice type, music, sound effects",
 "pace": "average shot length, number of shots",
 "shots": [{"t": "0-3s", "what": "what is on screen and how it moves"}],
 "how_to_make_similar": "the most likely tools/workflow used, and what would be needed to reach this quality"}"""
rep = {"url": url}
for k in keys:
    for m in ("gemini-2.5-flash", "gemini-flash-latest", "gemini-2.5-pro"):
        try:
            body = {"contents": [{"parts": [{"file_data": {"file_uri": url, "mime_type": "video/mp4"}}, {"text": PROMPT}]}],
                    "generationConfig": {"responseMimeType": "application/json", "temperature": 0.2}}
            req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
                                         json.dumps(body).encode(), {"Content-Type": "application/json", "x-goog-api-key": k})
            with urllib.request.urlopen(req, timeout=300) as r:
                d = json.load(r)
            rep["analysis"] = json.loads(d["candidates"][0]["content"]["parts"][0]["text"]); rep["model"] = m
            break
        except Exception as e:
            msg = str(e)
            try: msg += " " + e.read().decode()[:300]
            except Exception: pass
            for kk in keys: msg = msg.replace(kk, "***")
            rep.setdefault("errors", []).append(f"{m}: {msg[:300]}")
    if "analysis" in rep:
        break
# frames (may fail: YouTube often blocks cloud runners)
try:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "yt-dlp"], check=True)
    subprocess.run(["yt-dlp", "-q", "-f", "best[height<=1280]/best", "-o", "watchout/v.%(ext)s", url], check=True, timeout=180)
    v = next(out.glob("v.*"))
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(v)], capture_output=True, text=True).stdout or 0)
    rep["duration"] = dur
    for i in range(16):
        tt = dur * (i + .5) / 16
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{tt:.2f}", "-i", str(v), "-frames:v", "1", "-vf", "scale=360:-2", f"watchout/frames/f{i:02d}_{tt:05.1f}s.jpg"])
    v.unlink()
    rep["frames"] = sorted(p.name for p in (out / "frames").glob("*.jpg"))
except Exception as e:
    rep["frames_error"] = str(e)[:300]
json.dump(rep, open(out / "report.json", "w"), ensure_ascii=False, indent=1)
print("analysis" in rep, len(rep.get("frames", [])))
