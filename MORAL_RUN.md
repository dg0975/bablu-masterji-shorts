# MORAL_RUN.md: "Bedtime Kahani", one 2-3 minute moral story, Monday to Friday at 6 PM

Scheduled task: "Bablu Masterji moral/bedtime story Short: YouTube + Facebook (6 PM, Mon-Fri)", starts 4:11 PM IST.
The task prompt has every step; this file is the reference behind it.

## Why (owner, 14 Dec 2026 night)
- "Maza nhi aaya isme" (the made-up "Golu aur Bhoot" horror-comedy, taken down the same night).
- "Ab se hamesha real story hi dalna, ya to horror ho ya normal kahin ki story... esi madeup story nhi."
- "Moral or bedtime story shi hai like panchtantra ki kahaniyan."
- "Monday to Friday 5 din yhi chla, Saturday or Sunday ko real stories horror ya real based normal stories long
  video dalna."

So this run replaces both the Mon/Wed/Fri comedy (`COMEDY_RUN.md`) and the Tue/Thu horror Shorts (`ANIM_RUN.md`
section 0, `HORROR_RUN.md`). Weekends: `LONG_RUN.md`.

## 0. Check first
- `topics/moral_used.csv` already has a row for today: stop quietly.
- `ready/<today>-moral-*.json` exists: post that owner-approved video instead of making one.

## 1. The story: from a real source only
Sources whose copyright has ended (the author died more than 60 years ago, India life + 60, **and** first
published before 1931, USA): Panchatantra, Hitopadesha, Jataka tales, Kathasaritsagara, Baital Pachisi
(Vikram-Betaal), Simhasan Battisi, Tenali Raman, Akbar-Birbal and Sheikh Chilli folk tales, Thakurmar Jhuli,
Aesop, Grimm, Andersen, Tolstoy's short tales.
- **Never** a modern author, a film, a TV serial (nor a TV show's version of Tenali or Birbal, or its character
  looks), another channel's video or a translation's text. Retell in our own simple Hindi words, our own scenes.
- **Family-safe, for children too:** soften any killing, eating or cruelty in the source to one off-screen line
  (the crocodile "wanted the monkey's heart" is fine; nobody is shown eaten). No religion, caste, politics, real
  people or brands.
- **Queue:** `topics/moral_sources.md`. The first run creates it: a header quoting the owner's words above, then
  15 stories, one line each: `slug: collection, title | characters | the story in 2 lines | the lesson in one
  line | what to soften`. Mix the collections; well-known, child-friendly stories with a clear lesson first
  (e.g. the monkey and the crocodile, the thirsty crow, the lion and the clever rabbit, the talkative tortoise,
  the blue jackal, Tenali and the thieves, Birbal's khichdi, Sheikh Chilli's dream). Take the first unused one,
  mark it `(used <date>)` when posted, keep at least 10 unused (add more when fewer remain), never repeat a story
  that is in `topics/moral_used.csv`.
- **Credit line** in every caption and description: `Kahani: <collection/author> ki '<title>' par aadharit` and
  `🎙️ AI voice`.

