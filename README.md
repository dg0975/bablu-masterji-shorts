# Bablu Masterji Shorts

> **NEW WEEKLY PLAN, 14 Dec 2026 night (owner): "ab se hamesha real story hi dalna... esi madeup story nhi", "moral or bedtime story shi hai like panchtantra ki kahaniyan", "Monday to Friday 5 din yhi chla, Saturday or Sunday ko real stories horror ya real based normal stories long video dalna".** No made-up stories any more. **Mon-Fri 6 PM:** "Bedtime Kahani", a 45-60 s moral story Short from a public-domain classic (Panchatantra, Hitopadesha, Jataka, Tenali/Birbal/Sheikh Chilli folk tales, Aesop...), YouTube Shorts + Facebook Reels; queue `topics/moral_sources.md`, log `topics/moral_used.csv`, animals in `anim/cast/animals.py`. **Saturday 6 PM:** a ~5 min 16:9 normal story from a real source (queue `topics/kahani_sources.md`). **Sunday 6 PM:** a ~5 min 16:9 complete horror story from `topics/horror_sources.md` (no longer a retelling of weekday Shorts). The "Golu aur Bhoot" comedy (Mon/Wed/Fri) and the Tue/Thu horror Shorts are stopped; their tasks are turned off. Instagram 4 PM science skit unchanged (fresh, specific trends only; trend word in the first 2 seconds). The scheduled tasks' own prompts carry the details and override older wording below.

> **Posting via Meta's own API (14 Dec 2026, Windsor trial ending):** Instagram Reels (4 PM skit) and Facebook Reels (6 PM Shorts) are posted with `scripts/meta_post.sh posts/<name>.json` → workflow `meta-post` → result in `status/<name>.json` on the `meta` branch (see the docstring of `scripts/meta_post.py`). The token is the repo secret `IG_ACCESS_TOKEN` (a Facebook user token for the "Bablu Masterji" Page with Instagram linked; never expires; checked 14 Dec). `{"check": true}` in a posts file only checks the token. Windsor stays only as a fallback while its trial lasts. YouTube still goes through Metricool. Never print a token: the repo and its Action logs are public.

> **14 Dec 2026 (owner): "new video engine se", "new character m comedy skit", "instagram pr skit science video new style mai".** Every video is now made in the new engine (`anim/gn/toon.py`, the flat cartoon look); the old `engine/make_short.py` skit engine is no longer used for posts. New recurring casts live in `anim/cast/`: `anim/cast/instagram.py` (the Instagram science-skit cast: a new Masterji plus 3-4 new desi characters, made on the first Instagram run) and `anim/cast/golu_aur_bhoot.py` (the YouTube "Golu aur Bhoot" cast: Golu, Dadi, Gupta ji and Bhoot redesigned in the new engine, made on the first comedy run), each with `anim/cast/README.md` (look, colours, voice). Later runs reuse them unchanged so characters look the same every day. Instagram: daily 4 PM science skit, 20-35 s, 9:16, new engine (see the "Bablu Masterji Instagram science skit, new engine (4 PM)" task). SKIT_RUN.md sections 2a-2c still give the joke and hook rules; its engine, storyboard-format and render sections are out of date.

> **Every YouTube Short links the latest long video (owner, 12 Dec 2026, 11 PM: "mere shorts mai mere long video ka link jarur dalna kal se").** Every horror Short and every "Golu aur Bhoot" Short, from 13 Dec: run `python3 scripts/last_video.py long` and put its URL (i) as the **first line** of the YouTube description: "▶️ Poori kahani (5 min) dekho: <url>", (ii) at the end of the Metricool `firstCommentText` ("Poori 5 min wali kahani 👉 <url>"), and (iii) in the Facebook Reel caption. Keep the "⏮️ Pichhla part" line as the second line where it applies. Links in a Short's description are not clickable inside the Shorts player, so the run's report to the owner must also say "YouTube Studio > is Short > Related video: <url>" so the owner can set that clickable link by hand. If the script prints nothing, leave the lines out.

> **12 Dec 2026, later (owner): "YouTube mai horror comedy rkho or story m v thodi thodi comedy".** The Mon/Wed/Fri YouTube comedy Short is now **horror-comedy**: a spooky setup (dark room, bhoot, haunted house, a noise at night) that turns funny, with the same recurring cast every time (darpok Golu, fearless Dadi, show-off Gupta ji, one friendly ghost) and a question/shock title; never really frightening, family-safe, no science. The horror parts (Tue/Thu) and the weekend long videos get **a little comedy**: 1-2 comic-relief beats in a horror Short (2-4 in the Sunday film), never in the opening hook, the scariest moment or the ending; the Saturday story gets a light joke at least every 30-40 s.

