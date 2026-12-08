# ANIM_RUN.md: daily "Raat ki Kahani" in the code-drawn 2D style

Source of truth for the daily horror post from 9 Dec 2026. The owner approved this look on 8 Dec 2026
("Raat 3 baje ki ghanti" v3, posted 8 Dec): painted graphic-novel scenes drawn entirely by code in
`anim/` (no AI images, nothing paid), characters acting with full-body cartoon motion, Gemini voices from
the repo's voice workflow, word-by-word red subtitles, code-made horror sound. The old
`engine/make_short.py` render is no longer used for the daily post. HORROR_RUN.md still holds the
story rules (no gore, no child in danger, "halka spooky"), voice table, captions and posting details;
where it talks about storyboards, sets, poses or `make_short.py`, this file replaces it.

## Owner decisions (8 Dec 2026)
- **Series:** every story runs as a series, one part a day, until the story is complete (normally 3
  parts; 2-4 if the story needs it). Each part ends on a cliffhanger. The radio-farmaish story is
  dropped after Part 1: start a new story on 9 Dec.
- **Post time:** live around 4:00 PM IST on Instagram, YouTube and Facebook.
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
- Everything free. Never ask for, print or handle API keys.

## 0. Today's job
1. `ready/<today>-*.json` (owner-approved video) and the "already posted today" check work exactly
   as HORROR_RUN.md section 0.
2. Find the running story: the newest `topics/horror_series/<slug>.md` whose parts are not all in
   `topics/horror_used.csv` (ignore radio-farmaish). Today's part = next part number. If none is
   running, write a new story plan in `topics/horror_series/<slug>.md` (title, cast with names and
   voices, places, one paragraph per part with its cliffhanger, the twist in the last part), commit it,
   and make Part 1. Prefer stories the existing cast and sets can carry (a young man like Rohan, the
   old woman in the white saree, living room, building hallway with a door and peephole, bedroom,
   watchman cabin with CCTV); new characters and places are fine, but draw each with the same parts,
   colours and ink so they belong in the same world, and reuse them in the later parts.

## 1. Script and voices
- 9-12 short Hindi lines (Devanagari), 40-48 s of speech, leaving 8-12 s for silent acting, scares and
  the end card (total 55-62 s). Narrator Gemini `Algieba` (off-screen) plus 1-2 character voices from
  the HORROR_RUN.md table, each line with a `style`. Parts 2+ open with a one-line narrator recap.
- Voice storyboard: copy `storyboards/2026-12-08-horror-trial-raat-3-baje.json`, keep its structure,
  replace the beats' lines, voices and styles (only the lines, cast voices and styles are used now), save
  as `storyboards/<date>-horror-<slug>-p<N>.json`, commit and push to `main` (that starts the voice
  job), then:
  ```
  bash scripts/get_voice.sh storyboards/<file>.json work/voice_raw
  python3 anim/tools/voice_prep.py storyboards/<file>.json work/voice_raw anim/stories/<slug>-p<N>/voice
  ```
  `voice/lines.json` then lists L1, L2 ... with durations and word timings for the subtitles.

## 2. Pictures and motion (the main work)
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

## 2b. One-off short story (when the owner asks for one, e.g. "30 second ki kahani")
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

## 2c. Flat cartoon look (sample, 9 Dec 2026)
The owner showed a bright flat-colour village cartoon ("Hindi kahani" style) and asked for the same kind of
graphics, animation and movement. `anim/gn/toon.py` + `anim/stories/tapakti-chhat` (28.6 s) is the sample:
- `toon.Canvas` draws solid colours with clean outlines (no watercolour, no light map), `toon.Villager` is a
  front-view villager (kurta, dhoti, turban, moustache, scarf) posed by arm angles, lean, head tilt, brows,
  smile, blink, mouth, walking `step`; `toon.village_outside`, `toon.room_inside`, `toon.rain`, `toon.bolt`,
  `toon.umbrella` are the sets and weather. Original characters and stories only: never copy another
  channel's characters, artwork or story.