## 2. The film
- 9:16 (1080x1920), **2-3 minutes (90-180 s)** (owner, 15 Dec 2026: "ye video long honi chahiye thi, story short bnai hai
  tune", "atleast 1.5 min or 2 min", Mon-Fri "2-3 min"): the whole story, not a summary: how the characters meet, a
  funny moment or two, the problem, the turn, the ending and the lesson; about 22-30 voice lines. The model is
  `anim/stories/moral-bandar-magarmachh` (2 min 30 s, 27 lines, 14 places). The new engine (`anim/gn/toon.py`, flat cartoon look). Every standing rule at
  the top of `ANIM_RUN.md` holds (one body that faces where it goes, people talk facing each other, 2-4 places,
  a living background, comfortable distance, a light tune; `film_check.py` must end `OK`).
- **Longer films need more pictures:** no shot over 10 s, no place over 15 s, and `frame_check.py` must see a cut at
  least every 12 s. A zoom on the same place does not count as a cut: change the light (dusk, a grey sky, night), the
  place, or use a short reaction insert on a colour burst (the first film has five).
- **Hook on frame 1:** 3-6 words, the story's most surprising moment as a question ("Bandar ne magarmachh ko
  kaise bewakoof banaya?"), with movement from frame 1. A small **"BEDTIME KAHANI"** series tag in the first
  seconds.
- **Voices:** a warm "Naani"-style storyteller narrates in short lines; the characters speak their own lines.
  Gemini voices through the repo's voice workflow (`scripts/get_voice.sh`, then `anim/tools/voice_prep.py`).
  A light funny moment is welcome (owner, 12 Dec: comedy keeps viewers).
- **The lesson** ("Seekh: ...") as one spoken line and on screen near the end, shown by what happened, never
  preached.
- **End card:** Monday-Thursday "KAL SHAAM 6 BAJE: NAYI KAHANI"; Friday "SHANIVAAR SHAAM 6 BAJE: LAMBI KAHANI".
- **Animals:** many stories have animal characters. Draw them in the same flat cartoon look as reusable functions
  in `anim/cast/animals.py` (made on the first run that needs them, then reused and extended), and list them in
  `anim/cast/README.md`, so a crow or a monkey looks the same in every story.
- Folder `anim/stories/moral-<slug>/`, storyboard `storyboards/<today>-moral-<slug>.json`. Look at stills
  (0.0, 0.5, 1.0, 2.0, 3.0 s and the lesson) before the full render; render and checks as `ANIM_RUN.md`
  section 3, with `python3 anim/tools/frame_check.py work/short.mp4 85 185` ending `OK`.

## 3. Post (6 PM): YouTube Shorts + Facebook Reels, never Instagram
- `scripts/publish_pages.sh` only once the 4 PM Instagram run has logged today's row in `topics/skits_used.csv`,
  or after 5:35 PM IST (README, "Timing").
- **YouTube Short** with Metricool, scheduled 18:00 IST: brand `8158859`, `type` short, category
  `ENTERTAINMENT`, `madeForKids` false, `isAiGeneratedContent` false. Title `<hook question> 🐒📖 | <Story title> |
  <collection> Moral Story in Hindi #shorts`. Description: the long-video line first (README box), 2-3 lines,
  the lesson, the credit line, "Aapko is kahani se kya seekh mili?", 4-6 hashtags incl. `#moralstory
  #hindikahani #bedtimestory`. `firstCommentText` = the question plus the long-video link.
- **Facebook** through Meta's API at 17:55-18:00: `posts/<today>-fb-moral-<slug>.json` =
  `{"video_url": "<Pages .mp4 URL>", "targets": ["facebook_video"], "fb_title": "<Story> | <collection> ki Kahani",
  "fb_description": "<caption>"}`, then `scripts/meta_post.sh` on it. These stories are over 90 s and the Reels API
  only takes 3-90 s, so they go up as a normal Page video (`facebook_video`); use `"facebook"` (a Reel) only for a
  video of 90 s or less. Never post twice: on a timeout look at `status/` on the `meta` branch first.
  Windsor (`facebook_organic`, account `1473702775829521`, `create_reel`) only if Meta reports an error and the
  trial still works.
- Never post a silent, broken or unchecked video. Not ready by 7:30 PM: do not post; send the owner the video
  and the reason.
- **Playlist:** `PLPXHj35rHj8c` "Gaon ki Kahaniyan 📖 Hindi Stories" (Windsor `youtube`, account `97814`,
  `add_video_to_playlist`, while the trial lasts; otherwise the report says to add it in YouTube Studio). If the
  owner makes a separate moral-stories playlist, use that instead.

## 4. Log, commit, report
- `topics/moral_used.csv` (header `date,slug,source,title,status,youtube_url,facebook_url`), commit the film
  folder, storyboard, `anim/cast/` changes, `topics/moral_sources.md` and the log, push to `main`.
- Report to the owner (short Hinglish, phone): the MP4, its length, the YouTube and Facebook links (Meta API or
  Windsor fallback), the "Related video" line, the source and title, the story in two lines and its lesson, the
  voices, that audio was checked by loudness only, and the playlist. Never ask for, print or handle keys/tokens.
