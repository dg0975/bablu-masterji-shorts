# Bablu Masterji Shorts

Daily 1-minute Hindi shorts for **@bablu.masterji**, made and posted automatically
(Instagram Reel and Facebook Reel via Windsor.ai, YouTube Short via Metricool).

**Every cartoon film (daily horror, weekend long video, any story or demo) follows the standing rules at the top of
`ANIM_RUN.md`** (owner, 10 Dec 2026): one body that faces where it goes, many backgrounds and scenes, a light tune under
the whole video. `anim/tools/film_check.py` must end with `OK` before a film is rendered or posted.

**Weekly plan since 10 Dec 2026 (owner, 11 PM): Instagram only science, YouTube only stories and comedy.**
The owner: "youtube pr ab se sirf story chlegi horror or normal instagram pr sirf science wale video dalenge", then
"short horror comedy dono ho skte hain youtube wale... comedy k liye aajkl k trending videos k concept le skte ho"
and "horror story 3 part mai hai to use 3 din chalo or comedy wali 2 din".

| Video | Made by | Posted on | Days | Live (IST) | Log | YouTube playlist |
|---|---|---|---|---|---|---|
| Science explainer with Bablu Masterji, ~1 min, Gemini voices | `DAILY_RUN.md` | **Instagram only** | every day | **4:00 PM** | `topics/used.csv` | none |
| "Raat ki Kahani" horror Short, 55-62 s, one 3-part story a week | `ANIM_RUN.md` + `HORROR_RUN.md` | **YouTube Shorts + Facebook Reels** | **Mon, Wed, Fri** (Part 1, 2, 3) | **6:00 PM** | `topics/horror_used.csv` | `PLDlN13IblbOs` "Raat ki Kahani 👻 Hindi Horror Stories" |
| Trending comedy Short, 30-40 s, pure comedy (no science) | `COMEDY_RUN.md` | **YouTube Shorts + Facebook Reels** | **Tue, Thu** | **6:00 PM** | `topics/comedy_used.csv` | `PLUHOs8gHURME` "Desi Comedy 😂 Golu aur Family" |
| "Shanivaar ki Kahani", ~5 min 16:9 normal story | `LONG_RUN.md` | YouTube (normal video) | Sat | 6:00 PM | `topics/long_used.csv` | `PLPXHj35rHj8c` "Gaon ki Kahaniyan 📖 Hindi Stories" |
| "Raat ki Kahani: Poori Kahani", ~5 min 16:9, the week's horror story | `LONG_RUN.md` | YouTube (normal video) | Sun | 6:00 PM | `topics/long_used.csv` | `PLDlN13IblbOs` |

Never post a horror or comedy video on Instagram, never the explainer on YouTube or Facebook. Every YouTube video
goes into its playlist after it is live (Windsor connector `youtube`, account `97814`, action
`add_video_to_playlist`; the connection has write access since 10 Dec 2026).

**Next-part wording (horror is no longer daily):** never "kal". A Monday part ends on "BUDHVAAR SHAAM 6 BAJE"
("Part N+1 Budhvaar shaam 6 baje"), a Wednesday part on "SHUKRAVAAR SHAAM 6 BAJE", a Friday part on "SOMVAAR SHAAM
6 BAJE"; a last part on "NAYI KAHANI" with the next horror day, its caption adding "Poori kahani Ravivaar shaam 6
baje". Comedy end card: "NAYA COMEDY: GURUVAAR SHAAM 6 BAJE" (Tuesday) / "MANGALVAAR" (Thursday).

The explainer run starts about 1:40 PM IST (after the Gemini quota resets at 1:30 PM) and is done by about 4:15 PM;
the 6 PM run (horror or comedy) starts about 4:10 PM. Both use the `voice` branch (replaced by every voice job) and
the `gh-pages` branch (replaced by every `scripts/publish_pages.sh` call). So: the explainer run pushes no storyboard
after 4:00 PM and publishes nothing after 5:30 PM; the 6 PM run pushes its storyboard (voice) any time after it
starts, but calls `publish_pages.sh` only once the explainer run has logged today's row in `topics/used.csv` or it is
after 5:35 PM IST (fetch `origin/main` and check; wait in 5-minute steps).

(Before 10 Dec the explainer also went to YouTube Shorts and horror ran Monday-Friday; before that, see git history.)

Scheduled tasks (all in IST): "Bablu Masterji daily explainer: Instagram only (4 PM)" starts 1:41 PM daily
(DAILY_RUN.md); "Bablu Masterji horror Short: YouTube + Facebook (6 PM, Mon/Wed/Fri)" and "Bablu Masterji comedy
Short: YouTube + Facebook (6 PM, Tue/Thu)" start 4:11 PM (ANIM_RUN.md / COMEDY_RUN.md); "Bablu Masterji Saturday
story" and "Bablu Masterji Sunday horror" start 1:47 PM (LONG_RUN.md, 16:9, 6 PM); "Bablu Masterji comment replies"
at 10:17 AM, 7:17 PM and 11:17 PM (ENGAGE_RUN.md). Voices: Gemini (keys 1, 2, 3; the free quota resets 1:30 PM IST),
Sarvam only as a fallback. "Gaon ki Kahani" (`KAHANI_RUN.md`) has no scheduled task; the science skits
(`SKIT_RUN.md`) are paused (COMEDY_RUN.md borrows their joke, hook and cast rules).

| Path | What it holds |
|---|---|
| `ANIM_RUN.md` | How the daily videos are drawn, voiced, rendered, checked and posted; the horror run |
| `LONG_RUN.md` | The weekend ~5-minute 16:9 YouTube videos (Saturday new story, Sunday full horror story), 6 PM |
| `KAHANI_RUN.md` | The daily normal-story run ("Gaon ki Kahani") |
| `anim/` | The drawing code: `gn/toon.py` (flat cartoon engine), `video/` (text, sound), `tools/`, `stories/<story>/film.py` |
| `topics/kahani_ideas.md`, `topics/kahani_series/`, `topics/kahani_used.csv` | Idea queue, 3-part plans and post log of the normal stories |
| `COMEDY_RUN.md` | The Tuesday/Thursday trending comedy Short (YouTube + Facebook, 6 PM) |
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
| `SKIT_RUN.md` | The paused science-skit run (its joke and cast rules are used by COMEDY_RUN.md) |
| `DAILY_RUN.md` | The daily Instagram science explainer run |

Flow of each run: part decided (continue the running story or plan a new one) → script → storyboard pushed
(the voice workflow makes the clips) → `film.py` drawn in code → frames checked → video rendered → `frame_check.py`
→ GitHub Pages → explainer on Instagram (4 PM) / horror or comedy on YouTube + Facebook (6 PM) → playlist → log → report.

Videos live only on the `gh-pages` branch, which is replaced every day, so the repo stays small.
No passwords or API keys are stored here.
