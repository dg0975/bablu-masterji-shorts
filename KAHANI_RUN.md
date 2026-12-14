# KAHANI_RUN.md: one "Gaon ki Kahani" story part, every evening

> **14 Dec 2026 night (owner): "ab se hamesha real story hi dalna, ya to horror ho ya normal kahin ki story... esi
> madeup story nhi".** The "Original" rule in section 2 is **replaced**: every normal story now comes from a real
> source (a public-domain classic or folk tale, e.g. Panchatantra, Jataka, Tenali/Birbal/Sheikh Chilli folk tales,
> Tagore, Premchand before 1931; or a famous legend of a real place), retold in our own words with a credit line
> (test in `HORROR_RUN.md` section 2). This file's tone, voice, drawing and content notes are used by the Saturday
> film (`LONG_RUN.md`, queue `topics/kahani_sources.md`) and the Mon-Fri moral Shorts (`MORAL_RUN.md`, queue
> `topics/moral_sources.md`). Its own daily 3-part schedule has no scheduled task.

> **No scheduled task runs this file (9 Dec 2026, night).** The owner's daily plan is the science explainer on
> Instagram and the horror part on YouTube and Facebook (top of `ANIM_RUN.md`). Use this file only when the
> owner asks for a normal story.

Owner decision, 9 Dec 2026: besides the horror series, the channel posts a **normal (non-horror) Hindi story
every day**, in the same flat cartoon look, 55-62 s, each story a 3-part series, one part a day ("sirf horror
nahi, normal story bhi new format mein banni chahiye"). The owner's reference was a bright Hindi village
cartoon story; `anim/stories/tapakti-chhat` is the sample he approved ("han ye shi hai").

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

This file is the instruction set for that daily run. Each run is a fresh session with no memory of earlier
runs; everything it needs is in this repo.

- **Read ANIM_RUN.md fully first.** Its sections 2, 3 and 5 (drawing, render and checks, report) apply here.
- Posting mechanics: DAILY_RUN.md 4, 4b, 4c. Staying monetisable (original, varied, honest): DAILY_RUN.md 1b.
- The run starts about 5:40 PM IST and the post goes live about 7:00 PM IST. One story part a day.
- Everything free. Never ask for, print or handle API keys. Original stories, characters and artwork only:
  never copy another channel's.

**Test runs (a demo for the owner):** if the task prompt says TEST RUN, make today's part completely and send
the owner the video, but do not publish it to `gh-pages`, do not post it anywhere and do not add a log row.
Commit and push the storyboard, the story plan and the part folder as usual. The next real run then finds that
part made but not posted, and posts it (see "which part today").

## 0. Check first
1. **Pre-approved video:** if `ready/<today>-kahani-*.json` exists and its `slug` is not in
   `topics/kahani_used.csv`, post that exact video with the captions, title, tags and first comment in that
   JSON (section 5), log it, delete those ready files in a commit, report, and make nothing new today. Other
   files in `ready/` belong to the horror run: leave them.
2. **Already posted today:** if `topics/kahani_used.csv` has a row for today, stop. Send nothing.
3. **Do not collide with the horror run.** Both runs use the `voice` branch (replaced by every voice job) and
   the `gh-pages` branch (replaced by every publish). Before pushing a storyboard, and again before
   `publish_pages.sh`, fetch `origin/main` and look at `topics/horror_used.csv`: if it has no row for today and
   it is before 5:30 PM IST, the horror run may still be working, so wait (check every 5 minutes), then go on.
   After 5:30 PM IST go on anyway.
4. `queue/` is not this run's: leave it alone.

## 1. Which part today
- **A part a test run already made:** if `topics/kahani_series/` holds a plan whose next part is not in the log
  and `anim/stories/<slug>-p<N>/film.py` for that part exists, that is today's part. Do not write it again: copy
  that part's storyboard to `storyboards/<today>-kahani-<slug>-p<N>.json`, push it (new voice clips), run
  `voice_prep.py` into the same folder, then render, check and post as usual. Otherwise:
- Read the last row of `topics/kahani_used.csv` (column `series_part`, e.g. `do-dukaan 2/3`). If it is part 1
  or 2, **today is the next part of that story**: read `topics/kahani_series/<slug>.md` and the previous part's
  folder `anim/stories/<slug>-p<N-1>/`, and keep the same people, voices and places. If a day failed, the next
  run makes the missing part (never skip a part).
- Otherwise **start a new story**: take the first unused idea in `topics/kahani_ideas.md` (or a fresher
  original idea), never repeating a story, lesson or setting from the last 3 stories, and never the place the
  horror series is using this week. First write its plan `topics/kahani_series/<slug>.md`: the title (Hinglish,
  keyword first), the people (name, look in one line, voice), the place or places, and for each part its hook
  (3-6 words), its 8-10 shots in one line each, and its ending. Commit the plan with Part 1 and mark the idea
  used in `topics/kahani_ideas.md`.
- Keep the queue full: if fewer than 6 unused ideas remain, add 6 new ones in the same one-line format.

## 2. The story
- **Original.** Never retell a film, TV serial, another channel's video or a known tale (Panchatantra,
  Akbar-Birbal, Tenali Rama, a famous folk tale) by name or scene by scene. A familiar shape is fine (a miser
  learns to share); the people, the place and what happens are ours. Invented names.
