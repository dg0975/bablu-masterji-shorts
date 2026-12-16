# CHALLENGE_RUN.md: "Challenge Kahani", one 45-60 s challenge story, Monday to Friday at 6 PM

Scheduled task: the Mon-Fri 6 PM story run (starts 4:11 PM IST). The task prompt has every step; this file is the
reference behind it. Where it differs from `MORAL_RUN.md` (the 2-3 min "Bedtime Kahani" of 15 Dec), this file wins;
`MORAL_RUN.md` still holds the source, voice and posting basics.

## Why (owner, 16 Dec 2026)
- Night, in chat: "logo ko challenging video pasand aate hain"; liked "Aap kya karte?"; chose three challenge
  formats that rotate Mon-Fri: "Monday to Friday badal badal k dalte rho inhe".
- "Short ek min ya 45 second ki rkho": 45-60 s, never over about 61 s.
- "Is mere video engine se bnao or gemini voice se": the repo's flat-cartoon engine (`anim/gn/toon.py`) and Gemini voices.
- Morning, after the first finished film "Chhoti Lakeer": "aaj se yhi birbal wali video dalna". That film
  (`anim/stories/moral-birbal-chhoti-lakeer`, 60.6 s, posted 16 Dec) is **the model for this series**: its plan, the
  A/B pause card with the 3-2-1 countdown, the SAHI JAWAB card, the SEEKH card, the darbar, palace and courtyard places.
- Standing: real stories only ("ab se hamesha real story hi dalna"), classic 2D cartoon (never 3D), everything drawn
  by code (no AI images, nothing paid), original tune and voices only, a light joke inside the story is welcome.

## 1. The three formats and the rotation
| Format | Stories | The pause (at about 50-65% of the film) | After the pause |
|---|---|---|---|
| **BIRBAL SE TEZ?** | Akbar-Birbal or Tenali Raman clever-solution tales | the problem in the first seconds, then "Aap Birbal hote to kya karte?" with A/B option cards | Birbal's (Tenali's) trick, SAHI JAWAB card |
| **BETAAL KA SAWAAL** | Baital Pachisi (Vikram-Betaal) | the tale ends in Betaal's own riddle; Betaal asks the viewer | Vikram's answer from the source |
| **CHOR PAKDO** | folk tales where a thief or liar is caught by a clue | "CHOR KAUN?"; every clue is fairly visible on screen before it, so sharp viewers can solve it (rewatch value) | the catch, then the thief's own words |

Rotation: take the format **after** the one in the last row of `topics/challenge_used.csv`, in the order
Birbal se Tez? → Betaal ka Sawaal → Chor Pakdo → Birbal se Tez? ...

## 2. The story
- Queue: `topics/challenge_sources.md` (one line per story: `slug | format | collection, title | characters | the
  story in 2 lines | the challenge question and its answer | the fair clues shown before the pause | what to soften`).
  Take the first unused story of today's format; never repeat one in `topics/challenge_used.csv` or
  `topics/moral_used.csv`; mark it `(used <date>)` when posted; keep at least 4 unused per format.
