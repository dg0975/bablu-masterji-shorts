# Bablu Masterji Shorts

Daily 1-minute Hindi shorts for **@bablu.masterji**, made and posted automatically
(Instagram Reel and Facebook Reel via Windsor.ai, YouTube Short via Metricool).

**Current format (since 3 Dec 2026): "Raat ki Kahani" horror stories.** Each story runs as a
3-part series, one part per day at about 6:30-7:00 PM IST (from 4 Dec). The drawn cast acts the
story, a narrator tells it, ghosts are pale see-through cast members. The scheduled task follows
`HORROR_RUN.md`. The science skits (`SKIT_RUN.md`) and explainers (`DAILY_RUN.md`) are paused, but
`DAILY_RUN.md` still holds the posting, monetisation and report rules.

| Path | What it holds |
|---|---|
| `HORROR_RUN.md` | The daily horror run: which part today, story rules, cast, sets, render, post, report |
| `topics/horror_ideas.md` | Story idea queue (one line each, used top to bottom) |
| `topics/horror_series/<story>.md` | The 3-part plan of each story, written on its Part 1 day |
| `topics/horror_used.csv` | Log of every horror post (`series_part` = `<story> N/3`) |
| `storyboards/` | Every video's storyboard JSON (horror: `<date>-horror-<story>-p<N>.json`) |
| `ready/` | An owner-approved finished video the next scheduled run posts instead of making one |
| `queue/` | Extra videos a live session posts at set times (the scheduled run leaves it alone) |
| `engine/` | The render engine: `scripts/make_short.py`, `assets/skit.html` (skits and horror), `assets/player.html` (explainers) |
| `scripts/get_voice.sh` | Waits for the GitHub voice job (Gemini / Sarvam) and copies the clips |
| `scripts/tighten_voice.sh` | Shortens long pauses and speeds narration up slightly (horror) |
| `scripts/publish_pages.sh` | Puts the video on GitHub Pages so Instagram, YouTube and Facebook can fetch it |
| `SKIT_RUN.md`, `DAILY_RUN.md` | The paused comedy-skit and explainer runs |

Flow each evening: part decided (continue the running story or plan a new one) → storyboard →
push (the voice workflow makes the clips) → tighten → check → render → frame and audio checks →
GitHub Pages → Instagram + YouTube + Facebook → log → report to the owner.

Horror engine features (`"kind":"skit","theme":"horror"`, details in `engine/references/skit.md`):
dark grade with flicker and lightning, custom drawn sets (`bgjs`/`fgjs`), ghost cast members
(`ghost`, `appear`, `vanish`, echo voice `fx: ghost`), walking (`move`), off-screen narrator,
word-by-word subtitles, teaser cold open, end card (`endnote`), horror music and sound effects.

Videos live only on the `gh-pages` branch, which is replaced every day, so the repo stays small.
No passwords or API keys are stored here.
