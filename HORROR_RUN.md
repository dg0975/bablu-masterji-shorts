# Horror run: one "Raat ki Kahani" horror story part, Monday, Wednesday and Friday evenings

> **14 Dec 2026 night (owner), read first: the weekday horror Shorts are STOPPED** ("Monday to Friday 5 din [moral
> stories], Saturday or Sunday ko real stories horror ya real based normal stories long video dalna"; "esi madeup
> story nhi"). Horror is now only the **Sunday ~5-minute 16:9 film** (`LONG_RUN.md`): one complete story from
> `topics/horror_sources.md`. Still used by that film: section 2 "Stories from a source" (the copyright test, place
> legends, credit lines), the content rules, the voices and the caption rules. The "which part today", Mon/Wed/Fri,
> Tue/Thu, 2-part/3-part, end-card and Shorts-posting wording below is history. `topics/horror_ideas.md` (made-up
> ideas) is not used any more.

> **Every YouTube Short links the latest long video (owner, 12 Dec 2026, 11 PM: "mere shorts mai mere long video ka link jarur dalna kal se").** Every horror Short and every "Golu aur Bhoot" Short, from 13 Dec: run `python3 scripts/last_video.py long` and put its URL (i) as the **first line** of the YouTube description: "▶️ Poori kahani (5 min) dekho: <url>", (ii) at the end of the Metricool `firstCommentText` ("Poori 5 min wali kahani 👉 <url>"), and (iii) in the Facebook Reel caption. Keep the "⏮️ Pichhla part" line as the second line where it applies. Links in a Short's description are not clickable inside the Shorts player, so the run's report to the owner must also say "YouTube Studio > is Short > Related video: <url>" so the owner can set that clickable link by hand. If the script prints nothing, leave the lines out.

> **12 Dec 2026, later (owner): "YouTube mai horror comedy rkho or story m v thodi thodi comedy".** The Mon/Wed/Fri YouTube comedy Short is now **horror-comedy**: a spooky setup (dark room, bhoot, haunted house, a noise at night) that turns funny, with the same recurring cast every time (darpok Golu, fearless Dadi, show-off Gupta ji, one friendly ghost) and a question/shock title; never really frightening, family-safe, no science. The horror parts (Tue/Thu) and the weekend long videos get **a little comedy**: 1-2 comic-relief beats in a horror Short (2-4 in the Sunday film), never in the opening hook, the scariest moment or the ending; the Saturday story gets a light joke at least every 30-40 s.

> **12 Dec 2026 (owner), read first:** horror now runs only **Tuesday and Thursday** as **2-part** stories (Part 1 Tuesday, Part 2 Thursday; a story is finished after Part 2, `series_part` `<slug> N/2`). Every part stands alone: a one-line spoken hook/recap in the first 3 seconds, a YouTube title that starts with a scary question (part number only near the end). End cards: Part 1 "GURUVAAR SHAAM 6 BAJE", Part 2 "NAYI KAHANI" + "MANGALVAAR SHAAM 6 BAJE". This overrides the Mon/Wed/Fri and 3-part wording below. The README's top box has the full weekly plan.

