# Comedy run: one trending comedy Short, Tuesday and Thursday evenings

> **STOPPED 14 Dec 2026 night (owner: "maza nhi aaya isme", "ab se hamesha real story hi dalna... esi madeup story
> nhi").** The made-up "Golu aur Bhoot" horror-comedy is no longer made; its scheduled tasks are turned off and its one
> episode (six-seven, 14 Dec) was taken down. The Mon-Fri 6 PM slot is now the moral-story Short (`MORAL_RUN.md`).
> This file is kept only as history; do not run it unless the owner asks again.

> **14 Dec 2026 (owner): "new video engine se", "new character m comedy skit", "instagram pr skit science video new style mai".** Every video is now made in the new engine (`anim/gn/toon.py`, the flat cartoon look); the old `engine/make_short.py` skit engine is no longer used for posts. New recurring casts live in `anim/cast/`: `anim/cast/instagram.py` (the Instagram science-skit cast: a new Masterji plus 3-4 new desi characters, made on the first Instagram run) and `anim/cast/golu_aur_bhoot.py` (the YouTube "Golu aur Bhoot" cast: Golu, Dadi, Gupta ji and Bhoot redesigned in the new engine, made on the first comedy run), each with `anim/cast/README.md` (look, colours, voice). Later runs reuse them unchanged so characters look the same every day. Instagram: daily 4 PM science skit, 20-35 s, 9:16, new engine (see the "Bablu Masterji Instagram science skit, new engine (4 PM)" task). SKIT_RUN.md sections 2a-2c still give the joke and hook rules; its engine, storyboard-format and render sections are out of date.

> **Every YouTube Short links the latest long video (owner, 12 Dec 2026, 11 PM: "mere shorts mai mere long video ka link jarur dalna kal se").** Every horror Short and every "Golu aur Bhoot" Short, from 13 Dec: run `python3 scripts/last_video.py long` and put its URL (i) as the **first line** of the YouTube description: "▶️ Poori kahani (5 min) dekho: <url>", (ii) at the end of the Metricool `firstCommentText` ("Poori 5 min wali kahani 👉 <url>"), and (iii) in the Facebook Reel caption. Keep the "⏮️ Pichhla part" line as the second line where it applies. Links in a Short's description are not clickable inside the Shorts player, so the run's report to the owner must also say "YouTube Studio > is Short > Related video: <url>" so the owner can set that clickable link by hand. If the script prints nothing, leave the lines out.

> **Series name (owner, 12 Dec 2026: "koi v achha naam rakho"):** every Mon/Wed/Fri horror-comedy is an episode of **"Golu aur Bhoot"**: same cast every time (darpok Golu, fearless Dadi, show-off Gupta ji, and Bhoot, one friendly, slightly silly ghost with the same look in every episode; the whole cast lives in `anim/cast/golu_aur_bhoot.py`: create it on the first run, reuse it unchanged after). A small "GOLU AUR BHOOT" tag on screen in the first seconds; title "<question/shock hook> 😂👻 | Golu aur Bhoot #shorts"; end card "GOLU AUR BHOOT: <next comedy day> SHAAM 6 BAJE"; hashtags include #goluaurbhoot.

> **12 Dec 2026, later (owner): "YouTube mai horror comedy rkho or story m v thodi thodi comedy".** The Mon/Wed/Fri YouTube comedy Short is now **horror-comedy**: a spooky setup (dark room, bhoot, haunted house, a noise at night) that turns funny, with the same recurring cast every time (darpok Golu, fearless Dadi, show-off Gupta ji, one friendly ghost) and a question/shock title; never really frightening, family-safe, no science. The horror parts (Tue/Thu) and the weekend long videos get **a little comedy**: 1-2 comic-relief beats in a horror Short (2-4 in the Sunday film), never in the opening hook, the scariest moment or the ending; the Saturday story gets a light joke at least every 30-40 s.

> **12 Dec 2026 (owner), read first:** comedy now runs **Monday, Wednesday and Friday** (horror Tuesday/Thursday), because comedy keeps viewers far better (50-77% watched vs 30-44%). End card: BUDHVAAR (Mon) / SHUKRAVAAR (Wed) / SOMVAAR (Fri). Pick a trend different from the Instagram skit's (`topics/skits_used.csv`). This overrides the Tue/Thu wording below. The README's top box has the full weekly plan.

Owner decisions, 10 Dec 2026: YouTube carries only stories and comedy, Instagram only science. On weekdays the
6 PM Short is horror on Monday, Wednesday and Friday and **comedy on Tuesday and Thursday** ("horror story 3 part
mai hai to use 3 din chalo or comedy wali 2 din"). Comedy is **pure comedy** (no science punchline, no Masterji
class segment) and takes its idea from **what is trending these days** ("comedy k liye aajkl k trending videos k
concept le skte ho"). It goes to **YouTube Shorts and Facebook Reels**, never Instagram, and into the YouTube
playlist `PLUHOs8gHURME` ("Desi Comedy 😂 Golu aur Family"). Scheduled task: "Bablu Masterji comedy Short:
YouTube + Facebook (6 PM, Tue/Thu)", starts 4:11 PM IST. The task prompt holds the full steps; this file is the
summary a run or a human can check.

Why trends: the "isme grout bhar denge" skit, built on a trending catchphrase, was the channel's best performer
(almost 4k Instagram views, 25-26 Nov 2026).

## Rules
- **Look:** flat cartoon (`anim/gn/toon.py`), classic 2D, never 3D, everything drawn by code, nothing paid. The
  standing rules at the top of `ANIM_RUN.md` apply (Walker bodies, people who talk facing each other and not the camera, many places, a light tune, talks filmed from a
  comfortable distance, a living background from `anim/gn/life.py`, `film_check.py` OK).
- **Writing:** `SKIT_RUN.md` sections 2a, 2b and 2c (joke quality, relatable desi moments, hook on frame 1, cold
  open, loop ending); ignore every science and Masterji-class part. 30-40 s (checks accept 28-45 s), 2-3 places,
  full-body motion. Cast and Gemini voices as in `SKIT_RUN.md` section 2 (Golu, Mummy, Papa, Dadi, Pinky, Bunty,
  Sharma Aunty, Gupta Uncle...).
- **Trend:** web search for 3-5 Indian meme trends, catchphrases or viral Reel/Shorts formats of the last 1-2 weeks;
  pick an unused one (`topics/comedy_used.csv`) that is family-safe. Use only the idea or catchphrase: never copy a
  creator's video, script, audio or characters; no real people, celebrities, politicians, brands or copyrighted
  characters; nothing mocking a religion, caste, region or community; original jingle and voices, never a trending
  song. The trend keyword goes in the hook and the title.
- **Files:** `anim/stories/comedy-<slug>/`, `storyboards/<date>-comedy-<slug>.json`; an owner-approved
  `ready/<date>-comedy-*.json` is posted instead of a new film.
- **End card:** "NAYA COMEDY" + "GURUVAAR SHAAM 6 BAJE" (Tuesday) / "MANGALVAAR SHAAM 6 BAJE" (Thursday).
- **Post:** `scripts/publish_pages.sh` only after the explainer has logged today's row in `topics/used.csv` or after
  5:35 PM IST. YouTube Short via Metricool (brand 8158859, category COMEDY, `madeForKids` false,
  `isAiGeneratedContent` false, title "<hook with trend keyword> 😂 #shorts", first comment = the question) for
  18:00 IST; Facebook Reel via Windsor (`facebook_organic`, account 1473702775829521, `create_reel`) at 17:58-18:02.
  Not ready by 19:30 IST or a check fails: do not post, tell the owner.
- **Playlist:** after 18:00, add the video to `PLUHOs8gHURME` (Windsor `youtube`, account 97814,
  `add_video_to_playlist`).
- **Log:** `topics/comedy_used.csv` (`date,slug,trend,status,youtube_url,facebook_url`), commit, push to main.
