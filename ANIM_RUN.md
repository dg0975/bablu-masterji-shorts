# ANIM_RUN.md: the channel's daily code-drawn videos (flat cartoon look)

> **14 Dec 2026 night (owner), read first:** no made-up stories any more, and the weekday horror Shorts are stopped:
> Mon-Fri 6 PM is the moral-story Short (`MORAL_RUN.md`), Saturday and Sunday the real-source long videos
> (`LONG_RUN.md`). Everything in this file about **how a film is drawn, voiced, rendered and checked** (the standing
> rules box, sections 1-3) still applies to every film. Section 0 ("today's job"), the horror days, parts and end
> cards, and section 4's horror posting are history. The README has the current plan.

> **14 Dec 2026 (owner): "new video engine se", "new character m comedy skit", "instagram pr skit science video new style mai".** Every video is now made in the new engine (`anim/gn/toon.py`, the flat cartoon look); the old `engine/make_short.py` skit engine is no longer used for posts. New recurring casts live in `anim/cast/`: `anim/cast/instagram.py` (the Instagram science-skit cast: a new Masterji plus 3-4 new desi characters, made on the first Instagram run) and `anim/cast/golu_aur_bhoot.py` (the YouTube "Golu aur Bhoot" cast: Golu, Dadi, Gupta ji and Bhoot redesigned in the new engine, made on the first comedy run), each with `anim/cast/README.md` (look, colours, voice). Later runs reuse them unchanged so characters look the same every day. Instagram: daily 4 PM science skit, 20-35 s, 9:16, new engine (see the "Bablu Masterji Instagram science skit, new engine (4 PM)" task). SKIT_RUN.md sections 2a-2c still give the joke and hook rules; its engine, storyboard-format and render sections are out of date.

> **Every YouTube Short links the latest long video (owner, 12 Dec 2026, 11 PM: "mere shorts mai mere long video ka link jarur dalna kal se").** Every horror Short and every "Golu aur Bhoot" Short, from 13 Dec: run `python3 scripts/last_video.py long` and put its URL (i) as the **first line** of the YouTube description: "▶️ Poori kahani (5 min) dekho: <url>", (ii) at the end of the Metricool `firstCommentText` ("Poori 5 min wali kahani 👉 <url>"), and (iii) in the Facebook Reel caption. Keep the "⏮️ Pichhla part" line as the second line where it applies. Links in a Short's description are not clickable inside the Shorts player, so the run's report to the owner must also say "YouTube Studio > is Short > Related video: <url>" so the owner can set that clickable link by hand. If the script prints nothing, leave the lines out.

> **12 Dec 2026, later (owner): "YouTube mai horror comedy rkho or story m v thodi thodi comedy".** The Mon/Wed/Fri YouTube comedy Short is now **horror-comedy**: a spooky setup (dark room, bhoot, haunted house, a noise at night) that turns funny, with the same recurring cast every time (darpok Golu, fearless Dadi, show-off Gupta ji, one friendly ghost) and a question/shock title; never really frightening, family-safe, no science. The horror parts (Tue/Thu) and the weekend long videos get **a little comedy**: 1-2 comic-relief beats in a horror Short (2-4 in the Sunday film), never in the opening hook, the scariest moment or the ending; the Saturday story gets a light joke at least every 30-40 s.

Source of truth for how the daily videos are drawn, voiced, rendered and posted. Each run is a fresh session
with no memory of earlier runs; everything it needs is in this repo.