- Acting is `rigs.track` keys per character plus `alive()` (breathing, sway, blinks); mouths follow the voice
  (`toon.talk_curve`); shots cut between a wide view and close-ups of whoever speaks (`camera()`).
- `film.py plan | stills | video` draws straight into the video (about 0.2 s a frame, the whole film in
  about 3 minutes, nothing cached). Voices come from the same voice job; non-horror storyboards get the quick
  "sketch pace" automatically. Sounds: `sfx.rain`, `sfx.thunder`, `sfx.plop`.
- Horror in this look: `anim/stories/raat-ka-mehmaan` (29 s). Draw the scene in its normal colours, then
  `toon.night(img, k, glows=[...])` makes it night (cool tint, dark edges, warm light put back at the lantern
  or a lit window; a lantern that has gone out = `room_inside(lit=False)` and no glow). A ghost is an ordinary
  Villager with `hollow=1` (black eyes) who stands almost still. Other looks a Villager can have:
  `lower_kind='saree' | 'pants'`, `hair_style='bun'`, `glasses`, `straps` (backpack).
- Owner feedback on that film (9 Dec): "same background, same character" and "bilkul darawna nahi". So for
  every new story in this look:
  - Build a new place. Do not reuse the hut / room sets of an earlier film.
  - Make the people look different in shape, not only in clothes: `Villager(face='long', eye=0.7,
    stubble=True, collar=...)`, a different view (`toon.back_view`, the walker seen from behind with a torch),
    and a ghost that is not a Villager at all (`toon.ghost`, a tall figure in white with hair over the face;
    `toon.ghost_face` for the close-up).
  - Scare with staging, not with a cute character in blue light: keep most of the frame dark, show the
    figure only in lightning flashes and nearer each time, kill the light source, cut the sound to silence
    before the scare, then one sudden close face with a hit. HORROR_RUN.md content rules still apply
    (no blood, gore, violence or death on screen).
  - Example: `anim/stories/sunsaan-sadak` (30.4 s). `toon.Road` is a night road in perspective
    (`Road.pt(x, y, z)` gives the screen point, banyan and street lamp are optional), `sfx.crickets` and
    `sfx.anklet` are its sounds. Quiet shots must still move (slow camera creep, breathing, a shaking torch).
- This look is a sample, not the daily post: the daily horror series keeps the look described above until
  the owner says otherwise.

## 3. Render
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

## 4. Post (about 4 PM IST)
Exactly as HORROR_RUN.md section 4: `scripts/publish_pages.sh`, Instagram (Windsor `create_video_post`
+ first comment), YouTube Short (Metricool brand 8158859, `ENTERTAINMENT`, `madeForKids` false,
`isAiGeneratedContent` false), Facebook Reel (Windsor `create_reel`). Title, caption and tags as
HORROR_RUN.md says, with "Raat ki Kahani, Part N" and the part in the title ("... 😱 Part 1 | Hindi
Horror Story #shorts"). End card: Parts before the last say `PART N+1` / `KAL SHAAM 4 BAJE`; the last
part says `NAYI KAHANI` / `KAL SHAAM 4 BAJE`.
- Ready before 15:55 IST: schedule the YouTube post for 16:00 with Metricool and post Instagram and
  Facebook at 15:58-16:02.
- Not ready by 17:30 IST, or a check fails: do not post; send the owner the video (if any) and the
  reason.

## 5. Log, commit, report
- `topics/horror_used.csv`: `date,slug,idea,status,instagram_media_id,youtube_url,series_part`
  (`series_part` = `<slug> N/<parts>`).
- Commit the part folder (code, `voice/lines.json`; frames, WAVs and MP4s are ignored by
  `anim/.gitignore`), the storyboard and the log; push to `main`.
- Report to the owner in short Hinglish (SendUserMessage + SendUserFile): the MP4 and length, live
  links, story title and part (N/total), what happens and the cliffhanger, the voices used, and the
  channel performance lines from DAILY_RUN.md step 5.