- **Tone:** warm and funny with a little drama, simple village and small-town life, something a whole family
  can watch together. The lesson (`seekh`) arrives in Part 3 as one short narrator line, shown by what
  happens, never preached.
- **Never:** politics, parties or elections; religion, caste or community; real people, brands or places by
  name; health, medicine, cures or superstition as advice; money or legal advice; violence, cruelty to animals
  or a child in danger; alcohol, tobacco or gambling shown as fun.
- **Three parts.** Part 1: the people, the problem and its first turn, ending on a cliffhanger (a question the
  viewer wants answered). Part 2: a one-line recap, then the plan goes wrong or the secret comes closer, and a
  bigger cliffhanger. Part 3: a one-line recap, the turn nobody expected, the lesson, and a warm or funny last
  picture.
- **Rotate the setting:** khet, chaupal, haat or bazaar, kuan or talab, school, dukaan, mela, bus adda, nadi aur
  naav, shaadi, aam ka baag; and the season (baarish, garmi, kohra, sardi ki dhoop).
- Spoken Hindi in Devanagari, short sentences (5-12 words), no "..." inside a line (use a comma).

## 3. Script and voices
- 12-16 short lines, 40-46 s of speech, 55-62 s in all with the acting and the end card. Count the words before
  the voice job: with the quick "sketch pace" these voices speak about 3 words a second, so 120-140 words.
  At least half the lines are spoken by the people on screen; the narrator sets the scene, bridges time and
  says the last line.
- Voices (Gemini, through the voice job). Narrator `Sulafat` with the storyteller style in the sample
  storyboard. People keep one voice per kind of person, every time: young man `Puck`, man or father `Algenib`,
  old man `Enceladus`, grandmother `Gacrux`, woman or mother `Kore`, neighbour aunty `Laomedeia`, loud shopkeeper
  or show-off uncle `Fenrir`, schoolmaster `Charon`, official or watchman `Alnilam`, teenage girl `Leda`, boy
  `Zephyr`, small girl `Achernar`. 2-3 people per story. Every line has `who` and a `style` (who they are plus
  the feeling of that line).
- Storyboard: copy `storyboards/2026-12-09-kahani-tapakti-chhat-30s.json` and keep its top-level fields
  (`"kind":"skit","theme":"village","look":"toon","format":"kahani"`; any theme other than horror gets the
  sketch pace automatically). Set `title`, `hook`, `series` (`"GAON KI KAHANI · PART N/3"`), `post_title`, the
  cast, and the beats' `who`, `say` and `style` (only these are used; the pictures come from `film.py`). Save as
  `storyboards/<date>-kahani-<slug>-p<N>.json`, commit and push to `main` (after the check in 0.3), then:
  ```
  bash scripts/get_voice.sh storyboards/<file>.json work/voice_raw
  python3 anim/tools/voice_prep.py storyboards/<file>.json work/voice_raw anim/stories/<slug>-p<N>/voice
  ```