> **Standing rules for EVERY film made with the cartoon engine, from 10 Dec 2026**: daily horror parts, weekend
> long videos, normal stories, one-off stories and demos. The owner: "make sure ki ab se koi bhi video aise hi
> bane, na ki sirf upar wali video ke liye hi ye change ho."
> 1. **One body that faces where it goes, and people who talk face each other.** Every walk is a
>    `toon.Walker`; never slide a person across the picture with `step=` and `flip=`. Two people in a talk
>    stand in a three-quarter view turned to each other, eyes on each other
>    (`turn=toon.face_to(x, other_x)`), not side by side staring at the camera (13 Dec 2026: "log jab ek
>    doosre se baat kar rahe hon to ek doosre ko face karke bolne chahiye, na ki seedhe camera ki taraf").
> 2. **Many backgrounds and scenes.** At least 4 in a 60 s part (3 in a 30 s story, 8 in a long video); no
>    background held longer than 15 s (30 s in a long video); no shot longer than 10 s.
> 3. **A light tune under the whole video.** `sfx.tune(...)` in `mix()`, soft, behind the voices.
> 4. **Filmed from a comfortable distance (13 Dec 2026).** "Bolte hue character ko zyada zoom par na rakhe, usse
>    achha zoom out karke ..." People talk in a wide or medium shot, both of them and the place in the picture
>    (`toon.framing(people, 1.2)`). A close-up (a person drawn bigger than 1.45 = figure scale x zoom) is a
>    short beat: at most 15% of the film, never longer than 3 s.
> 5. **A living background (13 Dec 2026).** "Background mein aur achhe-achhe movement, jisse ye ek cartoon movie
>    jaisa lage ... background mein bhi movement ho." Behind and around the people at least two things move in
>    every shot (`anim/gn/life.py`: clouds, birds, trees in the wind, smoke, washing on a line, a dog, hens, a
>    cat, people passing by, fireflies, fog, a fan, a curtain ...), and a place is drawn in depth layers
>    (`c.far(k)`), so a moving camera shows depth.
>
> The how is in ANIM_RUN.md section 2 ("Movement", "The camera keeps its distance", "A living background",
> "Many backgrounds in every film", "The tune"). They are built into the shared engine (`anim/gn/toon.py`,
> `anim/gn/life.py`, `anim/video/sfx.py`, `anim/video/build.py`), not into one film.
> `python3 anim/tools/film_check.py anim/stories/<story folder>` checks all five (who faces whom, 4 and 5 by
> drawing sample frames) and **must end with `OK` before a film is rendered or posted**; `anim/tools/frame_check.py` then
> checks the finished video. Only `tapakti-chhat` and `sunsaan-sadak` pass all five: every other film in
> `anim/stories/` was finished before 13 Dec. Take the story structure of those, never their close-ups on a
> bare background, hand-slid walks, long shots or silent mixes.

> **Newest owner decision, read first (12 Dec 2026).**
> **Weekly plan since 12 Dec 2026 (owner, after reading the channel data): Instagram gets the comedy-science skit,
> YouTube gets stories and comedy.** Data (last 4 weeks): on Instagram the comedy skits with a science punchline got
> ~1,100-1,800 views each ("isme grout bhar denge" 7,340), plain explainers ~140 and horror ~200; on YouTube comedy
> skits kept 50-77% of each view, horror 30-44%, and Part 2/3 of a horror story lost new viewers (Flat 404: 767 / 123 /
> 5). The owner ("theek hai 4 point kr do enable") took all four fixes: Instagram skit instead of the plain explainer,
> every horror part understandable on its own, more comedy days, check Studio for labels or claims.
>
> | Video | Made by | Posted on | Days | Live (IST) | Log | YouTube playlist |
> |---|---|---|---|---|---|---|
> | Comedy skit with a science punchline (Masterji ki Class), 20-35 s, built on a current trend | `SKIT_RUN.md` (old skit engine, no 2d hybrid) | **Instagram only** | every day | **4:00 PM** | `topics/skits_used.csv` | none |
> | Trending comedy Short, 30-40 s, pure comedy (no science), flat cartoon | `COMEDY_RUN.md` | **YouTube Shorts + Facebook Reels** | **Mon, Wed, Fri** | **6:00 PM** | `topics/comedy_used.csv` | `PLUHOs8gHURME` "Desi Comedy 😂 Golu aur Family" |
> | "Raat ki Kahani" horror Short, 55-62 s, one **2-part** story a week | `ANIM_RUN.md` + `HORROR_RUN.md` | **YouTube Shorts + Facebook Reels** | **Tue, Thu** (Part 1, 2) | **6:00 PM** | `topics/horror_used.csv` (`<slug> N/2`) | `PLDlN13IblbOs` "Raat ki Kahani 👻 Hindi Horror Stories" |
> | "Shanivaar ki Kahani", ~5 min 16:9 normal story | `LONG_RUN.md` | YouTube (normal video) | Sat | 6:00 PM | `topics/long_used.csv` | `PLPXHj35rHj8c` "Gaon ki Kahaniyan 📖 Hindi Stories" |
> | "Raat ki Kahani: Poori Kahani", ~5 min 16:9, the week's horror story | `LONG_RUN.md` | YouTube (normal video) | Sun | 6:00 PM | `topics/long_used.csv` | `PLDlN13IblbOs` |
>
> Never post a horror or YouTube-comedy video on Instagram, never the Instagram skit on YouTube or Facebook. Every
> YouTube video goes into its playlist after it is live (Windsor connector `youtube`, account `97814`, action
> `add_video_to_playlist`). The plain science explainer (`DAILY_RUN.md`) is no longer posted; its posting, report and
> monetisation sections are still used by the other runs.
>
> **Horror parts stand alone (12 Dec 2026):** the first 3 seconds carry a one-line spoken hook: the scary premise
> (Part 1) or a recap of the story so far (Part 2). The YouTube title starts with a scary question or shock line, the
> part number only near the end ("<scary question> 😱 | Part 2 | Hindi Horror Story #shorts"). A queued 3-part plan is
> rewritten as 2 parts before its Part 1.
>
> **Next-part wording:** never "kal". Horror Part 1 (Tuesday) ends on "PART 2" + "GURUVAAR SHAAM 6 BAJE"; Part 2
> (Thursday) on "NAYI KAHANI" + "MANGALVAAR SHAAM 6 BAJE", caption adding "Poori kahani Ravivaar shaam 6 baje".
> Comedy end card: "NAYA COMEDY" + BUDHVAAR (Monday) / SHUKRAVAAR (Wednesday) / SOMVAAR (Friday) SHAAM 6 BAJE.
>
> The 4 PM Instagram run starts about 1:40 PM IST (after the Gemini quota resets at 1:30 PM) and is done by about
> 4:15 PM; the 6 PM run (comedy or horror) starts about 4:10 PM. Both use the `voice` branch (replaced by every voice
> job) and the `gh-pages` branch (replaced by every `scripts/publish_pages.sh` call). So: the 4 PM run pushes no
> storyboard after 4:00 PM and publishes nothing after 5:30 PM; the 6 PM run pushes its storyboard (voice) any time
> after it starts, but calls `publish_pages.sh` only once the 4 PM run has logged today's row in `topics/skits_used.csv`
> (or `topics/used.csv`) or it is after 5:35 PM IST (fetch `origin/main` and check; wait in 5-minute steps).
>
> (10-12 Dec: explainer on Instagram, horror Mon/Wed/Fri in 3 parts, comedy Tue/Thu. Before 10 Dec the explainer also
> went to YouTube Shorts and horror ran Monday-Friday; see git history.)


**Owner decision, 9 Dec 2026:** every daily video is made in the **flat cartoon look** (`anim/gn/toon.py`; the
owner approved the samples `anim/stories/tapakti-chhat` and `anim/stories/sunsaan-sadak`). Earlier the same day
the plan was the two story videos below; **the box above replaces it** (no "Gaon ki Kahani" run is scheduled):

| Daily video | Run file | Live at (IST) |
|---|---|---|
| "Raat ki Kahani", horror series | this file, sections 0-5 | about 6:00 PM (since 9 Dec, 2 AM) |
| "Gaon ki Kahani", normal story series | `KAHANI_RUN.md` (it uses sections 2, 3 and 5 of this file) | about 7:00 PM |

Both are 55-62 s long, and every story is a 3-part series, one part a day. Everything is drawn by code (no AI
images, nothing paid), with Gemini voices from the repo's voice workflow, word-by-word subtitles and code-made
sound.

The painted graphic-novel look of 8 Dec (`anim/gn/core.py`, `anim/stories/raat-3-baje-ki-ghanti`) is not the daily
look any more; its notes are in the appendix at the end, for when the owner asks for that look. The old
`engine/make_short.py` render is not used. HORROR_RUN.md still holds the horror story rules (no gore, no child in
danger), the voice table, captions and posting details; where it talks about storyboards, sets, poses or
`make_short.py`, this file replaces it.

**Test runs (a demo for the owner):** if the task prompt says TEST RUN, make today's part completely and send
the owner the video, but do not publish it to `gh-pages`, do not post it anywhere and do not add a log row.
Commit and push the storyboard, the story plan and the part folder as usual. The next real run then finds that
part made but not posted, and posts it (see "which part today").

## Owner decisions
- **Look (9 Dec 2026):** the flat cartoon look for every daily video: solid colours, clean dark outlines,
  big-headed characters who act with the whole body, wide and medium shots that keep the place in the picture
  (13 Dec: no long close-ups, and the place itself is alive).
  The owner's reference was a bright Hindi village cartoon ("Hindi kahani" style); he asked for "same animation,
  graphics, movement" and said of the sample "han ye shi hai". Classic 2D cartoon, never 3D. Original
  characters, artwork and stories only: never copy another channel's.
- **Two posts a day (9 Dec 2026, night; platforms and days changed 10 Dec):** at 6 PM on YouTube and Facebook the
  comedy Short (`COMEDY_RUN.md`, Mon/Wed/Fri) or the horror part (this file, Tue/Thu; changed 12 Dec), and at 4 PM the
  comedy-science skit (`SKIT_RUN.md`) on Instagram only, made by separate runs (box at the top). Previously (9 Dec) a horror part plus
  a normal story part (`KAHANI_RUN.md`) by two runs.
- **Length and series (9 Dec 2026):** 55-62 s a part; every story is a 2-part series since 12 Dec 2026 (was 3), one part per horror day (Tue/Thu), each part
  ending on a cliffhanger. (8 Dec: the radio-farmaish story is dropped after Part 1.)
- **Many backgrounds, many scenes (10 Dec 2026).** "Koi bhi video boring na bane: jitne alag-alag background,
  alag-alag scene hon, utna zyada achha lagta hai." (On 9 Dec he had already called a video in one location
  dull.) So a 55-62 s part shows **at least 4 different backgrounds**, leaves a background after 15 s at the
  latest, and holds no shot longer than 10 s; a 30 s story shows at least 3. A background is a different place,
  or the same place from a clearly different side (a house from outside and its room). Get there with
  establishing shots, insert shots (the leaking roof, the register, a clock, a phone screen, hands), what he
  sees, and the place the narrator speaks of. Section 2 has the how; `film.py plan` and `frame_check.py` count.
