# Horror run: one "Raat ki Kahani" horror story, every evening

Owner decision, 3 Dec 2026: the channel's daily post is now a **60-second Hindi horror story**
("pure horror story", "halka spooky"), because the science skits stopped getting views. The first
three trials were posted on 3 Dec: `storyboards/2026-12-03-horror-lift-7.json`,
`2026-12-03-horror-train-333.json`, `2026-12-03-horror-jhoola.json`. Read at least one of them
fully before writing; they are the reference for structure, voices, SVG scenes and sound.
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

**Storyboard top level** (copy from a trial):
`"theme":"horror","mascot":"none","format":"horror","series":"RAAT KI KAHANI · PART N"`,
`"music_style":"horror","music":0.24,"duck":0.55,"lead":0.25,"gap":0.22,"outro":1.2`,
`"handle":"@bablu.masterji"`, `"post_title"`, plus the Sarvam fields. Part N = rows in
`topics/horror_used.csv` + 1. Scene 1 `kicker` = "Raat ki Kahani · N"; other kickers are short
time/place stamps ("Raat 11:58", "Seat 33").

**Visuals:** every scene is a custom SVG in `viewBox='0 0 960 820'` (the horror theme shows a tall
960x820 scene under the headline; the mascot is hidden). Build them like the trials (helpers in the
trial JSON: fog, dust, stars, moon, window with rushing trees, swing, corridor, panel). Rules:
- Dark, moody, readable: deep blues/blacks with one warm light source (bulb, lantern, door glow)
  and red only for the scary detail. Big shapes; silhouettes instead of detailed faces.
- At least 3 moving parts per scene (`blink` for flickering lights, `sway` for swings/bulbs,
  `drift` for fog, `twinkle`, `rise`, `flow` for trees/rain), plus one change per beat
  (`data-step`, `data-move` like lift doors opening, `draw` for writing on glass).
- `data-hide` only works on an element that also has `data-step`.
- SVG `<text>` with class `t-big`/`t-mid` gets its colour and size from CSS (white, 54/34 px):
  put colour and size in `style` too, e.g. `style='font-size:40px;fill:#ff3b3b'`.
- Keep text inside the box (about 40 px margin) and on-screen words Hinglish, 1-4 words.
- Beat fields for scares: `"flash": <seconds>` (lightning flash), `"sfx"`: `sting` (scare hit),
  `heartbeat`, `whisper`, `creak`, `knock`, `steps`, `thunder`, `wind`, `drip`, plus `ding`.
  Use 1 sfx on most beats, 2-3 `sting`s per video, 1-2 flashes, never on every beat.

## 3. Voice, check, render
1. Save `storyboards/<date>-horror-<slug>.json`, commit, push; `bash scripts/get_voice.sh <sb> work/voice`.
   Do not edit the storyboard file between pushing and the clips arriving (get_voice matches its md5).
2. `bash scripts/tighten_voice.sh work/voice 1.10` (shortens long pauses, 10% faster; narrator
   Gemini is slow otherwise).
3. `python3 engine/scripts/make_short.py <sb> --out work --check --tts sarvam --voice-dir work/voice --min 50 --max 66`
   Total must be 55-63 s: over that, cut a line (push + voice again); under, add one build-up line.
   View `work/preview_sheet.jpg`: text inside the scene, nothing cut off, coloured text coloured.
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
