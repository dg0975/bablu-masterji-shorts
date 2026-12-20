"""Makes the Hindi voice clips for a story with Google Gemini text-to-speech.

Usage: python3 voice.py stories/<date>.json [outDir]
Reads the key from the environment (never hardcode it): GEMINI_API_KEY, plus optional backups
GEMINI_API_KEY_2 / GEMINI_API_KEY_3 that are tried when the first one is rate-limited.

Every say / think / narrate beat that has a Hindi line ("hi") gets one clip in <outDir>/voice/, and
<outDir>/voice.json records each clip's length so the animation can time bubbles and mouths to the real audio.
A line that fails is skipped (it falls back to the gibberish talking sound) - the build still finishes.
"""
import json
import os
import re
import subprocess
import sys
import wave
from pathlib import Path

import gemini_tts

ROOT = Path(__file__).parent
story_file = sys.argv[1]
out = Path(sys.argv[2] if len(sys.argv) > 2 else 'out')
keys = [os.environ[k] for k in ('GEMINI_API_KEY', 'GEMINI_API_KEY_2', 'GEMINI_API_KEY_3') if os.environ.get(k)]
if not keys:
    sys.exit('GEMINI_API_KEY is not set')

if story_file.endswith('.lines.json'):      # pre-extracted lines (output of `node validate.js <story> --lines`)
    info = json.loads(Path(story_file).read_text())
else:
    info = json.loads(subprocess.run(['node', str(ROOT / 'validate.js'), story_file, '--lines'], capture_output=True, text=True, check=True).stdout)

# One Gemini voice per character: "tts" in the cast entry wins, otherwise picked by gender and size.
POOL = {'male': ['Puck', 'Fenrir', 'Orus', 'Charon'], 'female': ['Kore', 'Aoede', 'Leda', 'Zephyr']}
NARRATOR = 'Charon'
used = {'male': 0, 'female': 0}
voices = {}
for c in info['cast']:
    g = c.get('gender', 'male')
    voices[c['id']] = c.get('tts') or POOL[g][used[g] % len(POOL[g])]
    used[g] += 1
STYLE = {'happy': 'cheerfully', 'sad': 'sadly', 'angry': 'angrily, scolding', 'scared': 'in a scared, shaky voice', 'shock': 'in total shock',
         'love': 'dreamily', 'smug': 'in a smug, teasing tone', 'cry': 'while crying', 'laugh': 'while laughing', 'sleepy': 'sleepily'}
size = {c['id']: c.get('size', 'adult') for c in info['cast']}

(out / 'voice').mkdir(parents=True, exist_ok=True)
durations, failed = {}, 0
for ln in info['lines']:
    if ln['kind'] == 'narrate':
        voice, style = NARRATOR, 'like a funny, dramatic storyteller'
    else:
        voice = voices[ln['who']]
        style = 'whispering to yourself' if ln['kind'] == 'think' else STYLE.get(ln['mood'], 'in a lively, comic way')
        if size[ln['who']] == 'kid':
            style += ', sounding like a young child'
    path = out / 'voice' / (re.sub(r'[^a-z0-9]+', '_', ln['key'].lower()).strip('_') + '.wav')
    err = None
    for i, key in enumerate(keys):
        try:
            model = gemini_tts.synth(ln['hi'], voice, style, key, str(path), quick_429=i < len(keys) - 1)
            err = None
            break
        except RuntimeError as e:
            err = str(e)
    if err:
        failed += 1
        print(f'  SKIPPED {ln["key"]}: {err[:200]}')
        continue
    with wave.open(str(path)) as w:
        durations[ln['key']] = round(w.getnframes() / w.getframerate(), 3)
    print(f'  {ln["key"]}: {voice} ({model}) {durations[ln["key"]]}s')

(out / 'voice.json').write_text(json.dumps(durations, indent=1))
print(f'voice: {len(durations)} clip(s), {failed} skipped')