- **A light tune under every video (10 Dec 2026).** "Background mein koi halki-halki tune bhi bajti rahe to
  achha lagta hai." Every film has `sfx.tune(...)` under it from the first second: `'eerie'` (a slow, sad
  music-box lullaby) for horror, `'desi'`, `'lofi'` or `'funky'` for other stories. Soft, under the voices; in
  horror it falls silent together with the other sound before the scare. One seed per story, so the three
  parts share their tune and the next story gets another.
- **Post time:** horror live around **6:00 PM IST on YouTube and Facebook only** (9 Dec 2026, 2 AM; previously
  4 PM, and before that Instagram too). Instagram gets the science explainer (top of this file). The normal story
  goes live around 7:00 PM IST: the owner asked for "alag-alag time" on 9 Dec without naming one, so 7 PM was
  set by the session that wrote this; change it here and in KAHANI_RUN.md when he names a time.
- **A new place and new people for every story (9 Dec 2026).** The owner rejected a film that reused the last
  film's hut and the same doll in new clothes ("same background rakha, same character, kyu?"). So each *story*
  gets a place drawn for it and people who differ in shape, not only in colour. The three parts of one story
  keep the same places and people. Never the place, or the lead's look, of the previous story of either series.
- **Horror must frighten (9 Dec 2026).** Of a cute cartoon in blue light the owner said "horror video darawna
  bilkul bhi nahi hai". Section 2 has the staging he then approved (`sunsaan-sadak`: "bahut badhiya").
- **One body, and it faces where it goes (9 Dec 2026, late night).** Of the first cartoon films the owner said:
  "body ki movements aur smooth kar sakte hain? abhi parts alag-alag dikhte hain; aage-peeche jaane mein face bhi
  sirf ek hi taraf ko rehta hai." The people were dolls seen from the front, sliding sideways with arms and legs
  stuck on. Since then `toon.Villager` is drawn as one joined body that can turn, and `toon.Walker` walks it
  (section 2, "Movement"). Every film from now on, **including the remaining parts of a running story**, moves
  people that way: nobody slides across the picture facing us, and people who talk are turned to each other.
- **The camera keeps its distance, and the background lives (13 Dec 2026).** After the first week of cartoon
  films: "background mein aur achhe-achhe movement kaise la sakte hain jisse ye ek cartoon movie jaisa lage? aur
  bolte hue character ko zyada zoom par na rakhe, usse achha zoom out karke background mein bhi movement ho."
  The films had cut to a big talking head on a plain backdrop for every line. Now a talk is a two-shot from a
  distance, close-ups are rare and short, and every place has things that move by themselves (`anim/gn/life.py`).
  Section 2, "The camera keeps its distance" and "A living background"; `film_check.py` measures both.
- Everything free. Never ask for, print or handle API keys.

## 0. Today's job (horror)
1. `ready/<today>-*.json` (owner-approved video) and the "already posted today" check work exactly as
   HORROR_RUN.md section 0. Files named `ready/<today>-kahani-*.json` belong to the other run: leave them.
2. Find the running story: the story of the **last row of `topics/horror_used.csv`** (column `series_part`), if
   that row is part 1 or 2 of it (ignore radio-farmaish). Today's part = next part number. A plan in
   `topics/horror_series/` with no posted part (e.g. `hungry-stones.md`, made with a test Part 1 on 10 Dec) is the
   **next** story in line: start it only after the running story's last part is posted. If none is running, start
   the queued plan if there is one, otherwise take the next story as HORROR_RUN.md section 1 says, write the story plan in `topics/horror_series/<slug>.md`
   (title, the people with names, looks and voices, the place or places, one paragraph per part with its
   cliffhanger, the twist in the last part), commit it, and make Part 1.
   If `anim/stories/<slug>-p<N>/film.py` for today's part already exists (a test run made it), do not write it
   again: copy that part's storyboard to `storyboards/<today>-horror-<slug>-p<N>.json`, push it (new voice
   clips), run `voice_prep.py` into the same folder, then render, check and post as usual.
3. The folders in `anim/stories/` without `-p<N>` (`sunsaan-sadak`, `raat-ka-mehmaan`, `dadi-ka-call`,
   `tapakti-chhat`, `raat-3-baje-ki-ghanti`) are finished samples, not running series: copy their code, never
   continue or retell their stories, and do not reuse their places or people.

## 1. Script and voices
- 9-12 short Hindi lines (Devanagari), 40-48 s of speech, leaving 8-12 s for silent acting, the scares and the
  end card (total 55-62 s). The voices set the length: the horror narrator speaks about 2 words a second, so
  count the words (80-95) before the voice job. Narrator Gemini `Algieba` (off-screen) plus 1-2 character voices
  from the HORROR_RUN.md table, each line with a `style`. The people on screen speak wherever they can
  (HORROR_RUN.md: dialogue over narration). Parts 2+ open with a one-line narrator recap.
- Voice storyboard: copy `storyboards/2026-12-09-horror-sunsaan-sadak-30s.json` and keep its top-level fields
  (`"kind":"skit","theme":"horror","look":"toon"`). Set `title`, `hook`, `series` (`"<STORY TITLE> · PART N/3"`)
  and `post_title`, the cast voices, and the beats' `who`, `say` and `style` (only these are used; the pictures
  come from `film.py`). Save as `storyboards/<date>-horror-<slug>-p<N>.json`, commit and push to `main` (that
  starts the voice job), then:
  ```
  bash scripts/get_voice.sh storyboards/<file>.json work/voice_raw
  python3 anim/tools/voice_prep.py storyboards/<file>.json work/voice_raw anim/stories/<slug>-p<N>/voice
  ```
  `voice/lines.json` then lists L1, L2 ... with durations and word timings for the subtitles and the mouths.
  Do not edit the storyboard between the push and the clips arriving (`get_voice.sh` matches its md5).

## 2. Pictures and motion: the flat cartoon look (the main work)
Make `anim/stories/<slug>-p<N>/film.py`. Part 1 starts from the nearest sample's `film.py`; Part 2+ copies the
previous part's folder, so the places and people stay identical. Watch the samples before writing:
- `anim/stories/sunsaan-sadak` (horror, 30 s): a night road seen from behind the walker, a figure nearer in
  every flash of lightning, the torch dying, silence, a sudden face. The road lives (fog, bats, fireflies,
  grass); the man is filmed from a distance with the dark road behind him, and only her whisper at his ear is
  a close-up (3 s). **The model for horror.**
