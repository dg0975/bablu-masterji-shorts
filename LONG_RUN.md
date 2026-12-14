# LONG_RUN.md: the weekend 5-minute YouTube videos (real stories only)

> **14 Dec 2026 night (owner), read first: "ab se hamesha real story hi dalna... esi madeup story nhi", "Saturday or
> Sunday ko real stories horror ya real based normal stories long video dalna".** Both weekend films now come from a
> **real source** (a public-domain classic or folk tale, or a famous legend of a real place; the test is in
> `HORROR_RUN.md` section 2, "Stories from a source", and the README): **Saturday** a normal story from
> `topics/kahani_sources.md`, **Sunday** a complete horror story from `topics/horror_sources.md`. There are no
> weekday horror Shorts any more (Mon-Fri is the moral-story Short, `MORAL_RUN.md`), so Sunday is **not** a retelling
> of the week's Shorts. Every description carries the source's credit line. This overrides any older
> wording in this file or in ANIM_RUN.md, HORROR_RUN.md and KAHANI_RUN.md.

> **12 Dec 2026 (owner): "story m v thodi thodi comedy".** The Sunday horror film gets 2-4 light comic-relief beats
> (never in the opening hook, the scariest moment or the ending); the Saturday story gets a light joke at least every
> 30-40 s and a funny or surprising hook in the first 5 seconds.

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

Owner decisions, 9 Dec 2026 (2 AM): twice a week a ~4-5 minute video goes to YouTube (a normal video, not a Short),
because long videos earn the watch hours YouTube counts for monetisation and Shorts do not.

| Day | Video | Live (IST) |
|---|---|---|
| **Saturday** | "Shanivaar ki Kahani": a complete normal story from a real source (folk tale, classic, place legend), warm and funny, never a series | 6:00 PM |
| **Sunday** | "Raat ki Kahani": a complete horror story from a real source (`topics/horror_sources.md`), told in one film | 6:00 PM |

(Owner, 9 Dec 2026, 9:41 AM: "normal story ko Saturday k liye rkh, horror story Sunday ko dalna"; the first plan had
them the other way round.)