## 4. Draw, render, check
Exactly as ANIM_RUN.md sections 2 and 3, in `anim/stories/<slug>-p<N>/`, starting from
`anim/stories/tapakti-chhat/film.py` (Part 2+ from the previous part's folder). What differs from horror:
- Bright daylight or a warm evening by default; night only when the story needs it.
- Badge `गाँव की कहानी` (green pill), yellow title, the spoken word in yellow, as in the sample.
- A new place and new-looking people for every story (ANIM_RUN.md section 2); the sample's lane, room, Kishan
  and Kaka are not to be reused.
- Sound: an ambience that fits the place (`sfx.rain`, `sfx.wind`, `sfx.crickets` in the evening), small funny
  effects (`plop`, `whoosh`, `footstep`, `click`), and a background tune,
  `sfx.tune(TOTAL, 'desi', seed=<one number per story>)`, mixed at 0.10-0.16 and ducked under the voices (the
  same seed for the three parts of a story; `'lofi'` for a gentle story, `'funky'` for a silly one). No horror
  cues.
- Comedy needs timing: a beat of stillness before the punchline, then a big full-body reaction.
- The camera keeps its distance and the place lives (owner, 13 Dec 2026; ANIM_RUN.md section 2): talks are two-shots
  with the place in the picture, close-ups rare and short, at least two moving things behind the people in every
  shot (the sample: washing on a line, a dog, a neighbour passing, a cat on the cot).
- Many backgrounds and a tune (owner, 10 Dec 2026; ANIM_RUN.md section 2): at least 4 backgrounds in a part, none
  held longer than 15 s, no shot longer than 10 s, inserts and establishing shots between the dialogue; the sample
  has a leaking-roof insert (`roof_leak`). `film.py plan` must print no `FIX:` line.
- End card: Part 1 `EndText('PART 2', 'KAL SHAAM 7 BAJE')`, Part 2 `EndText('PART 3', 'KAL SHAAM 7 BAJE')`,
  Part 3 `EndText('NAYI KAHANI', 'KAL SHAAM 7 BAJE')`. In Part 3 the lesson shows as a line of text just before
  the card (the sample's `self.moral`).

## 5. Post (about 7 PM IST)
- `bash scripts/publish_pages.sh work/short.mp4 work/cover.jpg <date>-kahani-<slug>-p<N>` (after the check in
  0.3), then Instagram (Windsor `create_video_post` + first comment), YouTube Short (Metricool brand 8158859,
  category `ENTERTAINMENT`, `madeForKids` false, `isAiGeneratedContent` false) and Facebook Reel (Windsor
  `create_reel`), exactly as DAILY_RUN.md 4, 4b and 4c.
- YouTube title: keyword first, under 70 characters, e.g. "Do chai ki dukaan 😄 Part 1/3 | Gaon ki Kahani
  #shorts". 6-10 tags: hindi kahani, gaon ki kahani, hindi moral story, hindi cartoon kahani, kahaniya, the
  story's own words, "part N". Parts 2 and 3: second line of the description "⏮️ Pichhla part: <previous
  part's youtube_url from topics/kahani_used.csv>".
- Caption: line 1 the title; line 2 "Gaon ki Kahani, Part N/3"; 1-2 teaser lines without the ending; Parts 1
  and 2 "Part N+1 kal shaam 7 baje 😊", Parts 2 and 3 "Pichhla part profile par hai 👆"; one comment question;
  one share line ("Us dost ko bhejo jo ... 😄"); at most 5 hashtags: `#hindikahani #gaonkikahani #moralstories
  #kahaniya` + 1 setting tag; last line `🎙️ AI voice · Kahani kaalpanik hai (fictional story)`.
- First comment: Parts 1 and 2 "Part N+1 mein kya hoga? 👇 Follow kar lo, kal shaam 7 baje"; Part 3 an A/B
  question or "Agli kahani kis par ho? A) ... B) ... C) ... 👇".
- Ready before 6:55 PM IST: schedule the YouTube post for 7:00 PM with Metricool and post Instagram and
  Facebook at 6:58-7:02 PM. Ready later: post at once.
- Not ready by 9:00 PM IST, or a check fails: do not post; send the owner the video (if any) and the reason.
  The next run makes that part.

## 6. Log, commit, report
- `topics/kahani_used.csv`: `date,slug,idea,status,instagram_media_id,youtube_url,series_part`
  (`series_part` = `<slug> N/3`).
- Commit the part folder (`film.py`, `voice/lines.json`), the storyboard, the story plan, the idea queue and
  the log; push to `main`.
- Report to the owner as ANIM_RUN.md section 5 says: short Hinglish, the MP4 and its length, the live links,
  the story title and part (N/3), what happens and the cliffhanger, the voices used, and that the audio was
  checked by loudness only. The channel performance lines are in the horror run's report; do not repeat them.