- Sources (copyright ended: author died more than 60 years ago AND first published before 1931): Akbar-Birbal,
  Tenali Raman and Sheikh Chilli folk tales, Baital Pachisi, Simhasan Battisi, Panchatantra, Hitopadesha, Jataka,
  Kathasaritsagara, Thakurmar Jhuli, Aesop, Grimm, Andersen, Tolstoy's short tales. Never a modern author, a film,
  a TV serial (nor any TV "Akbar Birbal", "Tenali Rama" or "Vikram Betaal" show's version or looks), another
  channel's video or a translation's text: retell in our own simple Hindi words.
- Family-safe: soften any killing, beheading, eating or cruelty to one off-screen line, or pick a gentler tale. No
  religion, caste, politics.
- Credit line in every caption/description: `Kahani: <collection> ki '<title>' par aadharit` + `🎙️ AI voice`.

## 3. The film
- 9:16 1080x1920, **45-60 s**, about 10-13 voice lines (Naani narrating off screen, Gacrux, plus the characters'
  own voices). Count the words before the voice job: about 2.6 words a second (11 lines, ~120 words = 60 s).
- Hook on frame 1: 3-6 words stating the challenge as a question (e.g. "BIRBAL SE PEHLE / CHOR PAKDOGE?"), movement
  from frame 1 (`SKIT_RUN.md` 2c).
- **The pause** at about 50-65%: a colour-burst card with the question in big letters ("CHOR KAUN?", "AAP KYA
  KARTE?" with A/B option cards, or Betaal's question), Naani: "Ruko! ... comment mein likho!", then a **3-2-1
  countdown** of 2-3 s with the tune hushed and a tick each second.
- Then the answer from the source (a **SAHI JAWAB** card where it fits), the lesson as one spoken line with a
  **SEEKH** card, and a last spoken question where time allows.
- 7-12 places, no shot over 10 s, no place over 15 s, a picture change `frame_check.py` can see at least every 12 s,
  full-body motion, a living background, a light original tune. Every standing rule at the top of `ANIM_RUN.md`
  holds; `film_check.py` must end `OK`.
- Badge `<FORMAT> · <COLLECTION>` (e.g. "BIRBAL SE TEZ? · AKBAR-BIRBAL").
- End card: `EndText('NAYA CHALLENGE', 'KAL SHAAM 6 BAJE')` Mon-Thu, `EndText('LAMBI KAHANI', 'SHANIVAAR SHAAM 6 BAJE')` Fri.
- Casts, one reusable file per format, listed in `anim/cast/README.md`, reused unchanged: `anim/cast/akbar_birbal.py`
  (Akbar Alnilam, Birbal Iapetus, Chhote Lal Achird, Naani Gacrux; add new palace people there),
  `anim/cast/betaal.py` (Vikram, Betaal), `anim/cast/tenali.py` (Tenali). Our own looks, never a TV serial's.
- Voices via `scripts/get_voice.sh`, then `anim/tools/voice_prep.py`. Folder `anim/stories/challenge-<slug>/`,
  storyboard `storyboards/<date>-challenge-<slug>.json`. Stills (0.0, 0.5, 1.0, 2.0 s, one per place, the pause card,
  the lesson) before the full render; render and checks as `ANIM_RUN.md` section 3, with
  `python3 anim/tools/frame_check.py <video> 40 62` ending `OK`.

## 4. Post (live 6 PM): YouTube Short + Facebook Reel, never Instagram
- `scripts/publish_pages.sh` only once the 4 PM Instagram run has logged today's row (`topics/skits_used.csv`) or
  after 5:35 PM IST (README "Timing").
- YouTube (Metricool, brand `8158859`, 18:00 IST, type short, ENTERTAINMENT, madeForKids false,
  isAiGeneratedContent false). Title `<challenge question> 🧠 | <Story title> | <Format> #shorts`, **at most 95
  characters** (15 Dec: a 110-character title failed with "invalid or empty video title"). Description: the
  long-video line first (`python3 scripts/last_video.py long`), 2 lines, the challenge question, "Jawab video mein
  hai!", the lesson, the credit line, 4-6 hashtags incl. `#challenge #hindikahani #puzzle` and the format's tag
  (`#akbarbirbal` / `#vikrambetaal` / `#chorpakdo`). `firstCommentText` = the challenge question plus the long-video
  link. Check `getScheduledPosts` about 2 min after 18:00; fix and reschedule on an ERROR.
- Facebook (60 s or less, so a Reel): at 17:55-18:00 `posts/<date>-fb-challenge-<slug>.json` =
  `{"video_url": "<Pages .mp4>", "targets": ["facebook"], "fb_description": "<caption>"}` → `scripts/meta_post.sh`.
  Never post twice (on a timeout look at `status/` on the `meta` branch first). Windsor (`facebook_organic`,
  account `1473702775829521`, `create_reel`) only if Meta reports an error and the trial still works.
- Playlist `PLPXHj35rHj8c` "Gaon ki Kahaniyan 📖 Hindi Stories" (Windsor `youtube`, account `97814`) while the trial
  lasts; otherwise the report says to add it in YouTube Studio.
- Never post a silent, broken or unchecked video. Not ready by 7:30 PM: do not post; send the owner the video and
  the reason.
- An owner-approved `ready/<date>-challenge-*.json` is posted instead of making one (its fields and `log_row`).

## 5. Log and report
- `topics/challenge_used.csv` (header `date,slug,format,source,title,status,youtube_url,facebook_url`); commit the
  film folder, storyboard, `anim/cast/` changes, `topics/challenge_sources.md` and the log; push to `main`.
- Report (short Hinglish, phone): the MP4, length, YouTube and Facebook links (Meta API or Windsor), the "Related
  video" line, the format, source and title, the challenge question and answer, voices, audio checked by loudness
  only, playlist.