- `anim/stories/tapakti-chhat` (normal story, 29 s): two villagers in a rainy lane and a room. The talk is a
  two-shot that leans to whoever speaks; the lane and the room live (washing whipping on a line, a dog under the
  eave, a neighbour hurrying past, leaves, wind, a door cloth, a cat on the cot); one insert, a running gag.
  **The model for normal stories.**
- `anim/stories/raat-ka-mehmaan` (29 s): only for its technique (`toon.night`, a lantern going out). The owner
  rejected it as a film (reused place and doll, not frightening).

A daily part is twice as long as the samples: 8-12 shots instead of 5-7.

`film.py`, top to bottom:
- `plan()`: the timeline `T` (when each voice line and each event starts, built from the line lengths in
  `voice/lines.json` plus the pauses), the shot list (`id`, `start`, `end`, and `place`: the name of the
  background the shot is drawn on) and the lines with who speaks. `python3 film.py plan` prints the shots and
  then `build.variety(SHOTS, TOTAL)`: how many places, the longest stay in one, the longest shot, and a `FIX:`
  line for each rule that is broken. Clear every `FIX:` before drawing.
- The looks: one `toon.Villager(...)` per person, and the places.
- The acting: one `<name>_pose(t)` per person, returning a pose from `rigs.track(t, keys)` (eased keyframes on
  the timeline; give each action 4-6 keys: a small anticipation, the move, a small overshoot, a settle), plus
  `alive()` (breathing, sway, blinks) and `mouth()` (the mouth follows that person's clip, `toon.talk_curve`).
- `camera(s, t)`: zoom and centre per shot, always drifting a little. `scene(t)`: draws time `t` on a
  `toon.Canvas` (the place, then the people from back to front, then the weather).
- `Composer.frame(t)`: `scene(t)`, then the grade (`toon.night` for night), flashes and fades, the badge, the
  title on the first seconds, word-by-word subtitles (the spoken word in red), the end card and the handle.
- `mix()`: voices, an ambience bed, the background tune, sound effects from `anim/video/sfx.py`, ducking
  under the voices.
- `main`: `python3 film.py plan | stills t1,t2,... | video`.

The engine, `anim/gn/toon.py` (plain OpenCV drawing at 2x, scaled down; about 0.2 s a frame):
- `Canvas(W, H)`: `cam(z, cx, cy)`, `poly`, `blob` (rounded), `oval`, `stroke`, `tube` (a limb, a trunk),
  `vgrad` (sky), `flash`, `out()`. Colours are hex strings; outlines are dark (`toon.INK`) and about 3 wide.
  `with c.far(k):` draws a depth layer (0.3 sky, 0.55 hills, 1 where the people stand, 1.25 close to the lens);
  `Canvas(W, H, free=True)` lets the camera pan past the 1080-wide picture when the place is drawn wider.
- `framing(people, size)`: the camera `(z, cx, cy)` for a shot of the people `[(x, y, s), ...]` at a chosen
  size (0.9-1.0 wide, 1.1-1.3 medium, the size for talking; over 1.45 a close-up).
- `face_to(x, other_x)`: the `turn` that makes someone at x face someone at other_x (`toon.TALK` = 0.6, a
  three-quarter view): for everybody in a talk.
- `anim/gn/life.py`, the living background (each call is one line; all are functions of `t`):
  sky and air `clouds`, `birds`, `bats`, `stars`, `moon`, `leaves`, `butterflies`, `fireflies`, `motes`, `gust`,
  `fog`; plants `tree` (round, palm, banyan, bush), `grass`, `field`; village `smoke`, `fire`, `clothesline`,
  `flag`, `water`, `lantern`, `bulb`; indoors `fan`, `curtain`, `clock`; animals `dog`, `cow`, `hen`, `cat`,
  `perched` (a bird on a wall); people `passerby` (a Villager walking through the background, with a pot or a
  bundle on the head); `over(img)` for lights on top of a finished night frame; `mark(c, name)` for a moving
  thing you draw yourself. `python3 anim/tools/rig_sheet.py` shows the people; draw a still of a new place to
  see its life.
- `Villager(skin, kurta, lower, hair, turban, moustache, scarf, old, sleeves, lower_kind='dhoti'|'pants'|'saree',
  hair_style='short'|'bun', glasses, straps, face='round'|'long', eye, stubble, collar, belly, cap)` is a person.
  `.draw(c, x, y, s, ...)` poses and draws them; the class docstring explains every value. The body is one
  piece: arms grow out of the shoulders, knees and elbows bend, and one even outline is drawn around the whole
  figure (parts are painted into an id map and inked where they meet, so never draw a body part with its own
  outline on top). The pose values:
  - facing: `turn` (-1 .. 1: 0 = towards us, 0.3 = turned a little to the right, 0.6 = three-quarter view, 1 =
    side view; negative = to the left), `headturn` (the head alone, added to `turn`), `back=True` (seen from
    behind), `flip` (mirror);
  - walking: `walk` (the walk phase) and `pace` (0 .. 1), normally from `toon.Walker`; `step` still lifts the
    feet in turn on the spot (a stamp, a shiver);
  - acting: `lean`, `bob`, `head`, `look`, `blink`, `mouth`, `brow`, `smile`, the arms `la1`/`la2` and
    `ra1`/`ra2`, `lf`/`rf` (an arm lifted forward, to where he faces: pointing ahead in a turned view), `hold`,
    `wet`, `hollow`.
  It returns where the head, hands, mouth and feet ended up, for props, drips and light.
- `Walker(keys, rest=0.0)`: smooth travel over the ground with a real walk. `keys` are the stops,
  `(time, x, y, scale)` or `(time, x, y, scale, facing)`; `walker.at(t)` gives `x, y, s, turn, walk, pace, back`
  to pass straight to `draw`: `BHOLA.draw(c, t=t, **GATE_WALK.at(t), **alive(pose(t), t))`. Between two stops he
  eases off, turns to the way he goes (three-quarter view), steps with the ground he covers (the foot on the
  ground does not slide), swings his arms and stops with his feet together; going away up the picture he shows
  his back, coming down he faces us; standing, he faces `rest` or the facing given in that key.
- Places drawn so far: `village_outside` (lane and hut under a rain sky), `room_inside` (hut room with a
  lantern), `Road` (a night road in perspective; `Road.pt(x, y, z)` gives the screen point of a spot on it; the
  banyan and the street lamp are optional). Weather and light: `rain`, `bolt`, `flash_at`, `umbrella`, and
  `night(img, k, tint, vignette, glows)`: draw the scene in its normal colours, then make it night and put the
  warm light back at a lamp, torch or window.
- Other figures: `back_view` (a walker seen from behind with a torch), `ghost` (a tall figure in white, hair
  over the face), `ghost_face` (her face, close). Helpers: `blink_at`, `talk_curve`.
- `anim/video/build.py`: fonts, `pill`, `plain`, `layout_words`, `render_text_block`, `blit`, `EndText` (the end
  card), `write_wav`, `smooth`.
- `anim/video/sfx.py`: `voice`, `footstep`, `whoosh`, `click`, `rain`, `thunder`, `plop`, `crickets`, `wind`,
  `anklet`, `vibrate`, `phone_voice`, `doorbell`; the horror cues `drone`, `riser`, `hit`, `strings`, `sting`,
  `heartbeat`, `choir`, `static`; and `tune(d, style, seed)`, the light background tune every film has:
  `'eerie'` (music-box lullaby, horror) or `'desi'`, `'lofi'`, `'funky'`.

**A new place for every story.** Write a function that draws it (in `film.py`; move it into `toon.py` when a
later story could use it): the sky with `vgrad`, far shapes first, the ground, then the things people stand
between. A full figure at scale 0.9-1.0 stands with `y` near 1600; keep the key detail between y 450 and
y 1150, clear of the title and the subtitles. Something in every place moves with `t` (clouds, leaves, a flame,
water, a swinging bulb). Do not reuse `village_outside`, `room_inside` or `Road` as they are for a new story.

**Many backgrounds in every film** (owner, 10 Dec). The story's main places are not enough: plan the part as a
string of pictures, and give every shot its `place`.
- Open on an establishing shot (the building from the street, the village from the hill, the sky), not on the
  people. Cut away while the narrator speaks: show what he talks about, not a face waiting.
- Insert shots are cheap and count: one object filling the frame for 1-2 s, drawn by a small function of its
  own (`roof_leak` in `anim/stories/tapakti-chhat/film.py`, the register in `anim/stories/flat-404-p1/film.py`).
  A clock, a phone screen, a door handle, feet on stairs, a hand on a switch, the moon behind clouds.
- Show what a person sees or hears (the dark lane from his window, the empty road behind him), and go where
  the story goes (outside, inside, another room, the roof, the road, the next morning).
- A place at another time of day or in other weather is a new background when the picture really changes
  (the lane at noon, the same lane in a night storm).
- In a 3-part story the parts share their main places, but every part still shows at least 4 backgrounds, and
  Parts 2 and 3 each add at least one that the earlier parts did not show.
- `flat-404-p1` was posted before this rule and its first shot lasts 11.4 s (its `plan` prints a `FIX:` line):
  copy its code, not that shot length.

**The tune** (owner, 10 Dec), in `mix()`:
```python
tn = sfx.tune(TOTAL + 1, 'eerie', seed=404)          # horror; 'desi' / 'lofi' / 'funky' for other stories; one seed per story
m2 = min(m, tn.shape[1])
out[:, :m2] += tn[:, :m2] * 0.15 * quiet[:m2] * (1 - 0.35 * np.clip(env[:m2], 0, 1)) * fade[:m2]
```
`env` is the voice envelope (the tune dips a little under every line), `quiet` is 0 in the silence before the
scare and under the end card (in a story that is not horror leave `quiet` out), `fade` brings it in over the
first second. Gain 0.12-0.16 for `'eerie'`, 0.10-0.16 for the others: it must stay behind the voices. Nobody
can listen in a run, so do not go above these gains.

**New people for every story.** Give each person a silhouette of their own, not only new colours: mix `face`,
`eye`, `old`, `turban`, `moustache`, `stubble`, `glasses`, `hair_style`, `lower_kind`, `scarf`, `collar`, `straps`
and height (the draw scale). When these do not give a clearly new person (a child, a stout shopkeeper, a woman
with a long braid), add the option to `Villager` or write a new figure function, and leave the defaults alone
so the older films still draw the same. A ghost or any other frightening figure is never a `Villager` in pale
colours: draw it as a figure of its own, as `toon.ghost` is.

**Movement** (owner, 9 Dec late night: the body must move as one, and face where it goes).
- Every change of place is a `toon.Walker`. Never move `x` by hand with `step=` and `flip=`: that is the doll
  sliding sideways with its face to us that the owner rejected. Examples: `anim/stories/tapakti-chhat/film.py`
  (`RUN_UP` goes away up a path with his back to us, `WALK_IN` comes in through a door and stops turned to the
  other man) and `anim/stories/flat-404-p1/film.py` (`GATE_WALK`). Do not pass `step` together with a Walker.
- **People who talk face each other, not the camera** (owner, 13 Dec: "ek doosre ko face karke bolne chahiye, na
  ki seedhe camera ki taraf, jaisa normal hota hai"). Speaker and listener both stand in a three-quarter view
  turned to the other: `turn=toon.face_to(x, other_x)` (0.6 to the right if the other stands to the right, -0.6
  if to the left; with `flip=True` pass `flip=True` to `face_to` as well). The eyes follow the turn by
  themselves; keep `look` near 0, or a little towards the other. A `toon.Walker` that ends at a talk gets that
  facing in its last key: `(t, x, y, s, toon.TALK)`. In `tapakti-chhat` both men do this.
  - Facing the camera is for someone alone, for a line said to the audience, and for a short take of shock or
    a comic look at us (under 2 s), after which he turns back.
  - Three or more people: each faces the one who speaks; the speaker faces the one he answers.
  - Someone who hears a noise or a third person turns the head first (`headturn`), then the body.
  - `film_check.py` counts it: in at least 80% of the sampled frames where someone speaks with another person
    beside him, he must be turned to that person.
- A turn is a move like any other: ease `turn` over about 0.3 s with `rigs.track`; never jump from one facing
  to another inside a shot (a Walker does this by itself).
- Nobody stands frozen: `alive()` on everyone; hands that act out the line; a jump or a duck on a shock; the
  listener reacts (brows, head, a step back) while the other speaks. A walk or a run in most shots.
- In a turned view, point and reach with `lf` / `rf` (the arm goes forward, where he faces); `la1` / `ra1` lift
  the arms sideways, which shows best from the front.
- Cut between wide shots, medium two-shots and inserts; a close-up is a rare, short beat. Every shot has a slow
  camera drift, push or pan.
- Quiet shots must still move (a creeping camera, breathing, a shaking torch): section 3 checks for frozen
  stretches.

**The camera keeps its distance** (owner, 13 Dec: "bolte hue character ko zyada zoom par na rakhe").
- How big a person is on screen = figure scale x zoom. 0.9-1.0 is a wide shot (whole figures, the place around
  them), 1.1-1.3 a medium shot (the size for talking), over 1.45 a close-up. `toon.framing(people, size)` gives
  the camera for any of them: `c.cam(*toon.framing([(330, 1600, 0.95), (760, 1600, 0.92)], 1.2))`.
- A talk is a **two-shot**: both people stay in the picture with the place around them, turned to each other
  (`toon.face_to`), as two people stand when they talk. The camera leans to
  whoever speaks (`lead=-70` / `lead=70`) and drifts or pushes a little during the line; blend two framings
  over the shot. Do not cut from face to face.
- Vary a talk with other shots instead of close-ups: the wide shot of the place, an insert of what they talk
  about, the listener and what is behind him, a shot from further away as someone walks in or out.
- Close-ups: at most 15% of the film and 3 s each, for a shock, a whisper, a tear, the scare. A big head on a
  plain gradient is never a shot of its own any more.
- With people this size the place takes most of the frame, so it must be worth looking at: that is the next rule.
- Move the camera slowly in every shot (a pan with a walker, a push towards a door); with depth layers the
  far things slide less than the near ones and the picture gets depth.

**A living background** (owner, 13 Dec: "background mein bhi movement ho, cartoon movie jaisa").
- Every place function draws its own life: at least two things that move by themselves in every shot, three or
  more in a wide shot. `anim/gn/life.py` has them ready; one line each.
  - a village by day: `clouds`, `birds`, `tree`, `grass` or `field`, `smoke` from a roof, `clothesline`, `flag`,
    `hen`, `dog`, `cow`, `butterflies`, `water`, a `passerby` with a pot on her head;
  - a storm: `gust`, `leaves`, washing whipping about (`wind=2.4`), `toon.rain`, a neighbour hurrying past;
  - night and horror: `moon`, `stars`, `bats`, `fog`, `fireflies` (through `life.over`, after `toon.night`),
    a banyan's hanging roots, a black `cat` with bright eyes, a `bulb` or `lantern` swinging;
  - indoors: `fan`, `curtain`, `clock`, `lantern` or `bulb`, `motes` in the light, a `cat` on the cot, the
    weather seen through the window and the door;
  - a street or a town: `passerby` people in both directions, `perched` birds on a wire, `clothesline` on a
    balcony, lit windows that go on and off (your own, with `life.mark`).
- People and animals in the background do the most: somebody crosses behind the talk, a dog wags, hens peck.
  They stay small and behind (scale 0.3-0.5 for a passer-by), slower than the acting, and never pass in front of
  a speaker's face.
- The life fits the moment: in `tapakti-chhat` the dog shelters under the eave in the storm and comes out wagging
  when the rain eases; in `sunsaan-sadak` she stands far down the road behind the man who does not dare to turn.
- Depth layers, in the place function:
  ```python
  with c.far(0.3):                      # sky: hardly moves when the camera does
      c.vgrad(...); life.clouds(c, t); life.birds(c, t)
  with c.far(0.55):                     # hills, far trees
      ...
  ...                                   # the houses, the ground, the people (normal)
  with c.far(1.25):                     # close to the lens: grass, a branch, a fence post
      life.grass(c, -120, 1200, 1905, t, h=96)
  ```
- A moving thing you draw yourself counts too: `life.mark(c, 'blinking sign')`.

**Horror staging** (the staging the owner approved on 9 Dec):
- Most of the frame is dark and can be read only where light falls (a torch, a lamp, lightning).
- The frightening figure is shown rarely and never fully: far away in one flash, nearer in the next, gone in
  the third.
- Take the light away (the torch dies, the lamp goes out), then the sound: silence, then a whisper at the ear.
- One sudden close image with `sfx.hit` + `sfx.strings` and a short shake is the part's scariest moment, just
  before the end card; Parts 1 and 2 use it as the cliffhanger. Never a white flash on the first frames.
- Sound carries half the fear: a bed (`crickets`, `wind`, `drone`), one small sound that comes back louder and
  nearer each time (anklets, a knock, a ring), `heartbeat`, a `riser` into the scare.
- HORROR_RUN.md content rules still hold: no blood, gore, violence, death on screen, religious symbols or
  children in danger. Fear comes from the dark, the wait and the sound, not from injury.

**End card**, the last 2.6 s of every part (`build.EndText`):
```python
from build import EndText
T['card'] = <when the last picture has been held for a moment>;  T['end'] = T['card'] + EndText.LEN     # plan()
self.card = EndText('PART 2', 'BUDHVAAR SHAAM 6 BAJE')                                    # Composer.__init__
if t >= T['card']: out = self.card.draw(out, t - T['card'])      # Composer.frame: after the picture, before the handle
```
Horror: Part 1 `PART 2`, Part 2 `PART 3`, last part `NAYI KAHANI`, each with the next horror day (since 10 Dec 2026
horror runs Tue/Thu since 12 Dec 2026, 2 parts: Part 1 `PART 2` + `GURUVAAR SHAAM 6 BAJE`, Part 2 `NAYI KAHANI` +
`MANGALVAAR SHAAM 6 BAJE`; never `KAL`). Comedy (COMEDY_RUN.md, Mon/Wed/Fri): `NAYA COMEDY` with `BUDHVAAR` / `SHUKRAVAAR` / `SOMVAAR SHAAM 6 BAJE`. No subtitles
and no final fade to black while the card shows.

**Look at single frames before the video:** `python3 film.py stills <8-10 times>` at the busiest moments (they
land in `stills/`). Faces not cut off, nobody overlapping, no subtitle across a face, the frightening or funny
detail on screen, a dark frame still readable, the end card. Also look at 6-8 frames in a row of every walk
(two frames apart): he must face the way he goes, the knees must bend, and the foot on the ground must stay
where it is.

## 2b. One-off short story (when the owner asks for one, e.g. "30 second ki kahani")
The samples are the examples (`sunsaan-sadak`, `tapakti-chhat`). Same engine and rules, but:
- A complete story in one video: 4-6 lines, about 17-22 s of speech, 5-7 shots, no end card.
- Storyboard `storyboards/<date>-horror-<slug>-30s.json` or `<date>-kahani-<slug>-30s.json`, folder
  `anim/stories/<slug>/` (no `-p<N>`), **no** file in `topics/horror_series/` or `topics/kahani_series/` and no
  row in `topics/horror_used.csv` or `topics/kahani_used.csv` (the daily series must not pick it up). Not posted
  unless the owner says so.

## 3. Render and check
```
cd anim/stories/<slug>-p<N>
python3 ../../tools/film_check.py .           # the owner's standing rules (top of this file): must end with OK first
python3 film.py video                         # draws straight into the video: about 6 min for 60 s, nothing is cached
mkdir -p work
ffmpeg -v error -y -i out/<name>.mp4 -c:v libx264 -preset veryfast -crf 22 -maxrate 9M -bufsize 18M \
  -pix_fmt yuv420p -c:a copy -movflags +faststart work/short.mp4
python3 ../../tools/frame_check.py work/short.mp4          # size, length (55-63 s), loudness, frozen or black stretches
python3 film.py stills 1.5 && cp stills/t01.50.jpg work/cover.jpg      # the cover: a frame with the title on it
```
`film_check.py` must end with `OK` before the video is drawn: fix the film, never skip the check. It reads the
code and the plan, then draws 40-120 frames spread over the film and reports how much of it is close-up and how
many frames with people have a living background (it needs the voice clips, so run it after `voice_prep.py`).
`frame_check.py` must end with `OK` too. It also lists the cuts and the longest stretch on one picture (over 12 s
is reported: cut the shot or add an insert). A reported frozen stretch means a shot where nothing moves: fix the shot
(a held end card or a deliberate black beat under 2 s is fine). Then view 5 frames taken from `work/short.mp4`
itself: the title, a walk, a talk (both people and the living place in the picture), the scare (or the turn of
the story), the end card. Never post a silent
or broken video. Nobody can listen to the audio in a run: say so in the report.

## 4. Post (about 6 PM IST): YouTube and Facebook only
As HORROR_RUN.md section 4, but **no Instagram post** (Instagram gets the explainer): `scripts/publish_pages.sh`
(only after the explainer run is done, see the box at the top), YouTube Short (Metricool brand 8158859,
`ENTERTAINMENT`, `madeForKids` false, `isAiGeneratedContent` false, first comment = the question HORROR_RUN.md
gives for Instagram), Facebook Reel (Windsor `create_reel`, description = the HORROR_RUN.md caption). Title,
caption and tags as HORROR_RUN.md says, with "Raat ki Kahani, Part N" and the part in the title ("... 😱 Part 1 |
Hindi Horror Story #shorts"). The YouTube description always carries the last horror video's link as its second line
(`python3 scripts/last_video.py horror`, HORROR_RUN.md section 1). Leave `instagram_media_id` empty in the log.
- Ready before 17:55 IST: schedule the YouTube post for 18:00 with Metricool and post Facebook at 17:58-18:02.
- Not ready by 19:30 IST, or a check fails: do not post; send the owner the video (if any) and the
  reason.

## 5. Log, commit, report
- `topics/horror_used.csv`: `date,slug,idea,status,instagram_media_id,youtube_url,series_part`
  (`series_part` = `<slug> N/<parts>`).
- Commit the part folder (`film.py`, `voice/lines.json`; WAVs, stills and MP4s are ignored by
  `anim/.gitignore`), the storyboard, the story plan and the log; push to `main`.
- Report to the owner in short Hinglish (SendUserMessage + SendUserFile): the MP4 and length, live
  links, story title and part (N/total), what happens and the cliffhanger, the voices used, that the audio
  was checked by loudness only, and the channel performance lines from DAILY_RUN.md step 5.

## Appendix: the painted graphic-novel look (8 Dec 2026)
Not the daily look since 9 Dec 2026. Use it only when the owner asks for that look by name ("graphic novel",
"painted", "Raat 3 baje jaisa"). Engine `anim/gn/core.py`, `people.py`, `rigs.py`, `sets.py`, `geom.py`; examples
`anim/stories/raat-3-baje-ki-ghanti` (60 s) and `anim/stories/dadi-ka-call` (30 s).

### Look decisions of 8 Dec
- **Look and motion:** like `anim/stories/raat-3-baje-ki-ghanti` (watch its shots before writing new
  ones). Classic 2D cartoon, never 3D. Bodies move as one piece: arms and legs are single bending
  tubes (`limb_chain`), feet stay planted while the body moves (IK), sleeves and clothes are part of the
  body outline, the head follows the body a moment late. 30 drawings per second. Textures and ink
  never flicker on still parts.
- **Character look (8 Dec):** characters are drawn by code to look like the owner's Gemini reference art,
  `art/stories/raat-3-baje/00_cast.jpg`: realistic lean proportions, detailed faces (almond eyes with heavy
  lids, thick worried brows, long nose, stubble, big ears), messy wavy hair, worn clothes with grime stains
  (`p.stains(..., people.GRIME)`), bare feet with toes, muted colours (the palette at the top of
  `anim/gn/people.py`), fine ink with light hatching in the shadows. Rohan and the old woman in
  `people.py` / `rigs.py` are the models; every new character follows the same rules.
- **Real body volume (8 Dec):** the owner rejected "bahut skinny" characters. Arms and legs are drawn
  with `people.mid5(...)` so they bulge like real arms and legs (biceps, forearm, thigh, calf), with widths
  like Rohan's (upper arm about 110, thigh about 210 rig units for a man about 1900 units tall), a chest
  about 280 deep in profile, broad sloping shoulders and big enough hands. Never stick-thin limbs.
- **Reference-art look (8 Dec, night):** the owner asked for frames that look "real", like the Gemini
  reference pictures in `art/stories/raat-3-baje/` (`00_cast.jpg` ... `06_bed.jpg`), still drawn only by
  code. What that means in every shot from now on:
  - Night is painted, not blacked out: old ochre plaster walls (`sets.WALL`, `sets.WALL_SIDE`,
    `sets.CEILING`) with damp patches, drip streaks and cracks (`sets.wall_texture(..., cracks=n)`), grey
    cotton curtains, and a light map that is compressed before it is applied (`Painter.TONE`), so shadows
    are a cool grey wash and the drawing can always be read. Keep the ambient values the example uses
    (about `(0.13, 0.15, 0.23)`); never set `p.tone = None` (that is the old, near-black look).
  - Bold ink: every line is heavier (`Painter.INK_GAIN`) and every character gets one strong contour, a
    soft form shadow and ink hatching on the side away from the light. All three come from drawing the
    character inside `with p.figure(light=(dx, dy), anchor=<hips on screen>) as fig:` (use it wherever
    the older shots used `p.collect()` for a character; `fig.mask` is still the silhouette for lights).
  - Real clothes and hands: the t-shirt hangs loose over the track pants, cloth has folds
    (`people.fold`) and knee / elbow creases (`limb_chain(..., cloth=1.0)`), dirt is a few large soft
    patches that travel with the body (`people.grime(p, T, shape, colour, k, origin)`), hands have
    fingers (`people.hand_side`: `relaxed`, `flat`, `fist`), hair is solid ink (`**people.INKY`) with a
    few blue-grey strands. The old woman is stooped, with saree pleats, a pallu and bony hands.
  - Check a character against the reference before drawing shots:
    `python3 anim/tools/cast_sheet.py work/cast` draws every rig in flat light on a grey card
    (`cast_side`, `cast_front`, `cast_woman`, `cast_lying`). Add a panel there for each new character.

### Files and engine
Make `anim/stories/<slug>-p<N>/` by copying the example folder `anim/stories/raat-3-baje-ki-ghanti/`
(Part 2+ copies the previous part's folder so the sets and characters stay identical). Files:
- `shots.py`: one class per shot; `__init__` paints the still plate once and stores `p.snapshot()`;
  `draw(t)` starts with `p.restore(self.snap, seed=...)`, draws each moving character inside
  `with p.figure(light=..., anchor=...) as fig:`, then the lights, and returns `self.finish(p)`
  (1080x1920 RGB). `scenes.py` holds the example's helper pictures (phone feed,
  reflection, CCTV figures).
- `film.py`: `plan()` (shot list with durations and event times, and when each voice line starts),
  `make_shot()` (shot id -> class), `cam_keys()` (camera push/pan per shot), `SUB_Y` (subtitle height per
  shot), `hook_img()` (hook text on the first frames), `Composer` (badge, handle, end card text and
  background), `mix()` (voice lines, sound effects from `anim/video/sfx.py`, ducking). Commands:
  `python3 film.py plan | draw | stills t1,t2,... | video`.

Engine (`anim/gn`), what the example uses:
- `core.Painter(W, H, seed, ambient)`: `fill`, `shade`, `outline`, `line`, `hatch`, `dots`, `stains`
  (`origin=` ties the patches to a moving point), `shadow_hatch`, lights `lamp`, `light_add`,
  `light_reset`, `rim`, `glow`, `glow_shape`, `emissive`, `shadow`, `defocus`,
  `with p.figure(light, anchor) as fig:` (one character: mask + form shadow, hatching, contour; options
  `form`, `hatch`, `contour`, `key`), `with p.collect() as fig:` (mask only, for props and furniture),
  `hatch_field` (hatching on a lattice fixed to an anchor point), `snapshot`/`restore`, `finish`. After `restore()` every drawing call gets a random stream keyed by where it is called from,
  so textures stay attached to their part; keep it that way (never pass a time-based seed to it).
- `geom`: `Cam(eye, target, f, cx, cy)` (3D -> screen, `scale_at`, `line`), `catmull`, `ellipse`,
  `rect`, `rrect`, `soft_poly`. `sets`: `living_room`, `corridor`, `curtain` (sways), `wall_texture`,
  `quad`, `box_faces`, `clock`, `crack`, `cobweb`, `moon_patch`; the example's `shots.hall_set` and
  `shots.build_bedroom` show how to build a new room.
- `people`: `Tx` (affine frame: `sub`, `about`, `pt`, `w`), colours, Rohan's heads (front, profile,
  back), `rohan_torso_front` (`hold_phone=False` = arms hanging by his sides), `rohan_in_bed`, the old woman (`woman_head_front`, `woman_head_profile`,
  `woman_standing` with `reach` and `face`), `limb_chain(p, T, joints, widths, color, ...)` for every
  arm and leg (one tube through shoulder-elbow-wrist or hip-knee-ankle; the root end hides in the
  sleeve or hips; `cloth=` adds creases, `dark=` shades the far limb), `ribbon`, `grime`, `fold`,
  `hand_side`.
- `rigs`: `side_pose(...)` + `rohan_side(p, T, P)` (full body, side view; legs solved by IK from ankle
  targets `fnx, fny, ffx, ffy` in the rig frame, floor `FLOOR = 982`), `rohan_lying_anim` (sofa,
  sitting up), `track(t, keys)` (eased keyframes of numbers or pose dicts), `ease`, `ease_out`,
  `wobble` (fear tremble).
- Walking: copy `HallShot.approach` (gait in world metres, feet planted at fixed world spots and
  converted with `HallShot.foot(T, x)`, body bob and lean tied to the step phase, arms swinging against
  the legs, a settling last step). Jumps and takes: `HallShot.jump` and `TurnShot` (anticipation,
  stretch, squash on landing, settle, tremble; squash and stretch about the floor or hips, never about
  the head).

Rules that keep it smooth (the owner rejected separate-moving parts and a stiff, board-like sit-up on
8 Dec):
- Backs bend. Build every torso on a `rigs.Spine` (hips to neck; `rohan_side` and `rohan_lying_anim` show
  how): lean spreads up the back, `curl` rounds the upper back, the head and shoulders ride on the spine.
  A torso must never turn as one rigid board about the hips.
- Act every move like a cartoon animator: a small anticipation (the opposite move first), the main move,
  a small overshoot, a settle; the head and hands follow a few frames late. `rigs.track` keeps the speed
  continuous through all keys (monotone cubic), so give each action 4-6 keys instead of one long ease.
  Good example: `SofaShot.pose` (bell: jolt; sit-up: chin tucks, hand finds the seat, back curls up while
  the hand pushes, hips hinge, back unrolls with an overshoot, knees come up, hand settles on the knee).
- Legs and arms react: when someone sits up, the knees come up; hands that touch something (seat, door,
  knee) are IK targets that stay put (`_ik(..., bend=-1)` for elbows that point back).
- Phone and torch light sits on the character's face and hands; never a big glow behind the body (it
  reads as a halo).
- Arms and legs only with `limb_chain`, never two separate pieces. Sleeves, pants and saree are part of
  the body outline; skin comes out of them.
- Nothing painted on a character may be tied to the screen: dirt goes on with `people.grime` (or
  `p.stains(..., origin=<a point on the body>)`), never plain `p.stains`; hatching on a moving figure
  comes from `p.figure` (give it `anchor=` a point that moves with the body, normally the hips), not
  from `p.hatch` over the whole figure. Otherwise the pattern slides or boils as the character moves.
- Shirt over pants: draw the hips and the near leg first, then the shirt, so its hem lies on the hip.
- A foot on the floor never slides: drive legs by ankle targets, keep the planted target fixed in world
  space; only the swinging foot moves, on an arc.
- Move the whole figure with one transform; heads attach at the neck and only add a small delayed tilt.
- Every motion is eased keyframes (`track`) or continuous functions: no pose jumps, no popping between
  frames. Keep `AFPS = 30`.
- 6-9 shots per part; something on screen moves in every shot (characters act; POV shots like a
  peephole, phone screen or CCTV get camera drift, flicker or a slow push). One big cartoon fear take
  per part; ghosts fade in and out and move slowly.
- Before the full render, draw 6-8 single frames at the busiest moments (call the shot classes
  directly, or `film.py stills`) and look at them; also look at 4-6 consecutive frames of a walk or take.
  Put one of them next to the matching reference picture: walls, ink weight, clothes and faces should
  read as the same artist's work. A frame that is mostly black, or a figure without its contour, is wrong.

### One-off story in this look
`anim/stories/dadi-ka-call` (8 Dec 2026, 30 s) is the example. Same engine and rules, but:
- A complete story in one video: 4-6 lines, about 20 s of speech, 4 shots plus the teaser and end card.
  The voices set the length (Algieba speaks about 2 words a second), so count words before the voice job.
- Storyboard `storyboards/<date>-horror-<slug>-30s.json`, folder `anim/stories/<slug>/` (no `-p<N>`),
  **no** file in `topics/horror_series/` and no row in `topics/horror_used.csv` (the daily series must
  not pick it up). Not posted unless the owner says so.
- Its `CloseShot` (Rohan from the front, the old woman fading in from a dark doorway behind his
  shoulder, her hand fading in on his shoulder) is the model for a close-up scare; ghosts fade in by
  blending `p.c` before and after they are drawn. `sfx.vibrate` (phone buzzing), `sfx.phone_voice` (a
  voice from a phone speaker) and `film.ghost_voice` (hollow voice, no pitch change) are its sounds.

### Render in this look
```
cd anim/stories/<slug>-p<N>
setsid nohup python3 film.py draw > draw.log 2>&1 < /dev/null &     # about 15-25 min, poll it
python3 film.py video                                               # about 4 min
ffmpeg -v error -y -i out/<name>.mp4 -c:v libx264 -preset veryfast -crf 22 -maxrate 9M -bufsize 18M \
  -pix_fmt yuv420p -c:a copy -movflags +faststart work/short.mp4
```
Frames are cached as JPEGs in `frames/<shot>/` (drawing skips files that exist; after changing a shot,
draw it into a fresh folder or rename the old one; do not delete with wildcards). Checks before
posting: 55-63 s, 1080x1920 at 30 fps, audio present (about -14 LUFS), no black or broken frames,
and 4 frames viewed from the final file (hook, a walk or take, the scare, the end card).