Daily 1-minute Hindi shorts for **@bablu.masterji**, made and posted automatically
(Instagram Reel and Facebook Reel via Windsor.ai, YouTube Short via Metricool).

**Every cartoon film (daily horror, weekend long video, any story or demo) follows the standing rules at the top of
`ANIM_RUN.md`** (owner, 10 and 13 Dec 2026): one body that faces where it goes, people who talk facing each other (not the camera),
many backgrounds and scenes, a light
tune under the whole video, people filmed from a comfortable distance (no long close-ups), a living background
(`anim/gn/life.py`). `anim/tools/film_check.py` must end with `OK` before a film is rendered or posted.

**Weekly plan since 12 Dec 2026 (owner, after reading the channel data): Instagram gets the comedy-science skit,
YouTube gets stories and comedy.** Data (last 4 weeks): on Instagram the comedy skits with a science punchline got
~1,100-1,800 views each ("isme grout bhar denge" 7,340), plain explainers ~140 and horror ~200; on YouTube comedy
skits kept 50-77% of each view, horror 30-44%, and Part 2/3 of a horror story lost new viewers (Flat 404: 767 / 123 /
5). The owner ("theek hai 4 point kr do enable") took all four fixes: Instagram skit instead of the plain explainer,
every horror part understandable on its own, more comedy days, check Studio for labels or claims.

| Video | Made by | Posted on | Days | Live (IST) | Log | YouTube playlist |
|---|---|---|---|---|---|---|
| Comedy skit with a science punchline (Masterji ki Class), 20-35 s, built on a current trend | `SKIT_RUN.md` (old skit engine, no 2d hybrid) | **Instagram only** | every day | **4:00 PM** | `topics/skits_used.csv` | none |
| **"Golu aur Bhoot"** trending horror-comedy Short, 30-40 s (no science), flat cartoon | `COMEDY_RUN.md` | **YouTube Shorts + Facebook Reels** | **Mon, Wed, Fri** | **6:00 PM** | `topics/comedy_used.csv` | `PLUHOs8gHURME` "Desi Comedy 😂 Golu aur Family" |
| "Raat ki Kahani" horror Short, 55-62 s, one **2-part** story a week | `ANIM_RUN.md` + `HORROR_RUN.md` | **YouTube Shorts + Facebook Reels** | **Tue, Thu** (Part 1, 2) | **6:00 PM** | `topics/horror_used.csv` (`<slug> N/2`) | `PLDlN13IblbOs` "Raat ki Kahani 👻 Hindi Horror Stories" |
| "Shanivaar ki Kahani", ~5 min 16:9 normal story | `LONG_RUN.md` | YouTube (normal video) | Sat | 6:00 PM | `topics/long_used.csv` | `PLPXHj35rHj8c` "Gaon ki Kahaniyan 📖 Hindi Stories" |
| "Raat ki Kahani: Poori Kahani", ~5 min 16:9, the week's horror story | `LONG_RUN.md` | YouTube (normal video) | Sun | 6:00 PM | `topics/long_used.csv` | `PLDlN13IblbOs` |

Never post a horror or YouTube-comedy video on Instagram, never the Instagram skit on YouTube or Facebook. Every
YouTube video goes into its playlist after it is live (Windsor connector `youtube`, account `97814`, action
`add_video_to_playlist`). The plain science explainer (`DAILY_RUN.md`) is no longer posted; its posting, report and
monetisation sections are still used by the other runs.

**Horror parts stand alone (12 Dec 2026):** the first 3 seconds carry a one-line spoken hook: the scary premise
(Part 1) or a recap of the story so far (Part 2). The YouTube title starts with a scary question or shock line, the
part number only near the end ("<scary question> 😱 | Part 2 | Hindi Horror Story #shorts"). A queued 3-part plan is
rewritten as 2 parts before its Part 1.

**Next-part wording:** never "kal". Horror Part 1 (Tuesday) ends on "PART 2" + "GURUVAAR SHAAM 6 BAJE"; Part 2
(Thursday) on "NAYI KAHANI" + "MANGALVAAR SHAAM 6 BAJE", caption adding "Poori kahani Ravivaar shaam 6 baje".
Comedy end card: "NAYA COMEDY" + BUDHVAAR (Monday) / SHUKRAVAAR (Wednesday) / SOMVAAR (Friday) SHAAM 6 BAJE.

