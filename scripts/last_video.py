"""The last YouTube video of a series, for the "⏮️ Pichhla video" line in the next video's description.

    python3 scripts/last_video.py explainer|horror|long [YYYY-MM-DD]

Prints `<youtube_url><TAB><what it is>` of the newest posted video of that series dated before the given day
(default: today, IST), or nothing if there is none (then leave the line out).
- explainer: topics/used.csv (the 4 PM science explainer)
- horror:    topics/horror_used.csv (Part 2/3: the previous part; Part 1: the last part of the previous story)
- long:      topics/long_used.csv (the weekend 16:9 video); if none has a link yet, the last horror Short

Owner, 10 Dec 2026: "youtube mai last video ka link dalna start kr do". Links in a Short's description are not
clickable inside the Shorts player (YouTube, since Aug 2023); they still show on desktop and in search, and the
run's report gives the owner the same link to set as the Short's "Related video" in YouTube Studio by hand.
"""
import csv
import datetime as dt
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOGS = {'explainer': 'topics/used.csv', 'horror': 'topics/horror_used.csv', 'long': 'topics/long_used.csv'}


def last(kind, before):
    rows = []
    with open(ROOT / LOGS[kind], newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            url = (r.get('youtube_url') or '').strip()
            if url.startswith('https://') and r.get('date', '') < before:
                label = r.get('title') or r.get('idea') or r.get('topic') or r.get('slug') or ''
                if r.get('series_part'):
                    label = f"{r['series_part']}: {label}"
                rows.append((r['date'], url, label.strip()))
    return max(rows, key=lambda x: x[0]) if rows else None


def main(argv):
    if not argv or argv[0] not in LOGS:
        print(__doc__)
        return 1
    ist = dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30)))
    before = argv[1] if len(argv) > 1 else ist.strftime('%Y-%m-%d')
    hit = last(argv[0], before)
    if hit is None and argv[0] == 'long':
        hit = last('horror', before)
    if hit:
        print(f'{hit[1]}\t{hit[2][:90]}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
