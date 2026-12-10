# Bablu Masterji Shorts

Daily 1-minute Hindi shorts for **@bablu.masterji**, made and posted automatically
(Instagram Reel and Facebook Reel via Windsor.ai, YouTube Short via Metricool).

**Every cartoon film (daily horror, weekend long video, any story or demo) follows the standing rules at the top of
`ANIM_RUN.md`** (owner, 10 Dec 2026): one body that faces where it goes, many backgrounds and scenes, a light tune under
the whole video. `anim/tools/film_check.py` must end with `OK` before a film is rendered or posted.

**Daily plan since 9 Dec 2026 (owner, night; times changed again at 2 AM): two videos a day, made by two
scheduled runs.**

| Video | Made by | Posted on | Live (IST) | Log |
|---|---|---|---|---|
| Science explainer with Bablu Masterji (the channel's first format), ~1 min, Gemini voices | `DAILY_RUN.md` (engine `engine/make_short.py`) | **Instagram + YouTube Shorts** | **4:00 PM** | `topics/used.csv` |
| "Raat ki Kahani" horror, 55-62 s, 3-part series, flat cartoon look (`anim/gn/toon.py`) | `ANIM_RUN.md` + `HORROR_RUN.md` | **YouTube Shorts + Facebook Reels** | **6:00 PM** | `topics/horror_used.csv` |

The owner's words: "instagram pr jo sabse phle science explain wale video dalta tha wo hi dalna, youtube or fb pr ye
upr wali jesi horror story dalna" (the "upar wali" was the toon demo `anim/stories/khet-ka-bijuka`; he chose the
60 s 3-part series), then "ise youtube shorts mai v daal dena instagram k sath sath or instagram ka time 4pm ko hi rkh
kr YouTube or fb wala time 6pm kr de". So YouTube gets two Shorts a day (explainer 4 PM, horror 6 PM). Never post
the horror part on Instagram, and never the explainer on Facebook.

The explainer run starts about 1:40 PM IST (after the Gemini quota resets at 1:30 PM) and is done by about 4:15 PM; the horror run starts about 4:10 PM.
Both use the `voice` branch (replaced by every voice job) and the `gh-pages` branch (replaced by every
`scripts/publish_pages.sh` call). So: the explainer run pushes no storyboard after 4:00 PM and publishes nothing after
5:30 PM; the horror run pushes its storyboard (voice) any time after it starts, but calls `publish_pages.sh` only
once the explainer run has logged today's row in `topics/used.csv` or it is after 5:35 PM IST (fetch `origin/main`
and check; wait in 5-minute steps).

**Weekends (owner, 9 Dec 2026, 2:20 AM):** no horror Short on Saturday and Sunday; the 6 PM slot gets a ~5-minute
YouTube video instead (Saturday: a new normal story, Sunday: the full horror story of the week; `LONG_RUN.md`). So
the daily horror series runs Monday-Friday; a Friday part ends on "SOMVAAR SHAAM 6 BAJE" instead of "KAL SHAAM 6
BAJE", and its caption says "Part N+1 Somvaar shaam 6 baje". The 4 PM explainer runs every day.

Scheduled tasks (all in IST): "Bablu Masterji daily explainer: Instagram + YouTube (4 PM)" starts 1:41 PM daily
(DAILY_RUN.md); "Bablu Masterji daily horror: YouTube + Facebook (6 PM, Mon-Fri)" starts 4:11 PM (ANIM_RUN.md);
"Bablu Masterji Saturday story" and "Bablu Masterji Sunday horror" start 1:47 PM (LONG_RUN.md, 16:9, 6 PM);
"Bablu Masterji comment replies" at 10:17 AM, 7:17 PM and 11:17 PM (ENGAGE_RUN.md). Voices: Gemini (keys 1, 2, 3;
the free quota resets 1:30 PM IST), Sarvam only as a fallback. "Gaon ki Kahani" (`KAHANI_RUN.md`)
has no scheduled task; the science skits (`SKIT_RUN.md`) are paused.

| Path | What it holds |
|---|---|
| `ANIM_RUN.md` | How the daily videos are drawn, voiced, rendered, checked and posted; the horror run |
| `LONG_RUN.md` | The weekend ~5-minute 16:9 YouTube videos (Saturday new story, Sunday full horror story), 6 PM |
| `KAHANI_RUN.md` | The daily normal-story run ("Gaon ki Kahani") |
| `anim/` | The drawing code: `gn/toon.py` (flat cartoon engine), `video/` (text, sound), `tools/`, `stories/<story>/film.py` |
| `topics/kahani_ideas.md`, `topics/kahani_series/`, `topics/kahani_used.csv` | Idea queue, 3-part plans and post log of the normal stories |
| `HORROR_RUN.md` | Horror story rules, which part today, voices, captions, posting (its sets and render notes are the old engine) |
| `topics/horror_sources.md` | Horror story queue from 14 Dec 2026: public-domain classics and famous place legends, with credit lines (HORROR_RUN.md section 2) |
| `topics/horror_ideas.md` | Made-up story ideas (used only when the sources queue is empty) |
| `topics/horror_series/<story>.md` | The 3-part plan of each story, written on its Part 1 day |
| `topics/horror_used.csv` | Log of every horror post (`series_part` = `<story> N/3`) |
| `storyboards/` | Every video's storyboard JSON (horror: `<date>-horror-<story>-p<N>.json`) |
| `ready/` | An owner-approved finished video the next scheduled run posts instead of making one |
| `queue/` | Extra videos a live session posts at set times (the scheduled run leaves it alone) |
| `engine/` | The render engine: `scripts/make_short.py`, `assets/skit.html` (skits and horror), `assets/player.html` (explainers) |
| `scripts/get_voice.sh` | Waits for the GitHub voice job (Gemini / Sarvam) and copies the clips |
| `scripts/tighten_voice.sh` | Shortens long pauses and speeds narration up slightly (horror) |
| `scripts/publish_pages.sh` | Puts a video on GitHub Pages so Instagram, YouTube and Facebook can fetch it (replaces what was there) |
| `SKIT_RUN.md`, `DAILY_RUN.md` | The paused comedy-skit and explainer runs |

Flow of each run: part decided (continue the running story or plan a new one) → script → storyboard pushed
(the voice workflow makes the clips) → `film.py` drawn in code → frames checked → video rendered → `frame_check.py`
→ GitHub Pages → explainer on Instagram + YouTube (4 PM) / horror on YouTube + Facebook (6 PM) → log → report.

Videos live only on the `gh-pages` branch, which is replaced every day, so the repo stays small.
No passwords or API keys are stored here.
