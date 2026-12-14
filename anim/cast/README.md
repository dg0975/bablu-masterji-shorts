# Recurring casts (new engine, `anim/gn/toon.py`)

Each file here draws one recurring cast as reusable functions. Later runs **reuse them unchanged**, so the
characters look the same every day. Add a person only when a story needs one, and add them to the file and
to this table.

## `instagram.py`: the Instagram science-skit cast (made 14 Dec 2026)

`from cast import instagram as ig` (with `anim/` on `sys.path`, as every `film.py` has it), then
`ig.vicky(c, x, y, t=t, turn=..., **pose)` etc. Each function draws the person and the signature prop and
returns `Villager.draw`'s dict. `ig.VOICES` holds the storyboard cast entries, `ig.SCALE` the usual sizes.
First used in `anim/stories/skit-recap-2026` (series "VICKY KA VLOG").

| Who | Age | Look | Clothes (colours) | Signature prop / habit | Voice (Gemini) |
|---|---|---|---|---|---|
| **Masterji** (the science voice) | 50s | tall, long face, salt-and-pepper hair, round glasses, thick black moustache, small pot belly | bottle-green sweater `#2e6b4f` over a white shirt collar, brown trousers `#6b4a32` | long bamboo pointer (chhadi), raises it when the science comes; passes by "just in time" | Charon |
| **Vicky** | 19 | tall quiff, stubble, long face | yellow jacket `#f2b632` with a black collar, blue jeans `#3d5a8a` | selfie stick with his phone (red REC dot), always vlogging; "Guys!"; thinks he is a famous influencer | Sadachbia |
| **Tinku** | 10 | big head (`headsize=1.32`), round face, big eyes, drawn at s about 0.66 | red t-shirt `#e0412f`, grey school trousers, teal school-bag straps | a yo-yo that never stops; deadpan roasts, usually gets the last word | Autonoe |
| **Pammi Bua** | 40s | plump, round face, hair in a bun | magenta saree `#c2185b` / `#d81b60`, gold pallu `#f2b632` | round woven hand fan (pankhi) waved at every "tragedy"; "haaye haaye!" TV-serial drama | Pulcherrima |
| **Nanaji** | 70s | white hair and moustache, glasses, long face | cream kurta `#efe6cf`, white dhoti, brown shawl `#7a5236` | walking stick, or his little radio (`prop='radio'`); half-deaf at the funniest moment | Schedar |

Voice styles: start every beat's `style` with the person's `ig.VOICES[...]['style']`, then add the moment's
emotion. Gemini has no child voice: Tinku is Autonoe (bright) with "high, childlike voice" in the style.

Engine options added for this cast (defaults unchanged, older films draw the same): `Villager(headsize=...)`
(a child's bigger head) and `hair_style='quiff'`.

## `golu_aur_bhoot.py`: the YouTube "Golu aur Bhoot" cast

Made by the first comedy run in the new engine (COMEDY_RUN.md); add its table here when it exists.