> **Standing rules for every cartoon film (10 and 13 Dec 2026): the box at the top of ANIM_RUN.md.** One body
> that faces where it goes (`toon.Walker`), people who talk turned to each other and not to the camera
> (`toon.face_to`), at least 4 backgrounds in a part, a light tune under the
> whole video, people filmed from a comfortable distance (close-ups rare and under 3 s), a living background
> (`anim/gn/life.py`); `anim/tools/film_check.py` must end with `OK` before a film is rendered or posted.
>
> **Current plan (10 Dec 2026, see the README's top box):** the horror part is made in the code-drawn flat
> cartoon look (follow ANIM_RUN.md) and goes live **Monday, Wednesday and Friday at 6 PM IST on YouTube Shorts and
> Facebook Reels only, not Instagram** (Instagram gets only the daily science explainer at 4 PM; Tuesday and
> Thursday get the comedy Short, COMEDY_RUN.md). One 3-part story a week: Part 1 Monday, Part 2 Wednesday, Part 3
> Friday. Every horror video goes into the YouTube playlist `PLDlN13IblbOs` once it is live. On Sunday the week's
> finished story is retold as one 5-minute 16:9 YouTube video (LONG_RUN.md). This file still holds the story,
> voice, caption and posting rules that ANIM_RUN.md points to. The owner wants horror that really frightens
> (ANIM_RUN.md, "Horror staging"), still inside the content rules below. "Gaon ki Kahani" (KAHANI_RUN.md)
> has no scheduled task.

Owner decision, 3 Dec 2026: the channel's daily post is now a **60-second Hindi horror story**
("pure horror story", "halka spooky"), because the science skits stopped getting views.
**Owner feedback the same day: the characters must be on screen and act the story out** ("story
mein jaisa character bataya, waisa hi character bhi hona chahiye"; narration over pictures alone is
not enough). So every story is a horror *skit*: the channel's drawn cast plays the people in the
story, a narrator tells it, ghosts are pale see-through cast members. References (read one fully):
`storyboards/2026-12-03-horror-lift-7-v2.json` (custom drawn lift/corridor/dining sets, ghost
Mummy), `2026-12-03-horror-train-333-v2.json` (painted night train, ghost Dadaji, Papa as the TT),
`2026-12-03-horror-jhoola-v2.json` (village yard with a swinging jhoola, ghost Chutki, Dadi).
The first narrated-only versions (same names without `-v2`) are not the format any more.
SKIT_RUN.md (comedy skits) is paused but kept. DAILY_RUN.md still holds the posting (4, 4b, 4c),
monetisation (1b, except where this file differs) and report (5) rules.

Since 9 Dec 2026: the run starts about 4:10 PM IST and the part goes live about **6:00 PM IST on YouTube and Facebook only**
(ANIM_RUN.md top box; was 4 PM on all three platforms). Since 10 Dec 2026 one post on Monday, Wednesday and Friday
only (Tuesday/Thursday comedy, weekends the 5-minute video, `LONG_RUN.md`). Never "kal" for the next part: Monday →
"Budhvaar", Wednesday → "Shukravaar", Friday → "Somvaar" in the end card, caption and first comment.

## 0. Check first
1. **Pre-approved video:** if `ready/<today>-*.json` exists and its `slug` is not yet in
   `topics/horror_used.csv`, post that exact video (`video`, `cover`) with the captions, title,
   tags, first comment and `thumb_offset_ms` in that JSON, as section 4 says (publish_pages.sh,
   YouTube, Facebook; no Instagram since 9 Dec 2026), log it in `topics/horror_used.csv`, push, delete the ready files in
   a commit, report. Do not make a new story that day.
   **Exception, `"then_make_next_part": true` in that JSON** (6 Dec 2026: the owner-approved
   skit-style remake of Part 2 goes out together with Part 3): post it as above first (log its
   `series_part`, e.g. `missed-call-amma 2/3 (v2)`, its `youtube_url`, delete the ready files), then
   **carry on with sections 1-4 the same evening** and make and post the next part (Part 3), in the
   new skit-style look (section 2, "Owner feedback 5 Dec"). For section 1 the `(v2)` row counts as
   that part, and its `youtube_url` is the "Pichhla part" link. Check 2 below does not stop the run
   because of that row. One report at the end covering both videos.
2. **Already posted today:** otherwise, if `topics/horror_used.csv` already has a row for today
   (posted by hand or by another session), stop: today's post is done. Send nothing.
3. `queue/` holds extra videos another session posts at set times; leave it alone.

## 1. Which part today: 3-part story series (owner decision, 3 Dec 2026, from 4 Dec)
Every story runs over **3 days, one part per day** (Part 1/3, 2/3, 3/3), so viewers come back to
see what happens next. The 3 Dec trials (EP 1-3) were standalone stories; the series starts 4 Dec.
- Read the last row of `topics/horror_used.csv` (column `series_part`, e.g. `missed-call-amma 2/3`).
  If it is part 1 or 2 of a story, **today is the next part of that same story**: read its plan in
  `topics/horror_series/<story-slug>.md` and the previous parts' storyboards
  (`storyboards/*-horror-<story-slug>-p*.json`) and keep the same cast mapping, names, voices,
  sets and look. If a day failed, the next run makes the missing part (never skip a part).
- Otherwise (part 3 done, or only trials so far) **start a new story**: **from 14 Dec 2026 take the first unused
  story in `topics/horror_sources.md`** (a classic whose copyright has ended, or a famous legend of a real place;
  section 2, "Stories from a source"); `topics/horror_ideas.md` (made-up ideas) only if that queue is empty. Never
  repeat a story, twist or setting from the last 3 stories, and first write its plan `topics/horror_series/<story-slug>.md`:
  title (keyword-first Hinglish, e.g. "Hostel ka missed call"), the cast mapping, the sets, and
  for each part: its hook (3-6 words), 5 shots in one line each, its scariest image (for the
  teaser), and its ending. Part 1 = setup and the first impossible event, ends on a cliffhanger
  (the ghost is seen for the first time / a question nobody can answer). Part 2 = it gets worse, a
  normal person reveals a clue, ends on a bigger cliffhanger. Part 3 = the truth and the twist,
  ending on a chilling loop line (not a happy ending, no moral). Commit the plan with Part 1.
  Mark the story used in `topics/horror_sources.md` (or the idea in `topics/horror_ideas.md`). The plan also
  names the source and its credit line.
- Keep the idea queue full: if fewer than 6 unused ideas remain, add 6 new one-line ideas with
  enough plot for 3 parts (slug: setting, who, the creepy event, the clue, the twist).
- Rotate settings: home at night, building/lift/parking, railway/bus/highway, village (haveli, kuan,
  peepal, khet), hostel/school/coaching, hospital corridor (no medical detail), wedding/shaadi,
  market at closing time, phone/WhatsApp/call horror.

**What changes per part:**
- Storyboard file `storyboards/<date>-horror-<story-slug>-p<N>.json`; `"series":"<STORY TITLE IN
  CAPS> · PART N/3"`; `"post_title"` like "Hostel ka missed call 😱 Part 1/3 | Hindi Horror Story #shorts".
- Part 2 and 3: after the teaser shot, the narrator opens with a 1-line recap (4-6 s,
  "पिछली बार, नेहा को रात दो बजकर चौदह मिनट पर अपने ही नंबर से कॉल आया था।"), then new events only.
- Endnote card in the last 2.4 s (engine field, horror theme): Part 1 `"endnote":"PART 2\n*BUDHVAAR 6 PM* 👻"`,
  Part 2 `"endnote":"PART 3 (LAST)\n*SHUKRAVAAR 6 PM* 👻"`, Part 3 `"endnote":"NAYI KAHANI\n*SOMVAAR 6 PM* 👻"`
  (the next horror day, never KAL; old engine only);
  set `"outro": 2.2` so it shows over a still, scary last frame.
- Captions: line 2 "Part N/3 · Raat ki Kahani"; Part 1 and 2 add "Part N+1 <next horror day> shaam 6 baje 👻",
  Part 2 and 3 add "Pichhla part profile par hai 👆". Comment question: Part 1/2 "Aapko kya lagta
  hai, Part N+1 mein kya hoga? 👇"; Part 3 an A/B or "aap hote to kya karte?" question. First comment:
  Part 1/2 "Part N+1 <next horror day> 6 PM. Follow kar lo taaki miss na ho 👻"; Part 3 "Agli kahani kis par
  ho? A) ... B) ... C) ... 👇". YouTube tags add the story title words and "part 1/2/3".