The 4 PM Instagram run starts about 1:40 PM IST (after the Gemini quota resets at 1:30 PM) and is done by about
4:15 PM; the 6 PM run (comedy or horror) starts about 4:10 PM. Both use the `voice` branch (replaced by every voice
job) and the `gh-pages` branch (replaced by every `scripts/publish_pages.sh` call). So: the 4 PM run pushes no
storyboard after 4:00 PM and publishes nothing after 5:30 PM; the 6 PM run pushes its storyboard (voice) any time
after it starts, but calls `publish_pages.sh` only once the 4 PM run has logged today's row in `topics/skits_used.csv`
(or `topics/used.csv`) or it is after 5:35 PM IST (fetch `origin/main` and check; wait in 5-minute steps).

(10-12 Dec: explainer on Instagram, horror Mon/Wed/Fri in 3 parts, comedy Tue/Thu. Before 10 Dec the explainer also
went to YouTube Shorts and horror ran Monday-Friday; see git history.)

Scheduled tasks (all in IST): "Bablu Masterji Instagram comedy-science skit (4 PM)" starts 1:41 PM daily
(SKIT_RUN.md); "Bablu Masterji comedy Short: YouTube + Facebook (6 PM, Mon/Wed/Fri)" and "Bablu Masterji horror
Short: YouTube + Facebook (6 PM, Tue + Thu)" start 4:11 PM (ANIM_RUN.md / COMEDY_RUN.md); "Bablu Masterji Saturday
story" and "Bablu Masterji Sunday horror" start 1:47 PM (LONG_RUN.md, 16:9, 6 PM); "Bablu Masterji comment replies"
at 10:17 AM, 7:17 PM and 11:17 PM (ENGAGE_RUN.md). Voices: Gemini (keys 1, 2, 3; the free quota resets 1:30 PM IST),
Sarvam only as a fallback. "Gaon ki Kahani" (`KAHANI_RUN.md`) has no scheduled task; the Instagram skit
runs by `SKIT_RUN.md` again since 12 Dec 2026.

| Path | What it holds |
|---|---|
| `ANIM_RUN.md` | How the daily videos are drawn, voiced, rendered, checked and posted; the horror run |
| `LONG_RUN.md` | The weekend ~5-minute 16:9 YouTube videos (Saturday new story, Sunday full horror story), 6 PM |
| `KAHANI_RUN.md` | The daily normal-story run ("Gaon ki Kahani") |
| `anim/` | The drawing code: `gn/toon.py` (flat cartoon engine), `video/` (text, sound), `tools/`, `stories/<story>/film.py` |
| `topics/kahani_ideas.md`, `topics/kahani_series/`, `topics/kahani_used.csv` | Idea queue, 3-part plans and post log of the normal stories |
| `COMEDY_RUN.md` | The Monday/Wednesday/Friday trending comedy Short (YouTube + Facebook, 6 PM) |
| `HORROR_RUN.md` | Horror story rules, which part today, voices, captions, posting (its sets and render notes are the old engine) |
| `topics/horror_sources.md` | Horror story queue from 14 Dec 2026: public-domain classics and famous place legends, with credit lines (HORROR_RUN.md section 2) |
| `topics/horror_ideas.md` | Made-up story ideas (used only when the sources queue is empty) |
| `topics/horror_series/<story>.md` | The plan of each story (2 parts since 12 Dec 2026), written on its Part 1 day |
| `topics/horror_used.csv` | Log of every horror post (`series_part` = `<story> N/3`) |
| `storyboards/` | Every video's storyboard JSON (horror: `<date>-horror-<story>-p<N>.json`) |
| `ready/` | An owner-approved finished video the next scheduled run posts instead of making one |
| `queue/` | Extra videos a live session posts at set times (the scheduled run leaves it alone) |
| `engine/` | The render engine: `scripts/make_short.py`, `assets/skit.html` (skits and horror), `assets/player.html` (explainers) |
| `scripts/get_voice.sh` | Waits for the GitHub voice job (Gemini / Sarvam) and copies the clips |
| `scripts/tighten_voice.sh` | Shortens long pauses and speeds narration up slightly (horror) |
| `scripts/publish_pages.sh` | Puts a video on GitHub Pages so Instagram, YouTube and Facebook can fetch it (replaces what was there) |
| `SKIT_RUN.md` | The daily Instagram comedy-science skit (since 12 Dec 2026; no 2d hybrid); its joke and cast rules are also used by COMEDY_RUN.md |
| `DAILY_RUN.md` | The plain explainer run (not posted since 12 Dec 2026); its posting/report sections are still used |

Flow of each run: part decided (continue the running story or plan a new one) → script → storyboard pushed
(the voice workflow makes the clips) → `film.py` drawn in code → frames checked → video rendered → `frame_check.py`
→ GitHub Pages → skit on Instagram (4 PM) / comedy or horror on YouTube + Facebook (6 PM) → playlist → log → report.

Videos live only on the `gh-pages` branch, which is replaced every day, so the repo stays small.
No passwords or API keys are stored here.
