# Bablu Masterji Shorts

Hindi cartoon videos for **@bablu.masterji** (Instagram, YouTube, Facebook), made in code and posted automatically
by scheduled tasks. The scheduled tasks' own prompts carry the details of each run; this file is the map.

> **Weekly plan since 14 Dec 2026 night (owner): "ab se hamesha real story hi dalna... esi madeup story nhi",
> "moral or bedtime story shi hai like panchtantra ki kahaniyan", "Monday to Friday 5 din yhi chla, Saturday or
> Sunday ko real stories horror ya real based normal stories long video dalna".** No made-up stories any more:
> every story on YouTube and Facebook comes from a real source (a public-domain classic or folk tale, or a famous
> legend of a real place), retold in our own words with a credit line. The made-up "Golu aur Bhoot" horror-comedy
> (Mon/Wed/Fri, one episode posted 14 Dec and taken down the same night, owner: "maza nhi aaya isme") and the
> Tue/Thu 2-part horror Shorts are **stopped**; their scheduled tasks are turned off.
>
> **Mon-Fri 6 PM slot since 16 Dec 2026: "Challenge Kahani"** (45-60 s, YouTube Shorts + Facebook Reel; formats
> Birbal se Tez? / Betaal ka Sawaal / Chor Pakdo in rotation): see `CHALLENGE_RUN.md` (it replaces the "Bedtime
> Kahani" row below where they differ; queue `topics/challenge_sources.md`, log `topics/challenge_used.csv`).

| Video | Guide | Posted on | Days | Live (IST) | Story queue | Log | YouTube playlist |
|---|---|---|---|---|---|---|---|
| Comedy skit with a science punchline, 20-35 s, 9:16, built on a fresh, specific trend | `SKIT_RUN.md` 2a-2c + the task prompt | **Instagram only** | every day | **4:00 PM** | `topics/skit_ideas.md` (fallback) | `topics/skits_used.csv` | none |
| **"Bedtime Kahani"**: a moral story (Panchatantra, Hitopadesha, Jataka, Tenali/Birbal/Sheikh Chilli folk tales, Aesop...), 2-3 min, 9:16 | `MORAL_RUN.md` | **YouTube Shorts + Facebook (normal Page video, over 90 s)** | **Mon-Fri** | **6:00 PM** | `topics/moral_sources.md` | `topics/moral_used.csv` | `PLPXHj35rHj8c` "Gaon ki Kahaniyan 📖 Hindi Stories" |
| "Shanivaar ki Kahani": a ~5 min 16:9 normal story from a real source | `LONG_RUN.md` | YouTube (normal video) | **Sat** | **6:00 PM** | `topics/kahani_sources.md` | `topics/long_used.csv` | `PLPXHj35rHj8c` |
| "Raat ki Kahani": a ~5 min 16:9 complete horror story from a real source | `LONG_RUN.md` + `HORROR_RUN.md` section 2 | YouTube (normal video) | **Sun** | **6:00 PM** | `topics/horror_sources.md` | `topics/long_used.csv` | `PLDlN13IblbOs` "Raat ki Kahani 👻 Hindi Horror Stories" |

Never post a YouTube/Facebook story on Instagram, never the Instagram skit on YouTube or Facebook.

**Real sources only (14 Dec 2026).** Two kinds (the same test as `HORROR_RUN.md` section 2, "Stories from a source"):
- **A classic whose copyright has ended:** the author died more than 60 years ago (India: life + 60) **and** it was
  first published before 1931 (USA). Folk collections (Panchatantra, Hitopadesha, Jataka, Kathasaritsagara, Baital
  Pachisi, Simhasan Battisi, Tenali Raman / Akbar-Birbal / Sheikh Chilli folk tales, Thakurmar Jhuli), Aesop, Grimm,
  Andersen, Tolstoy's tales, Tagore, Premchand stories published before 1931, Kipling, Saki, M. R. James, Poe...
  Never a modern author, a film, a TV serial (nor a TV show's version or character looks), another channel's video
  or a translation's text: retell in our own Hindi words with our own scenes.
- **A famous legend of a real place in India**, told as a legend ("log kehte hain"), never as a "sachchi ghatna";
  no real crime, accident or tragedy, no living person, nothing about caste or religion.
- Every caption/description carries a credit line ("Kahani: <source> ki '<title>' par aadharit" / "Ye <jagah> ki ek
  mashhoor lok-katha par aadharit kahani hai") and "🎙️ AI voice". Soften any death or cruelty to one off-screen line.

**Instagram skit rules (14 Dec 2026 night, owner: "theek hai").** The "Pord" skit (a fresh, specific catchphrase)
got 1,314 views with 26% swiping away in the first 3 seconds; the "2026 recap" skit (a broad trend everyone was
posting) got 96 with 38%; the others 140-250 with 37-51%. So: (a) only a specific catchphrase, word or format that
started trending in the last 3-7 days, never a broad seasonal/generic theme; (b) the trend word is in the on-screen
hook on frame 1 and in the first spoken line within 2 seconds, with movement from frame 1.

> **Posting via Meta's own API (14 Dec 2026, Windsor trial ending):** Instagram Reels (4 PM skit) and Facebook videos
> (6 PM moral stories; over 90 s they go up as a normal Page video, target `facebook_video`) are posted with `scripts/meta_post.sh posts/<name>.json` → workflow `meta-post` → result in
> `status/<name>.json` on the `meta` branch (see the docstring of `scripts/meta_post.py`). The token is the repo
> secret `IG_ACCESS_TOKEN` (a Facebook user token for the "Bablu Masterji" Page with Instagram linked; never expires;
> checked 14 Dec). Other modes of the same workflow: `{"check": true}` checks the token; `{"insights": true, "limit": 10}`
> reads the latest Instagram Reels' views, reach, skip rate (`reels_skip_rate`) and watch time (read-only; use it for
> Instagram numbers instead of Windsor); `{"delete_facebook_video": "<id>"}` deletes a Facebook Reel (owner request
> only). Windsor stays only as a fallback (posting, YouTube playlists) while its trial lasts. YouTube still goes
> through Metricool. Never print a token: the repo and its Action logs are public.

> **Every YouTube Short links the latest long video (owner, 12 Dec 2026, 11 PM).** Run `python3 scripts/last_video.py
> long` and put its URL (i) as the **first line** of the YouTube description: "▶️ Poori kahani (5 min) dekho: <url>",
> (ii) at the end of the Metricool `firstCommentText` ("Poori 5 min wali kahani 👉 <url>"), and (iii) in the Facebook
> Reel caption. Links in a Short's description are not clickable in the Shorts player, so the run's report also says
> "YouTube Studio > is Short > Related video: <url>" for the owner to set by hand. If the script prints nothing,
> leave the lines out.

**Every cartoon film follows the standing rules at the top of `ANIM_RUN.md`** (owner, 10 and 13 Dec 2026): one body
that faces where it goes, people who talk facing each other (not the camera), many backgrounds and scenes, a light
tune under the whole video, people filmed from a comfortable distance (no long close-ups), a living background
(`anim/gn/life.py`). `anim/tools/film_check.py` must end with `OK` before a film is rendered or posted. Every video
is made in the new engine (`anim/gn/toon.py`, the flat cartoon look; owner 14 Dec: "new video engine se"); the old
`engine/make_short.py` engine is no longer used for posts. Recurring casts live in `anim/cast/` (`instagram.py` for
the Instagram skit, `animals.py` for the moral-story animals, `README.md` for looks and voices) and are reused
unchanged so characters look the same every day. A light joke or funny moment inside a story is welcome (owner,
12 Dec: comedy keeps viewers).

**Timing.** The 4 PM Instagram run starts about 1:41 PM IST (after the Gemini quota resets at 1:30 PM) and is done
by about 4:15 PM; the Mon-Fri moral-story run starts 4:11 PM; the weekend long-video runs start 1:47 PM. They share
the `voice` branch (replaced by every voice job) and the `gh-pages` branch (replaced by every
`scripts/publish_pages.sh` call). So: the 4 PM run pushes no storyboard after 4:00 PM and publishes nothing after
5:30 PM; the 6 PM runs call `publish_pages.sh` only once the 4 PM run has logged today's row in
`topics/skits_used.csv` or it is after 5:35 PM IST (fetch `origin/main` and check; wait in 5-minute steps). A 6 PM
video not ready by 7:30 PM is not posted; the owner gets the video and the reason.

**Scheduled tasks (IST):** "Bablu Masterji Instagram science skit, new engine (4 PM)" daily 1:41 PM; "Bablu
Masterji moral/bedtime story Short: YouTube + Facebook (6 PM, Mon-Fri)" 4:11 PM; "Bablu Masterji Saturday story:
5-min YouTube video (6 PM)" and "Bablu Masterji Sunday real horror story: 5-min YouTube video (6 PM)" 1:47 PM;
"Bablu Masterji comment replies" 10:17 AM, 7:17 PM and 11:17 PM (`ENGAGE_RUN.md`). Turned off on 14 Dec: the "Golu
aur Bhoot" comedy (two copies) and the Tue/Thu horror Short. Voices: Gemini (keys 1, 2, 3; the free quota resets
1:30 PM IST), Sarvam only as a fallback.

History: before 14 Dec the weekday 6 PM slot was "Golu aur Bhoot" horror-comedy (Mon/Wed/Fri, `COMEDY_RUN.md`) and
a 2-part horror Short (Tue/Thu, `ANIM_RUN.md` + `HORROR_RUN.md`), and Sunday retold that week's horror story; 10-12
Dec horror ran Mon/Wed/Fri in 3 parts; before 10 Dec the explainer also went to YouTube. See git history.

| Path | What it holds |
|---|---|
| `MORAL_RUN.md` | The Mon-Fri "Bedtime Kahani" moral-story Short (YouTube + Facebook, 6 PM) |
| `LONG_RUN.md` | The weekend ~5-minute 16:9 YouTube videos (Saturday real normal story, Sunday real horror story), 6 PM |
| `ANIM_RUN.md` | How every film is drawn, voiced, rendered and checked (standing rules at the top); its horror-Shorts schedule is history |
| `HORROR_RUN.md` | Horror content rules, "Stories from a source", voices, captions (used by the Sunday film); its weekday-Shorts schedule is history |
| `KAHANI_RUN.md` | Normal-story tone, voices, drawing and posting notes (used by the Saturday film and the moral stories); its "original only" rule is replaced by real sources |
| `SKIT_RUN.md` | Joke, hook and first-2-seconds rules for the Instagram skit (sections 2a-2c); its engine sections are out of date |
| `DAILY_RUN.md` | Fact-checking, monetisation, titles and report sections (still used); the plain explainer is not posted |
| `ENGAGE_RUN.md` | The comment-reply run |
| `COMEDY_RUN.md` | Stopped 14 Dec 2026 ("Golu aur Bhoot" comedy); kept for history |
| `anim/` | The drawing code: `gn/toon.py` (flat cartoon engine), `gn/people.py`, `gn/life.py`, `cast/`, `video/` (text, sound), `tools/` (`film_check.py`, `frame_check.py`, `voice_prep.py`), `stories/<story>/film.py` |
| `topics/moral_sources.md`, `topics/moral_used.csv` | Moral-story queue (created on the first run) and post log |
| `topics/kahani_sources.md` | Saturday real-story queue (created on the first Saturday run) |
| `topics/horror_sources.md` | Horror queue: public-domain classics and famous place legends, with credit lines |
| `topics/long_used.csv` | Log of the weekend long videos |
| `topics/skits_used.csv`, `topics/skit_ideas.md` | Instagram skit log and fallback ideas |
| `topics/horror_used.csv`, `topics/horror_series/`, `topics/comedy_used.csv`, `topics/horror_ideas.md`, `topics/kahani_ideas.md`, `topics/long_ideas.md` | History of the stopped runs and old made-up idea queues (not used any more) |
| `storyboards/` | Every video's storyboard JSON (`<date>-<kind>-<slug>.json`) |
| `posts/` | Jobs for the `meta-post` workflow (Instagram/Facebook posts, checks, insights) |
| `ready/` | An owner-approved finished video the next scheduled run posts instead of making one |
| `queue/` | Extra videos a live session posts at set times (the scheduled run leaves it alone) |
| `scripts/get_voice.sh` | Waits for the GitHub voice job (Gemini / Sarvam) and copies the clips |
| `scripts/publish_pages.sh` | Puts a video on GitHub Pages so Instagram, YouTube and Facebook can fetch it (replaces what was there) |
| `scripts/meta_post.sh`, `scripts/meta_post.py` | Posting, checks, insights and deletes through Meta's API (see above) |
| `scripts/last_video.py` | The latest long video's URL (for the Shorts' description) |
| `engine/` | The old render engine (not used for posts any more) |

Flow of each run: story taken from its queue → script → storyboard pushed (the voice workflow makes the clips) →
`film.py` drawn in code → stills checked → video rendered → `film_check.py` / `frame_check.py` → GitHub Pages →
Instagram skit (4 PM, Meta API) / moral Short on YouTube (Metricool) + Facebook (Meta API) (6 PM) / long video on
YouTube (weekend 6 PM) → playlist → log → report.

Videos live only on the `gh-pages` branch, which is replaced every day, so the repo stays small.
No passwords or API keys are stored here.