- Log `series_part` as `<story-slug> N/3`.
- **Every YouTube description gets the last video's link** (owner, 10 Dec 2026: "youtube mai last video ka link dalna
  start kr do"): second line "⏮️ Pichhla part: <url>" on Part 2 and 3, "⏮️ Pichhli kahani: <url>" on Part 1, with
  `<url>` from `python3 scripts/last_video.py horror` (the newest horror video before today; prints nothing = leave
  the line out). Shorts do not make these links clickable (YouTube, since Aug 2023), so the report also says
  "YouTube Studio > is Short > Related video: <url>" for the owner to set by hand (the API cannot set it). The
  engagement run adds "Agla part" to the older video when it has YouTube write access.

## 2. Write it (the story first, then the JSON)
**Stories from a source (owner, 10 Dec 2026: "Horror story kisi source se nikaloge to shi rhega... jo real
incident based ya phir kisi novel ki ho"; the made-up stories had started to feel the same):**
- **A classic whose copyright has ended:** the author died more than 60 years ago (India: life + 60) and the story
  was first published before 1931 (USA): Tagore, Kipling, Saki, M. R. James, Dickens, Poe, folk tales such as
  Baital Pachisi and Thakurmar Jhuli. Retell it in our own Hindi words with our own scenes; never use a copied
  translation's text. **Never a modern novel or story** (Ruskin Bond, Stephen King, Narayan Dharap and every other
  living or recent author), a film, a web series, a TV serial or a creepypasta: that is a copyright strike and can
  cost the channel monetisation.
