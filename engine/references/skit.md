# Skits ("Masterji ki Class" comedy + science punchline)

A skit is a storyboard with `"kind": "skit"`. It reuses the voice, timing, music and render code of
`make_short.py`, but draws full-screen sets with several characters (`assets/skit.html`).
Status: **scheduled daily** (the channel's only post since 21 Nov 2026), run starts 18:21 IST (posts about 6:30-7:00 PM), following
`SKIT_RUN.md`; first run (Thu 19 Nov 2026) posts the approved demo. Voices chosen by the owner: Google Gemini (free key `GEMINI_API_KEY`, backup key `GEMINI_API_KEY_2` used automatically when the first fails or hits its quota, model gemini-3.8-flash-tts with
fallbacks) for Golu `Zephyr` (pitched to a kid), Bunty `Erinome`, Mummy `Kore`, Papa `Algenib`, each with an acting `style`; Masterji = Gemini `Charon` in skits (the explainers keep his Sarvam channel voice). Per beat: `"style"` (emotion of that line) and optional inline tags in `say`:
`<laugh>`, `<sigh>`, `<gasp>`, `<short pause>` (hidden in subtitles). A cast member with
`"engine":"gemini","gvoice":"<voice>"` uses Gemini; otherwise Sarvam `voice`/`pace`.

Look and motion (20 Nov 2026 upgrade): shaded "2.5D" characters (skin/cloth gradients, eyes with
iris, catchlights and real blinks, tapered brows, soft drop shadows), softly blurred sets for depth,
warm light + vignette, listeners look at whoever talks, audio lip-sync (`voice_fx.visemes` ->
`TL.visO/visS` -> `lipMouth()` in player.html, also used by Masterji in explainers), auto camera
(`"autocam": false` turns it off), voice polish in `voice_fx.polish` (pause squeeze, comedy tempo,
kid pitch via rubberband, EQ/compressor, loudness match). Render takes ~3.5 min for a 30 s skit.

Opening (required since 22 Nov 2026): top-level `"hook"` = 3-7 word Hinglish line with one
`*highlighted*` word, drawn big from frame 1 until just after the first line (`"hook_until"` seconds
to override; `"hook_top"` = its top edge in px, default 300, e.g. 120 to keep a window or sky
visible below it), while the series badge waits; shot 0 has no `enter` and starts with a spoken line,
which lands on frame 1. `"series"` = "<SERIES> · PART N" (see SKIT_RUN.md 2c). Skits 20-25 s (since 28 Nov 2026),
`outro` 0.7, rendered with `--min 18 --max 27`.
Props: scene `"props":[{"kind":"matka|bottle|glass|chai|spoon|straw|balloon|balloonsmall|radio|radio_off","x":..,"y":..,"scale":..}]` (world
coords; floor is y 1400) and a held `"item"` per cast member or per beat (`"item":{"golu":"glass"}`).
Joke rules: `SKIT_RUN.md` section 2a (three laughs, punch word last, callback ending,
character-driven, specific desi detail, reaction after every punch).

Shape that works: 20-25 s, 3-4 shots, one relatable desi situation (home or class), a wrong idea
from Golu, Mummy/Papa reaction, Masterji explains in 2 short lines, Golu's punchline, ending card
with the checked science fact and a comment question. Same rules as the explainers: fact-checked,
original jokes, family-friendly, no real people or brands, varied from earlier skits.

## Top level
```json
{"kind":"skit","series":"MASTERJI KI CLASS","title":"Golu ka garmi wala jugaad","handle":"@bablu.masterji",
 "post_title":"...","tts":"sarvam","lead":0.15,"gap":0.2,"outro":1.4,
 "music_style":"funky","music":0.16,"duck":0.65,
 "cast":{"golu":{"name":"Golu","voice":"kunal_hi_kids","pace":1.4},
         "mummy":{"name":"Mummy","voice":"roopa_hi_conversational"},
         "papa":{"name":"Papa","voice":"ashok_hi_character","pace":1.5},
         "masterji":{"name":"Masterji"}},
 "scenes":[ ...shots... ]}
```
`cast.<id>.voice` / `pace` = Sarvam speaker and speed for that character (Masterji uses the
channel voice). A beat may override with `"voice"`. Render with
`make_short.py <skit>.json --out work --tts sarvam --voice-dir work/voice --min 15 --max 40`.

## Shots (`scenes`)
```json
{"set":"kitchen","board":"(classroom only: chalkboard text)","scale":0.78,
 "cam":{"zoom":1.7,"on":"mummy","push":0.05},
 "cast":[{"id":"golu","x":220,"pose":"sly","enter":"left"},{"id":"mummy","x":540},{"id":"papa","x":860}],
 "card":{"kicker":"Science ka sach","text":"...","foot":"comment question"},
 "beats":[ ... ]}
```
- `set`: `classroom`, `livingroom`, `kitchen`, `train`, `tapri`, `terrace`, `bedroom`, `park`, `market` (`"night":true` on the shot
  for a night window). Characters: `masterji`, `golu`, `mummy`, `papa`, `dadi` (stick, glasses), `pinky`
  (phone), `bunty` (glasses, books), `aunty` (Sharma Aunty, big bindi), `dadaji` (white hair, shawl),
  `chutki` (small girl, pigtails, frock), `gupta` (Gupta Uncle: cap, gold chain, checked shirt),
  `raju` (Raju Bhaiya: hoodie, headphones, stubble).
- `x` = centre on the 1080-wide frame; 3 people: x 220/540/860 with shot `"scale":0.78`; 2 people: `0.9`.
- `enter`: `left`, `right`, `pop`, `drop`. `flip:true` mirrors a character.
- `cam.on` = character id (close-up on the face) or `[x,y]`; `zoom` 1-2; `push` slow zoom-in.
- `card` shows the end card (use on the last shot).

## Beats
```json
{"who":"golu","say":"Devanagari line","caption":"optional subtitle text",
 "act":{"golu":"happy","papa":"facepalm"},"hop":["golu"],"shake":true,
 "fx":{"kind":"bulb","on":"masterji"},"sfx":"ding","cam":{"zoom":1.5,"on":"masterji"}}
```
- A beat without `say` needs `"hold": seconds` (reaction or dance moments).
- Full-body dance (7 Dec 2026, owner: "poora body naache, sirf kuch parts nahi"): pose `dance` runs a
  choreography of 4 moves that change every 4 beats (step-touch with arm pumps, hands-up wave,
  bhangra side-knee lifts, disco point with hand on hip): hips shift, knees bend and lift, feet tap,
  arms swing, body bounces and leans. A silent dance beat may hold up to 4 s (`"hold": 2.5`, with
  `"act":{"golu":"dance"}`); other silent holds are still capped at 0.75 s. Give the dancer a
  close-up (`"cam":{"zoom":1.35,"on":"golu"}`) so the moves read.
- Full-body acting for every pose (7 Dec 2026): hips, knees and feet move with the pose (scared =
  knees knock + crouch + shiver, sneak = deep crouch, shock = feet jump apart, angry = wide stance,
  think = weight on one leg, laugh = knees bounce, sad = knees give, idle/talk = weight shift).
  Automatic (`poseRig` in assets/skit.html); fades out while walking or dancing.
- Poses: idle, talk, shock, happy, laugh, angry (Mummy's belan), sad, point, think, sly, dance,
  hand (raise hand), facepalm, hold (Papa's newspaper), wave. Masterji also uses his own poses.
- `explain`: animated science board at the top of the screen, `{"kind":"evaporation","title":"Matka thanda kyun?","labels":["..."]}`.
  Kinds: molecules, evaporation, heat, pressure, sound, light (`mode` refract), gravity (`mode` air),
  earth (`mode` orbit), circuit, magnet, watercycle, steps (`steps`: 2-4 lines), bars (`bars`: [[label, n]], `unit`).
  It stays until a beat sets `"explain": false` or the shot ends; the camera goes wide while it is up.
- `fx`: bulb (idea), sweat, question, stars, anger, hearts, pop (`"text":"DHADAAM!"`), lines (speed lines).
- `sfx` (made in code): boing, ding, whoosh, drum (ba-dum-tss), pop, crash, bell (school bell),
  slide (slide whistle), scratch. List form: `[{"s":"boing","at":0.3,"gain":0.8}]`.
- Voices are trimmed of long silences automatically; slow voices can be sped up with `pace`.

## Turning (2D cast, 360°)
Code-drawn characters turn in depth: features ride the head sphere, the back view shows hair, bag,
ponytail or bun, and the near/far arm swap sides. Beat fields: `"turn":{"<id>":deg}` holds a
turn from that beat (+ turns toward screen-right; 90 profile, 180 back, 0 front);
`"spin":["<id>"]` does one full 360° in 0.75 s. Listeners auto-face the speaker (eased 0.35 s);
storyboard `"autoturn": false` disables it. Puppet (3D cutout) characters are opt-in with
`"puppets": true` and do not turn.

## Comedy moves
Beat fields: `"punch":"<id>"` crash zoom on a face (snaps in 0.16 s, small shake; `"punch_at"` seconds
into the beat), `"fall":["<id>"]` falls over toward the middle of the frame with a dust puff and gets
up on the next beat (camera goes wide), `"tremble":["<id>"]` shakes in anger or fear, `"hop"` has
squash and stretch, `"cut": true` skips the camera glide into that beat. New sfx: `boom`, `thud`.

## Object stickers
Beat field `"show"`: an icon name, `{"icon","label","on","side","at"}`, or a list of them. Default is the white sticker card (owner's choice). Other options:
`where` = `hand` (held as a prop), `floor` (pops onto the floor between characters with a shadow) or
`float` (beside the head); these are used only when asked. Explain `steps` take `"icon:Text"` or `[icon, text]` to draw the icon above the step.
Icon names live in `ICONS` in assets/skit.html; make_short validates them.


## Smooth motion (automatic, 28 Nov 2026)
Owner feedback: characters must move smoothly, never like puppets. The rig does this by itself:
- Arms blend by joint angle (bones keep their length) and swing outward, never through the body;
  the forearm trails the upper arm and settles with a tiny overshoot (follow-through). Arms are
  drawn as soft curves through the elbow.
- Poses, turns and camera glides use smootherstep easing (about 0.5 s); eyes, brows and mouths
  blend between expressions instead of snapping.
- Each pose has body language (shock: lift and lean back; sad: slump; angry: lean in; laugh: shake),
  the upper body bends at the hips while the feet stay planted, idle weight shift and breathing,
  the head lags the body slightly, calm talk gestures, and walk-ins bounce instead of sliding.
Nothing to set in the storyboard. Still keep `hold` 0.5-0.75 and do not chain more than one big
pose change per beat.

## Living, informative backgrounds (automatic, 28 Nov 2026)
Every set gets an extra layer (`SETX` in assets/skit.html):
- **Info display** in the set (classroom chalkboard when `board` is empty, living-room TV, kitchen
  fridge note, train poster, tapri menu board, terrace poster, bedroom poster, park notice board,
  market LED ticker). It shows **SAWAAL** + the explain board's `title` until Masterji's explain beat,
  then flips to **JAWAB** + the last explain step (its icon and text). Override with top-level
  `"bg_info": {"q":"Chaand saath kyun chale?","a":"Chaand bahut door hai","icon":"moon"}` or just
  `"bgfact": "<short answer, under 30 characters>"`. Keep both short Hinglish.
- **Light**: soft sunlight beams with sparkling dust from the window or sun (off at night), a light
  wash that drifts slowly, darker floor edges.
- **Depth**: the set moves a little less than the cast when the camera glides (parallax) and drifts
  gently, so the frame is never still. Outdoor sets (tapri, park, market) have people strolling far
  behind the cast.
Switch off with `"bg_extras": false` or `"parallax": false` (not normally needed).

## Painted backgrounds and painted look (28 Nov 2026)
- Put a painted background at `engine/assets/bg/<set>.jpg` (or `<set>_day.jpg` / `<set>_night.jpg`,
  e.g. `train_night.jpg`), 9:16, no people or text. It replaces the drawn set automatically for every
  skit using that set (`"painted_bg": false` keeps the drawn one). Optional `<name>.json` beside it:
  `{"info":{"kind":"tv|chalk|poster|note|led","x":..,"y":..,"w":..,"h":..},"beams":[{"x":..,"y":..,"w":240,"ang":25}],
  "walkers":[{"y":1000,"scale":.7,"dir":1}],"lamps":true,"light":[x,y]}` in 1080x1920 frame coordinates,
  placing the info display on a blank board/screen/poster in the painting, light beams from its
  windows and background walkers. Parallax and the light wash still apply.
- The cast gets a painted finish (soft light from the upper left, cel shadow on clothes, rim light,
  finer warm outlines, faint grain) so it sits in painted sets; `"paint": false` turns it off.
- Prompts used to make the backgrounds: `art/requests.json` (the `art` workflow can paint them when
  the Gemini key has image quota; otherwise make them in the Gemini app and add them by hand).

## Horror skits (`"theme":"horror"`, 3 Dec 2026)
The daily format since 3 Dec 2026 (see the repo's `HORROR_RUN.md`; references
`storyboards/2026-12-03-horror-*-v2.json`). A horror skit is a normal skit storyboard plus:
- Top level `"theme":"horror"`: dark blue grade, strong vignette, candle flicker, no comedy pace
  (gaps/lead from the storyboard, holds may exceed 0.75 s, the first beat may be a silent hold for a
  teaser), `"max_pause":0.3`, `"music_style":"horror"` (original dark drone) and horror sfx
  `sting heartbeat whisper creak knock steps thunder wind drip`.
- `"endnote"`: big card in the last `endnote_secs` (default 2.4 s), `*word*` red, `\n` new line,
  e.g. `"PART 2\n*KAL 4 PM* 👻"`; give `"outro"` about 2.2.
- Beat `"flash": <s>`: lightning flash that many seconds into the beat (never at 0 on frame 1).
- Shot `"bgjs"`: JS function body `(t,lt,j,bt)` returning SVG markup for the 1080x1920 set (replaces
  `set`; floor line y 1400); `"fgjs"` the same for a layer in front of the cast (fog, writing).
- Cast `"ghost":true` (pale, glowing, see-through, floating, with a glitch jitter; `"alpha"` sets the
  see-through amount), `"hidden":true` + beat `"appear":["id"]` / `"vanish":["id"]` (fade over 0.6 s
  from `"fade_at"` seconds into the beat).
- Scene prop `radio` (7 Dec 2026): an old valve radio on a small wooden side table, playing (dial glows,
  needle drifts, sound rings, tiny shake); `radio_off` = the same radio dead. Floor point x/y, scale about 0.8.
- Beat `"move":{"id":{"x","y","scale","dur","at","run"}}`: walks there during the beat with a real walk cycle (5 Dec 2026: legs stride and lift, arms swing, the body turns the way it walks, a back view when walking away into the distance; `"at"` = start seconds into the beat, `"run":true` = faster steps). A beat `"turn"` for that id overrides the facing (backing away). `"enter":"left|right"` walks in the same way. Listeners and effects follow the walking position.
- Cartoon acting (5 Dec 2026, owner: "Tom and Jerry jaisa 2D"): `"tiptoe":true` in a move = sneaking walk (high slow steps, crouched; use pose `sneak`); beat `"take":["id"]` (+`"take_at"` s) = classic fear take: squash down, shoot up stretched, hang, drop, squash on landing (use pose `scared`: hands at the chin, huge eyes, tiny pupils); every step squashes and stretches; the ponytail swings with steps and jumps.
- Storyboard cast entries may be `"offscreen":true` (narrator, a voice on the phone): they speak
  without being in the shot. `"rate":1` stops the comedy speed-up; `"fx":"ghost"` gives an echoing
  hollow voice; `"pitch":0.01` turns off the kid pitch shift.
- Subtitles highlight the spoken word in red (word by word).
- Short horror music cues (6 Dec 2026), beat `sfx`: `hit riser strings musicbox choir chime ticktock
  phonering buzz static breath`; beat `"hush": true|<seconds>` (+ `"hush_at"`) silences the music bed
  for that stretch (fades out 0.15 s, back in 0.6 s).

## Looks (7 Dec 2026, samples for the owner)
Top-level `"look"` changes the whole style (cast, set and subtitles); leave it out for the normal look.
- `"silhouette"`: the cast as black shadows with glowing eyes and a blue rim light, a moonlit
  backlight behind them, the set tinted blue. Note: anything near white (Amma's white saree) also
  turns into a glowing shape, so pick dark-clothed cast or accept it.
- `"comic"`: bold black outline with an offset shadow round each character, punchier colours, a
  halftone dot screen, Kalam comic lettering: speech bubbles for people on screen, yellow caption
  boxes for the narrator and off-screen voices; use `fx` `pop` with `text` for sound words
  ("KHAT! KHAT!", `"at":[x,y]` well inside the frame).
- `"papercut"`: paper cut-out cast (white paper border, cast shadow, paper grain, a little wobble),
  stop-motion timing (10 poses a second), paper subtitles; pair with a paper diorama `bgjs` set
  (flat paper layers with `feDropShadow`, see the sample in the session notes). Renders about 3x slower.
