# Bablu Masterji Shorts

Daily 1-minute Hindi shorts for **@bablu.masterji**, made and posted automatically
(Instagram Reel and Facebook Reel via Windsor.ai, YouTube Short via Metricool).

**Daily plan since 9 Dec 2026 (owner, night): one run a day, two videos, each on its own platforms, both live
about 4:00 PM IST.**

| Video | Made by | Posted on | Log |
|---|---|---|---|
| Science explainer with Bablu Masterji (the channel's first format), ~1 min | `DAILY_RUN.md` (engine `engine/make_short.py`) | **Instagram only** | `topics/used.csv` |
| "Raat ki Kahani" horror, 55-62 s, 3-part series, flat cartoon look (`anim/gn/toon.py`) | `ANIM_RUN.md` + `HORROR_RUN.md` | **YouTube Shorts + Facebook Reels only** | `topics/horror_used.csv` |

The owner's words: "instagram pr jo sabse phle science explain wale video dalta tha wo hi dalna, youtube or fb pr ye
upr wali jesi horror story dalna" (the "upar wali" was the toon demo `anim/stories/khet-ka-bijuka`); he chose the
60 s 3-part series and 4 PM for both. Never post the horror part on Instagram or the explainer on YouTube or
Facebook. Order in the run: make the horror part first (ANIM_RUN.md 0-3), then the explainer (DAILY_RUN.md 1-3),
then publish **both in one call** (`scripts/publish_pages.sh <horror mp4> <cover> <slug> <explainer mp4> <cover> <slug>`;
the `gh-pages` branch is replaced on every call, so a second call would take the first video offline), then post
at 15:55-16:05. If one video fails its checks, still post the other one and report the failure. The `voice` branch
is replaced by every voice job, so make one storyboard's voice at a time.

The daily scheduled task ("Bablu Masterji Raat ki Kahani ...") does both. "Gaon ki Kahani" (`KAHANI_RUN.md`)
has no scheduled task; the science skits (`SKIT_RUN.md`) are paused.

| Path | What it holds |
|---|---|
| `ANIM_RUN.md` | How the daily videos are drawn, voiced, rendered, checked and posted; the horror run |
| `KAHANI_RUN.md` | The daily normal-story run ("Gaon ki Kahani") |
| `anim/` | The drawing code: `gn/toon.py` (flat cartoon engine), `video/` (text, sound), `tools/`, `stories/<story>/film.py` |
| `topics/kahani_ideas.md`, `topics/kahani_series/`, `topics/kahani_used.csv` | Idea queue, 3-part plans and post log of the normal stories |
| `HORROR_RUN.md` | Horror story rules, which part today, voices, captions, posting (its sets and render notes are the old engine) |
| `topics/horror_ideas.md` | Story idea queue (one line each, used top to bottom) |
| `topics/horror_series/<story>.md` | The 3-part plan of each story, written on its Part 1 day |
| `topics/horror_used.csv` | Log of every horror post (`series_part` = `<story> N/3`) |
| `storyboards/` | Every video's storyboard JSON (horror: `<date>-horror-<story>-p<N>.json`) |
| `ready/` | An owner-approved finished video the next scheduled run posts instead of making one |
| `queue/` | Extra videos a live session posts at set times (the scheduled run leaves it alone) |
| `engine/` | The render engine: `scripts/make_short.py`, `assets/skit.html` (skits and horror), `assets/player.html` (explainers) |
| `scripts/get_voice.sh` | Waits for the GitHub voice job (Gemini / Sarvam) and copies the clips |
| `scripts/tighten_voice.sh` | Shortens long pauses and speeds narration up slightly (horror) |
| `scripts/publish_pages.sh` | Puts the day's videos (all in one call) on GitHub Pages so Instagram, YouTube and Facebook can fetch them |
| `SKIT_RUN.md`, `DAILY_RUN.md` | The paused comedy-skit and explainer runs |

Flow of each run: part decided (continue the running story or plan a new one) → script → storyboard pushed
(the voice workflow makes the clips) → `film.py` drawn in code → frames checked → video rendered → `frame_check.py`
→ GitHub Pages → horror on YouTube + Facebook, explainer on Instagram → log → report to the owner.

Videos live only on the `gh-pages` branch, which is replaced every day, so the repo stays small.
No passwords or API keys are stored here.