- **A famous legend of a real place in India** (Kuldhara, Bhangarh, Delhi Cantonment road...): told as a legend
  ("log kehte hain"), never as a "sachchi ghatna" or "real incident", because the channel cannot prove it and a
  false claim misleads viewers. **No real crime, accident or news tragedy, no real victim, no living person
  named**, no caste or religion, and leave out legends whose heart is black magic (Bhangarh's tantrik) or a
  death.
- Every caption and description carries the credit line from `topics/horror_sources.md` ("Kahani: Tagore ki
  'Kshudhita Pashan' (1895) par aadharit" / "Ye Kuldhara ki ek mashhoor lok-katha par aadharit kahani hai"), and
  the last line stays "🎙️ AI voice · Kahani kaalpanik hai".
- The source decides the story, the twist and the mood (a palace that pulls you in, a sad rickshaw, a prank with no
  ghost at all): follow it, so the stories stop being the same "it does not exist" reveal with a face at the end.

**Content rules (halka spooky, monetisable):**
- Every story comes from a source as above (or, if that queue is empty, is original). Never a film, web series,
  creepypasta, modern book, real crime, real person or brand, or a news tragedy. Invented names (Rohan, Neha...)
  for the people, also in a legend.
- Suspense, silence, sounds, a wrong detail, a twist. **No gore, blood, violence, death scenes,
  suicide, abuse, possession rituals, black magic, religious figures or symbols**, and no children in
  danger (a ghost child's voice is fine; a real child being hurt is not). Nothing that tells viewers
  to try a dangerous "challenge".
- Spoken Hindi in Devanagari, simple, first person ("मैं"), like telling a friend at night.
  Short sentences, 5-12 words. No "..." inside `say` (use a comma).

**Shape of each part (55-62 s, a teaser shot + 5 shots, 2-3 beats each, about 11-12 lines, 120-135 words).**
The list below is the shape of a whole standalone story; in the series, Part 1 covers 1-3 and ends
on a cliffhanger, Part 2 recaps then does 3-4 and ends on a bigger cliffhanger, Part 3 recaps then
does 4-5:
1. Hook (0-5 s): the impossible fact in the first line ("हमारी बिल्डिंग में सिर्फ़ छह मंज़िलें हैं।
   फिर भी लिफ़्ट सात पर रुकी।"). The scene-1 headline is the hook text, 3-6 words, one `*word*`.
2. Build-up: the setting, one creepy detail.
3. Escalation: a voice/question/sound repeats (rule of three works well).
4. The proof: someone normal (TT, Dadi, Mummy on the phone, watchman) reveals the truth.
5. Twist + loop: the last line makes the first frame scary again (the display shows 7 again; the
   question appears on the glass; "अब आपकी बारी"). End on the scariest line, no moral, no CTA spoken.

**Voices (Gemini, via the voice job):** narrator `"gvoice":"Algieba"` with the narrator style from
the trial storyboards (deep, hushed male storyteller) plus the emotion of each line; 1-2 character
voices per story, consistent per role: ghostly kid `Achernar`, old man `Enceladus`, mother/woman
`Sulafat`, grandmother `Gacrux`, official/TT/watchman `Alnilam`. Every beat has `who` and `style`.
If Gemini fails with every key, use Sarvam for all lines (`"tts":"sarvam"` top level is already the
fallback) and mention it.

**Storyboard top level** (copy from a v2 trial): `"kind":"skit","theme":"horror","format":"horror"`,
`"hook"` (3-6 words, one `*word*`, the impossible fact), `"series":"<STORY TITLE> · PART N/3"`,
`"music_style":"horror","music":0.24,"duck":0.55,"lead":0.25,"gap":0.22,"outro":1.2,"max_pause":0.3,"hook_top":190`,
`"handle"`, `"post_title"`, the Sarvam fields. Part N comes from section 1.
`theme: horror` gives the dark blue grade, vignette, candle flicker and lightning (`"flash"`), and
keeps lines un-rushed (no comedy pace, longer gaps).

**Cast = the story's people.** Map each person to a drawn character and give them the story name
in `cast.<id>.name` (the subtitle tag): a boy = `golu` / `bunty`, a young man = `raju`, a girl/teen
= `pinky`, a woman/mother = `mummy`, a man/official/TT/watchman = `papa` or `gupta`, an old man =
`dadaji`, grandmother = `dadi`, small child = `chutki`, a neighbour aunty = `aunty`. Rotate who plays
the lead; never the same lead two days running. Do not use `masterji`.
- Narrator: cast entry `"narrator":{"name":"Kahani","engine":"gemini","gvoice":"Algieba","offscreen":true,"rate":1}`
  (off screen; beats with `"who":"narrator"`). Character voices as above; every cast entry gets
  `"rate":1` (no comedy speed-up); a ghost kid gets `"pitch":0.01`. A voice heard from a phone is an
  `offscreen` cast entry (see `phone` in the lift trial).
- Ghosts: `"ghost":true` on the cast member in that shot (pale, glowing, see-through, floating;
  `"alpha":.85` for a ghost that should pass as a person at first). `"hidden":true` + a beat
  `"appear":["id"]` (with `"fade_at":<s>`) makes someone fade in; `"vanish":["id"]` fades them out.
  The best scare is a ghost appearing right behind the lead on the last beat with `"punch"`,
  `"flash"` and `"sfx":"sting"` (see the v2 trials).
- Act every beat: `act` poses that match the line (`shock` for fear, `think` for doubt, `sad`
  for guilt, `point` at the scary thing), `tremble` on fear, one or two `punch` crash zooms, a cast
  `"turn":180` for a back view walking into the dark. While the narrator speaks, the lead still acts.
  Held props via `"show":{"icon":"phone","where":"hand","on":"golu"}` (phone, bulb as a torch,
  report as a chart); at most 2 white sticker cards per video (they break the mood).

**Upgrades the owner approved on 3 Dec ("aur better"), use them every time:**
- **Teaser cold open:** shot 0 is a 1.7 s silent `hold` showing this part's scariest image (the ghost
  with the lead, `"punch"` on the ghost at 0.35 s, `"flash":0.4`, `"sfx":"sting"`, `tremble` on the
  lead; never flash at 0 s, frame 1 must not be white), with `"hook_until":2.2`. Then the story
  starts from the beginning in shot 1.
- **Ghost voice:** ghost cast entries get `"fx":"ghost"` (hollow echo). Real people never.
- **Ghosts glitch** by themselves (a short sideways jitter now and then); nothing to set.
- **Walking:** beat field `"move":{"id":{"x":..,"y":..,"scale":..,"dur":s}}` glides a character
  there over the beat with a walking bounce (into a corridor: raise y a little and shrink scale;
  running in: start off screen x -120). Do not `punch` a character in the same shot after a move.
- **Word-by-word subtitles** (the spoken word turns red) are automatic with `theme: horror`.

**Owner feedback 5 Dec 2026 ("visuals acche nahi, characters ek hi jagah par hil rahe hain, skit type
banao"): every horror video now looks like the comedy skits.** Reference:
`storyboards/2026-12-05-horror-missed-call-amma-p2-v2.json` (the remade Part 2). Rules:
- **Painted sets first.** Use a painted set (`"set":"<name>","night":true`, top-level
  `"bg_extras":false`) for every shot that has one: `hostel_room`, `warden_room` (also fine as any
  old office / an elder's room at night), `bedroom`, `livingroom`, `kitchen`, `train`, `classroom`, ...
  (all files in `engine/assets/bg/`). Hand-drawn `bgjs` sets only for places with no painting (e.g. the
  corridor, a lift), at most 2 shots per video. New painted places: add a prompt to
  `art/requests.json` (`items`) and push; if the art job fails (no image quota), ask the owner to make
  it in the Gemini app, save it as `art/src/<name>.png` and run `scripts/make_bg.py`; meanwhile use the
  nearest painted set. `scripts/make_night_sets.py` shows how a day set was turned into a night one.
- **Movement in every shot.** Each shot has at least one real walk: `"move":{"id":{"x","y","scale",
  "dur","at"}}` (legs stride, arms swing, the body turns the way it walks; `"run":true` for running;
  `"at"` = seconds into the beat to start; set the beat `"turn"` to keep facing the door while backing
  away), or a walk-in with `"enter":"left|right"` (not in shot 0). Into the distance: lower y and
  scale. A ghost walks toward the camera (y up to 1430, scale up to 1.05). End positions at least
  280 px apart (two people) so they do not overlap.
- **Dialogue over narration.** At least half the lines are spoken by the characters on screen (or a
  voice through a door / phone); the narrator only for the recap, time jumps and the final line.
  Two or three people in most shots.
- **Cartoon acting like classic 2D cartoons** (owner: "Tom and Jerry jaisa"): at least one `"take"` (fear jump, pose `scared`) on the biggest scare of the shot, `"tiptoe":true` + pose `sneak` when someone creeps toward a door or a sound, backing away with a beat `"turn"`. See engine/references/skit.md.
- **Full-body animation** (owner 7 Dec 2026, after the Golu dance test: "is tarah ke animation
  horror mein bhi hone chahiye"). Nobody stands stiff with only the arms moving. The engine moves
  hips, knees and feet with every pose (`scared`: knees knock, body crouches and shivers; `sneak`:
  deep crouch; `shock`: feet jump apart; `angry`: wide stance; `think`: weight on one leg; `laugh`:
  knees bounce; `sad`: knees give; idle/talk: slow weight shift; `dance`: full choreography). Use it:
  in every shot each on-screen character changes between at least 2-3 different full-body poses
  over the beats, at least one walk / run / tiptoe, and a `take` or `tremble` on the scare. Keep the
  whole body in frame for these moments (zoom 1.0-1.25, `cam.on` around y 1000, not a face close-up),
  and check on the frames that legs and knees visibly move. A ghost or possessed character may use
  `dance` for a creepy moment.
- **Short horror music cues** (owner 6 Dec: "zyada horror ke liye chhote background tune"), all made
  in code, as beat `sfx` (`{"s":name,"at":s,"gain":g}`): `hit` (big scare hit, with every `take`),
  `riser` (2.4 s tension rising, place it so it ends on the scare: at = beat length - 2.4),
  `strings` (screeching stab on a reveal), `musicbox` (sad out-of-tune music box under a memory or a
  ghost child), `choir` (ghostly "aah" when a ghost appears), `chime` (ghungroo/wind chimes in an
  empty room), `ticktock` (clock, 2:14-type moments), `phonering` (old landline), `buzz` (phone
  vibrating), `static` (bad phone line, under a ghost call), `breath` (shaky breathing), plus the old
  `sting heartbeat whisper creak knock steps thunder wind drip`. **Silence before the scare:** beat
  `"hush": true` (or seconds, with `"hush_at"`) drops the background music out, then the cue hits.
  Use 6-9 cues per part and at least one hush; never more than 2 cues at the same moment.
- Vary the poses (not `shock` on every beat: `think`, `sad`, `point`, `angry`), and keep the camera
  wide (zoom 1.0-1.15) unless it is a punch or a close-up line, so the painted set shows.

**Sets (older notes):** the painted `train` with `"night":true` (add top-level `"bg_extras":false`), or a custom
drawn set per shot: `"bgjs"` = a JS function body `(t,lt,j,bt)` returning SVG markup for the
1080x1920 frame (floor line y 1400; keep the key detail at y 450-1150 so the hook and subtitles do
not cover it), and optional `"fgjs"` for a front layer (fog, writing on glass). Copy the helpers
(fog, stars, moon, flick, motes) and sets (LIFT, CORR corridor, DINE, YARD with swing and
footprints, ROOM with window) from the v2 trials and adapt them; draw new places the same way
(dark, one warm light, something moving with `t`). Motion may depend only on t/lt/j/bt.
Scares: `"flash"` and `"sfx"` as above (2-3 `sting`, 1-2 flashes per video).


## 3. Voice, check, render
1. Save `storyboards/<date>-horror-<slug>.json`, commit, push; `bash scripts/get_voice.sh <sb> work/voice`.
   Do not edit the storyboard file between pushing and the clips arriving (get_voice matches its md5).
2. `bash scripts/tighten_voice.sh work/voice 1.10` (shortens long pauses, 10% faster; narrator
   Gemini is slow otherwise).
3. `python3 engine/scripts/make_short.py <sb> --out work --check --tts sarvam --voice-dir work/voice --min 50 --max 66`
   (a horror skit: shot 0 has no `enter`, its first beat is spoken; every speaker is in the shot or `offscreen`).
   Total must be 55-63 s: over that, cut a line (push + voice again); under, add one build-up line.
   View `work/preview_sheet.jpg`: faces visible and not cut off, the scary detail on screen, poses fit the lines.
4. Full render detached (as engine/SKILL.md says), then check frames at 0.3, 3, mid-story and the
   last 2 s, and `volumedetect` (mean about -16 to -20 dB). Never post a silent or broken video.

## 4. Post and report
- `bash scripts/publish_pages.sh work/short.mp4 work/cover.jpg <date>-horror-<slug>`.
- **YouTube Short and Facebook Reel only** (since 9 Dec 2026; Instagram gets the explainer): YouTube Short
  (Metricool, scheduled for 18:00 IST, `category` `ENTERTAINMENT`, `madeForKids` false,
  `isAiGeneratedContent` false, first comment via `firstCommentText`), Facebook Reel (Windsor `create_reel`
  at 17:58-18:02, description = the caption), as DAILY_RUN.md 4b and 4c. First comment: a one-word question ("Aap hote to lift se nikalte? Haan/Na 👇" or "Part N+1
  kis jagah ki kahani ho? A) ... B) ... C) ...").
- Caption: line 1 the title; line 2 "Raat ki Kahani, Part N"; 1-2 lines of teaser without the
  twist; "Headphones lagao, light band karo 🎧"; one comment question; one share line ("Us dost ko
  bhejo jo raat ko akele ... 😨"); 5 hashtags max: `#horrorstory #hindihorror #horrorstories
  #raatkikahani` + 1 setting tag; then the story's credit line from `topics/horror_sources.md` (section 2,
  "Stories from a source"); last line `🎙️ AI voice · Kahani kaalpanik hai (fictional story)`.
- YouTube title: keyword first, under 70 chars, e.g. "Lift 7th floor par kyun ruki? 😱 Hindi Horror
  Story #shorts"; 6-10 tags (hindi horror story, horror story in hindi, bhoot ki kahani, darawni
  kahani, scary story hindi, raat ki kahani + setting words).
- Log `topics/horror_used.csv`: `date,slug,idea,status,instagram_media_id,youtube_url,series_part`;
  commit and push.
- Report to the owner (SendUserMessage + SendUserFile), short for a phone: the MP4 and length, live
  links per platform, the story in one line, its hook and twist, voices used (Gemini key 1/2/3 or
  Sarvam fallback), the "Related video" line from section 1 (the last video's link to set in YouTube Studio), and
  DAILY_RUN.md step 5's channel performance and milestone lines. During the
  first two weeks of horror also give one line comparing the last horror videos' views with the old
  skits (1,000-2,200 YouTube views each in late Nov; hybrids 232-543).
