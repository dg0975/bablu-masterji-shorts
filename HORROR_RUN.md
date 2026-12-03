# Horror run: one "Raat ki Kahani" horror story, every evening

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

Run starts 18:09 IST; the post goes live about 6:30-7:00 PM IST. One post per day.

## 0. Check first
1. **Pre-approved video:** if `ready/<today>-*.json` exists and its `slug` is not yet in
   `topics/horror_used.csv`, post that exact video (`video`, `cover`) with the captions, title,
   tags, first comment and `thumb_offset_ms` in that JSON, as section 4 says (publish_pages.sh,
   Instagram, YouTube, Facebook), log it in `topics/horror_used.csv`, push, delete the ready files in
   a commit, report. Do not make a new story that day.
2. **Already posted today:** otherwise, if `topics/horror_used.csv` already has a row for today
   (posted by hand or by another session), stop: today's post is done. Send nothing.
3. `queue/` holds extra videos another session posts at set times; leave it alone.

## 1. Pick the story
- Take the first unused idea in `topics/horror_ideas.md` (or a fresher original idea). Never repeat
  a story, its twist or its setting from the last 5 videos (`topics/horror_used.csv`).
- Keep the queue full: if fewer than 8 unused ideas remain, add 8 new one-line ideas (slug: setting,
  who, the creepy event, the twist) and commit them with the run.
- Rotate settings: home at night, building/lift/parking, railway/bus/highway, village (haveli, kuan,
  peepal, khet), hostel/school/coaching, hospital corridor (no medical detail), wedding/shaadi,
  market at closing time, phone/WhatsApp/call horror.

## 2. Write it (the story first, then the JSON)
**Content rules (halka spooky, monetisable):**
- Original stories only: never retell a film, web series, famous creepypasta, real crime, real
  haunted place by name, real person or brand, or a news tragedy. Invented names (Rohan, Neha...).
- Suspense, silence, sounds, a wrong detail, a twist. **No gore, blood, violence, death scenes,
  suicide, abuse, possession rituals, black magic, religious figures or symbols**, and no children in
  danger (a ghost child's voice is fine; a real child being hurt is not). Nothing that tells viewers
  to try a dangerous "challenge".
- Spoken Hindi in Devanagari, simple, first person ("मैं"), like telling a friend at night.
  Short sentences, 5-12 words. No "..." inside `say` (use a comma).

**Shape (55-62 s, 5 scenes, 2-3 beats each, about 11-12 lines, 120-135 words):**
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
`"hook"` (3-6 words, one `*word*`, the impossible fact), `"series":"RAAT KI KAHANI · PART N"`,
`"music_style":"horror","music":0.24,"duck":0.55,"lead":0.25,"gap":0.22,"outro":1.2,"max_pause":0.3,"hook_top":190`,
`"handle"`, `"post_title"`, the Sarvam fields. Part N = rows in `topics/horror_used.csv` + 1.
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
- **Teaser cold open:** shot 0 is a 1.7 s silent `hold` showing the story's final scare (the ghost
  with the lead, `"punch"` on the ghost at 0.35 s, `"flash":0.4`, `"sfx":"sting"`, `tremble` on the
  lead; never flash at 0 s, frame 1 must not be white), with `"hook_until":2.2`. Then the story
  starts from the beginning in shot 1.
- **Ghost voice:** ghost cast entries get `"fx":"ghost"` (hollow echo). Real people never.
- **Ghosts glitch** by themselves (a short sideways jitter now and then); nothing to set.
- **Walking:** beat field `"move":{"id":{"x":..,"y":..,"scale":..,"dur":s}}` glides a character
  there over the beat with a walking bounce (into a corridor: raise y a little and shrink scale;
  running in: start off screen x -120). Do not `punch` a character in the same shot after a move.
- **Word-by-word subtitles** (the spoken word turns red) are automatic with `theme: horror`.

**Sets:** the painted `train` with `"night":true` (add top-level `"bg_extras":false`), or a custom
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
- Instagram (Windsor `create_video_post`, `thumb_offset` about 3000 ms or the frame where the hook
  detail shows), YouTube Short (Metricool, `category` `ENTERTAINMENT`, `madeForKids` false,
  `isAiGeneratedContent` false), Facebook Reel (Windsor `create_reel`), exactly as DAILY_RUN.md 4,
  4b, 4c. First comment: a one-word question ("Aap hote to lift se nikalte? Haan/Na 👇" or "Part N+1
  kis jagah ki kahani ho? A) ... B) ... C) ...").
- Caption: line 1 the title; line 2 "Raat ki Kahani, Part N"; 1-2 lines of teaser without the
  twist; "Headphones lagao, light band karo 🎧"; one comment question; one share line ("Us dost ko
  bhejo jo raat ko akele ... 😨"); 5 hashtags max: `#horrorstory #hindihorror #horrorstories
  #raatkikahani` + 1 setting tag; last line `🎙️ AI voice · Kahani kaalpanik hai (fictional story)`.
- YouTube title: keyword first, under 70 chars, e.g. "Lift 7th floor par kyun ruki? 😱 Hindi Horror
  Story #shorts"; 6-10 tags (hindi horror story, horror story in hindi, bhoot ki kahani, darawni
  kahani, scary story hindi, raat ki kahani + setting words).
- Log `topics/horror_used.csv`: `date,slug,idea,status,instagram_media_id,youtube_url,series_part`;
  commit and push.
- Report to the owner (SendUserMessage + SendUserFile), short for a phone: the MP4 and length, live
  links per platform, the story in one line, its hook and twist, voices used (Gemini key 1/2 or
  Sarvam fallback), and DAILY_RUN.md step 5's channel performance and milestone lines. During the
  first two weeks of horror also give one line comparing the last horror videos' views with the old
  skits (1,000-2,200 YouTube views each in late Nov; hybrids 232-543).
