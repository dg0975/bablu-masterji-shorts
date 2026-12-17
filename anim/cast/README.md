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

## `animals.py`: animal characters for the Mon-Fri moral stories (made 14 Dec 2026)

`from cast import animals as an`, then `an.monkey(c, x, y, s, t=t, mood=..., mouth=m, ...)` and
`an.croc(c, x, y, s, t=t, mouth=m, lady=..., legs=..., look=...)`. Each faces right (`flip=True`: left), notes itself
for `film_check.py` like a person, and returns where its face, hands or back are. First used in
`anim/stories/moral-bandar-magarmachh` (Panchatantra, "Bandar aur Magarmachh"). Add new animals here as stories need them.

| Who | Look | Moods / extras | Voice (Gemini) |
|---|---|---|---|
| **Monkey** (Chintu, `monkey`) | brown fur `#8b5a33`, cream face and belly `#f2d3a4`, round ears, curly tail; s=1 sitting about 430 tall | happy, laugh, shock, sly, calm; arm (throw/point), wave, hold='jamun', jump, pose 'sit'/'stand' | Puck |
| **Crocodile** (Magru, `croc`) | green `#4f9a48`, pale belly, back scutes, eyes on top bumps, long toothy jaw; s=1 about 1100 long | happy, greedy, nervous (sweat drop), shock, dumb; mouth opens the jaw, swim, legs, gulp, look=-1 looks back | Algenib |
| **Crocodile's wife** (`croc(lady=True)`) | teal-green `#5fae8a`, long lashes, pink flower, bead necklace, pink lips | as above; greedy licks her lips | Laomedeia |
| Narrator (Naani, off screen) | | | Gacrux |

## `golu_aur_bhoot.py`: the YouTube "Golu aur Bhoot" cast (made 14 Dec 2026; series stopped the same night)

`from cast import golu_aur_bhoot as gb`, then `gb.golu(c, x, y, t=t, turn=..., pillow_hug=1.0, **pose)`,
`gb.dadi(..., prop='stick'|'lantern')`, `gb.gupta(..., torch=True, aim=0.1, on=1.0)` (returns `lens`/`beam` for
`gb.torch_beam`) and `gb.bhoot(c, x, y, t=t, turn=..., mouth=m, mood=..., cap=0..1)`. `gb.VOICES` holds the storyboard
cast entries, `gb.SCALE` the usual sizes. First used in `anim/stories/comedy-six-seven` (episode 1).

| Who | Look | Clothes (colours) | Signature prop / habit | Voice (Gemini) |
|---|---|---|---|---|
| **Golu** (10, darpok hero) | big round head (`headsize=1.34`), big eyes, short black hair, drawn at s about 0.68 | blue night suit `#4f86d9` / `#3c68b4` | hugs his pink pillow (takiya) when scared; answers fear with "six, seven!" | Zephyr |
| **Dadi** (70s, fearless) | white hair in a bun, round glasses, round face | white saree `#f3eee2`, purple shawl `#7d4fa6` | walking stick, or a hurricane lantern at night; afraid of nothing, bossy and caring | Gacrux |
| **Gupta ji** (50s, show-off neighbour) | stout (`belly=0.9`), long face, thick moustache, oiled hair | shiny maroon kurta `#8e1f3f`, cream trousers, gold chain | his big "imported" torch (gold band), which never works when it matters | Fenrir |
| **Bhoot** (the friendly ghost) | a white bedsheet ghost with two wavy blue stripes at the hem, rounded top, two little sheet-arms, big round eyes, rosy cheeks; floats with a soft shadow; moods `spooky`, `proud`, `shocked`, `meek`, `happy` | white sheet `#f7f8fb`, stripes `#3f74c4` | tries hard to be scary, is soft at heart; since episode 1 Dadi can put her maroon monkey cap and yellow muffler on him (`cap=1`) | Umbriel |

Voice styles: start every beat's `style` with the person's `gb.VOICES[...]['style']`, then add the moment. Bhoot is never
a pale Villager: always `gb.bhoot`. At night give him a pale blue glow (`toon.night(..., glows=[(face, 420, (0.35, 0.42, 0.6), 0.5)])`).

## `akbar_birbal.py`: the "Birbal se Tez?" cast (made 16 Dec 2026)

`from cast import akbar_birbal as ab`, then `ab.AKBAR.draw(...)` followed by `ab.royal(c, info, s, t)`, `ab.BIRBAL.draw(...)`,
`ab.CHHOTE.draw(...)`. `ab.VOICES` holds the storyboard cast entries, `ab.SCALE` the usual sizes. Our own looks, never a TV
serial's. First used in `anim/stories/moral-birbal-chhoti-lakeer` (Akbar-Birbal folk tale "Chhoti Lakeer").

| Who | Look | Clothes (colours) | Signature | Voice (Gemini) |
|---|---|---|---|---|
| **Akbar** | round face, thick moustache, small royal belly | gold turban `#f2b632` with a white plume and red jewel, maroon jama `#7a1f3d`, green sash `#2e6b4f`, pearls | sets the court a tricky challenge, big royal laugh | Alnilam |
| **Birbal** | long face, neat moustache | red turban `#d9534f`, white angrakha `#f4efe2`, mustard trousers `#d9b55a`, teal stole `#2a9d8f` | calm, smiling, solves it in one move | Iapetus |
| **Chhote Lal** (court clerk) | plump (`belly=0.85`), round glasses, big eyes | small white turban, green kurta `#5a9a48`, dhoti | over-eager, silly ideas (tries to blow the line away) | Achird |
| Narrator (Naani, off screen) | | | quiz-show energy for the "Aap kya karte?" pause | Gacrux |

## `betaal.py`: the "Betaal ka Sawaal" cast (made 17 Dec 2026)

`from cast import betaal as vb`, then `vb.vikram(c, x, y, s, t=t, turn=..., **pose)` (VIKRAM.draw plus his turban brooch)
and `vb.betaal(c, x, y, s, t=t, turn=0.6, mouth=m, mood='grin'|'sly'|'laugh'|'shock', rot=0|180)`; `vb.glow(c, x, y, s)`
before him at night. `(x, y)` for Betaal is his waist (he floats). `vb.VOICES` holds the storyboard cast entries, `vb.SCALE`
the usual sizes. The people inside each tale (kings, queens...) are new for every story and live in that film's `film.py`.
Our own looks, never a TV serial's. First used in `anim/stories/challenge-teen-raniyan` (Baital Pachisi, "Teen Naazuk Raniyaan").

| Who | Look | Clothes (colours) | Signature | Voice (Gemini) |
|---|---|---|---|---|
| **Vikram** (Raja Vikramaditya) | long face, black moustache, short beard (stubble) | saffron turban `#e8872a` with a gold-and-teal brooch and white plume, royal-blue angrakha `#1f4e8c`, gold stole `#e8b53a`, cream trousers | carries Betaal on his back through the night forest; answers calmly and wisely | Orus |
| **Betaal** (the spirit) | a figure of his own, never a Villager: no legs, a wispy tail, thin bony body, big head with pointy ears, a flame of wild white hair, big yellow eyes, hooked nose, toothy grin; floats and bobs; can hang upside down (`rot=180`) | pale green skin `#a9cdb4`, ragged purple wrap `#6a3f8f`; a soft pale-green glow at night | tells the tale, asks the riddle, and flies back to his banyan tree when Vikram speaks | Algenib (raspy, cackling, friendly-spooky) |
| Narrator (Naani, off screen) | | | quiz-show energy for the pause | Gacrux |