- **Playlists (10 Dec 2026):** once live, add the Saturday story to YouTube playlist `PLPXHj35rHj8c` ("Gaon ki
  Kahaniyan") and the Sunday horror film to `PLDlN13IblbOs` ("Raat ki Kahani") with Windsor connector `youtube`,
  account `97814`, action `add_video_to_playlist` (while the Windsor trial lasts; otherwise the report asks the owner
  to add it in YouTube Studio). Since 14 Dec the weekday 6 PM Short is the moral story (`MORAL_RUN.md`); the 4 PM
  Instagram skit runs every day.
- On Saturday and Sunday there is **no 6 PM Short**: this video takes the 6 PM slot ("Sham 6 bje shorts saturday
  or sunday ko band kr de, us din 5 min wali hi video jayegi"). The 4 PM Instagram skit still runs every day.
- The owner did not want a 5-minute science explainer ("5 min ki explainer video nhi chaiye, koi v achhi story ya
  horror story chaiye").
- YouTube only (Metricool, `"type":"video"`, category `FILM_ANIMATION`, `madeForKids` false,
  `isAiGeneratedContent` false). Not Instagram or Facebook unless the owner asks.
- **16:9, 1920x1080** (owner, 9 Dec 2026: a YouTube long video must be 16:9). The cartoon engine draws a 1080x1920
  world; the demo's `film.py` shows how to film it in 16:9 (`WIDE=1 python3 film.py video`): a `WideCanvas` whose
  camera is not clamped, the set drawn wider (sky, fields and ground from x -900 to 2000, extra houses on both
  sides so the wide shot is full), wide/close-up camera values for 16:9, subtitles at y 975 (font 58, max width
  1500), badge at the top, handle at the top right, the end card centred. Every new long story is filmed 16:9 only.
- The approved demo is `anim/stories/kanjoos-seth-ki-chhaon` (script in `script.py`, film in `film.py`). Copy its
  structure: `script.py` holds every line with who, feeling, shot and pauses, and writes the voice storyboard, so
  the timeline and the voices never drift apart.
- **Many backgrounds: at least 8 in a long video, a new one at least every 30 seconds** (owner, 10 Dec 2026: "jitne
  alag-alag background, alag-alag scene hon, utna zyada achha lagta hai"; ANIM_RUN.md section 2, "Many backgrounds in
  every film"). Give every shot its `place` and print `build.variety(SHOTS, TOTAL, max_stay=30, max_shot=12)` in
  `film.py plan`; clear every `FIX:` line before drawing. A place at another time of day or in other weather counts
  when the picture really changes. A light tune (`sfx.tune`) plays under the whole video, as in the demo.
- **At least 5 different places in every long video** was the first form of this rule (owner, 9 Dec 2026: "video ek hi location pr rhti hai to
  achha nhi lgta, esa lgta hai sara video ek hi location pr bnaya hai"). The main set can hold the key scenes, but
  narration lines, arrivals, time jumps and the weather go to other places: a home at night, a lane, a field, a
  well, a market, a riverbank, a school, the sky turning. Put them in a `places.py` beside `film.py`, as in the demo
  (village lane at noon and at sunrise, Seth's room at night, the well with two gossiping women, the burning field
  path, the storm rolling over the fields), and cut to a new place at least every 40-50 seconds.
- Everything else as ANIM_RUN.md: flat cartoon look (`anim/gn/toon.py`), code-drawn, Gemini voices, stories from a
  real source only (14 Dec 2026), a new place and new people for every story, no 3D, nothing paid.
- **Camera distance and living places** (owner, 13 Dec 2026): a 16:9 frame has room, so use it: talks are wide or
  medium two-shots (`toon.framing`), close-ups are rare and under 3 s, and every place has things that move by
  themselves (`anim/gn/life.py`: people passing, animals, birds, smoke, trees, washing; fog, bats and fireflies at
  night), drawn in depth layers (`c.far`). Run `WIDE=1 python3 anim/tools/film_check.py <folder>`; it must end with OK.
- **Movement** (owner, 9 Dec late night): people move as one body and face where they go. Every walk is a
  `toon.Walker`, and people who talk are turned to each other (`turn=`): ANIM_RUN.md section 2, "Movement". The demo
  `kanjoos-seth-ki-chhaon` was made before this and still slides people sideways by hand (`step=`, `flip=`): take
  its structure, not its walks.

## Timing with the other runs
The weekend run starts about 1:50 PM IST (after the Gemini quota resets at 1:30 PM). The explainer run (1:40 PM) uses
the `voice` branch first: push your first voice batch only after the voice branch has today's explainer clips
(`git fetch origin voice`, a `status/<today>-*.json` that is not a `long` one, with `"ok": true`) or after 2:45 PM
IST, whichever is first; write the script and draw the set meanwhile. Call
`scripts/publish_pages.sh` only after 5:35 PM IST (the explainer is posted by then). Schedule the YouTube post for
18:00 IST. Not ready by 7:30 PM: do not post; send the owner the video (if any) and the reason.

## Length and voices
- 4-5 minutes: 55-65 spoken lines, about 550-650 words, plus silent acting beats (an arrival, a storm, a chase, a
  reveal) and the pauses. (The demo had 52 lines and 489 words and came out at 3 min 48 s: the Gemini voices are
  faster than 3 words a second.)
- Voices as KAHANI_RUN.md section 3 (narrator `Sulafat` for the normal story; for horror the narrator `Algieba`
  and the HORROR_RUN.md voices, the same people with the same voices as in the 3 parts).
- **Gemini is slow on the free tier** (rate limits: about 40-60 s a line). The voice job stops after 25 minutes, so
  make the voices in batches of at most 13 lines: write `storyboards/<date>-long-<slug>-v1.json` with lines 0-13
  (`python3 anim/stories/<slug>/script.py <file> 0 13`), push, `get_voice.sh`; then `-v2` with 13-26, `-v3` with
  26-39, and finally the full storyboard `storyboards/<date>-long-<slug>.json` (the earlier clips are reused, only
  the rest is made). Never put a storyboard deletion in the same commit as a new storyboard. Then
  `anim/tools/voice_prep.py <full storyboard> <clips dir> anim/stories/<slug>/voice`.

**Free Gemini quota (found 9 Dec 2026):** each free key makes only about 40-50 lines a day, and the daily quota resets
at 13:30 IST (midnight Pacific). The explainer (about 13 lines) and the horror Short (about 12) use some of it every
day, so a 50-line long video can run out. The voice job uses `GEMINI_API_KEY`, then `_2`, then `_3` (an optional
extra free key the owner can add as a repo secret). If every key reports "exceeded your current quota", stop the
voice work, finish nothing with a different voice, and tell the owner which lines are missing; the next day after
13:30 IST, push the storyboard again (the finished clips are kept).

## Sunday: a complete horror story from a real source (since 14 Dec 2026)
- Take the first unused story in `topics/horror_sources.md` (skip any marked used, or already in
  `topics/horror_used.csv` or `topics/long_used.csv`) and mark it `(used <date>, Sunday long video)`. Follow its
  entry: setting, the story, what to soften, the credit line; and `HORROR_RUN.md` section 2 (content rules, never a
  "sachchi ghatna").
- Make `anim/stories/<slug>-full/` as one whole film: a strong scary hook in the first 5 seconds, a clear beginning,
  the build-up, the scariest moment, the source's real ending and a haunting last line; 5-8 places; 2-4 light
  comic-relief beats in the middle. Voices as HORROR_RUN.md (narrator `Algieba`).
- Title: "<scary hook question> 😱 | <Story> | Hindi Horror Story". Thumbnail: the scariest frame. Playlist
  `PLDlN13IblbOs`.
- (Until 13 Dec Sunday retold the week's 2- or 3-part horror Shorts as "Poori Kahani", e.g.
  `anim/stories/flat-404-full`; those Shorts are stopped.)

## Saturday: a normal story from a real source (since 14 Dec 2026)
- Queue: `topics/kahani_sources.md`. The first Saturday run creates it: a header quoting the owner's 14 Dec words, then
  10 sources alternating A (a public-domain classic or folk tale: Panchatantra, Jataka, Tenali/Birbal/Sheikh Chilli
  folk tales, Baital Pachisi, Simhasan Battisi, Tagore, Premchand stories published before 1931, Tolstoy, O. Henry,
  Aesop...) and B (a famous folk legend of a real place, told as a legend), one line each: `slug: source (author or
  collection, title, year, why it is free) | setting | the story in 3 lines | what to soften | credit line`. Take the
  first unused one, mark it `(used <date>)`, keep at least 6 unused. Avoid a story the Mon-Fri moral Shorts already
  told (`topics/moral_used.csv`) unless the long film adds a lot more.
- A complete story in one video: a clear start, a problem, a turn, a funny or warm ending (one short lesson line at
  most). Retell it in our own Hindi words and scenes; never a translation's text, a film or a TV serial's version.
  Never a series. Title "<funny/surprising hook> | <Story title> | Hindi Kahani"; the description carries the credit
  line. Playlist `PLPXHj35rHj8c`.
- `topics/long_ideas.md` (made-up ideas) is no longer used.
- **Already done for a date:** if `topics/long_used.csv` has a row for today (`scheduled` or `posted`), stop quietly.

## Checks, post, log
- Stills of 12-16 moments before the full render (faces clear, nobody covering a speaker's face, signs and boards
  readable, the storm or the scare on screen), then the full render (`python3 film.py video`, about 25-40 minutes
  for 5 minutes; run it detached with `setsid nohup ... &` and poll).
- `ffmpeg ... -crf 22` to `work/long.mp4`. Do not run `frame_check.py` on it (it loads every frame and runs out of
  memory on a 4-minute video); check instead: `ffmpeg -i work/long.mp4 -vf "scale=270:480,freezedetect=n=0.001:d=2"
  -map 0:v -f null -` (must print no freeze), `-af silencedetect=n=-45dB:d=2.5` (no silence), `-af ebur128`
  (about -14 LUFS), length 200-330 s, and look at 8 frames.
- `scripts/publish_pages.sh work/long.mp4 work/cover.jpg <date>-long-<slug>`; Metricool `createScheduledPost`,
  brand 8158859, providers youtube, `youtubeData.type` = `video`, `category` `FILM_ANIMATION`, title, description
  (2-3 lines of story teaser without the ending; the source's credit line (`topics/horror_sources.md` on Sunday,
  `topics/kahani_sources.md` on Saturday); then "⏮️ Pichhla video: <url>" from
  `python3 scripts/last_video.py long` (owner, 10 Dec 2026: the last video's link on every YouTube video; in a
  normal 16:9 video it is clickable), the comment question, "🎙️ AI voice · Kahani kaalpanik hai"),
  6-10 tags, `firstCommentText` = the comment question, `publicationDate` 18:00 IST.
- Metricool copies the video to its own storage when the post is created (the response's `media` becomes a
  `static.metricool.com` link), so the Pages link only has to work at that moment.
- Log `topics/long_used.csv`: `date,day,slug,title,status,youtube_url`. Commit the story folder (`script.py`,
  `film.py`, `voice/lines.json`), the storyboards and the log; push to `main`.
- Report to the owner in short Hinglish: the MP4, its length, the YouTube link, the source and the story in two lines.
