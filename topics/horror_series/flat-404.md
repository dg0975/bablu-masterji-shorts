# Flat 404 ki mehmaan (3 parts, from 2026-12-09)

Idea: `watchman-register` from topics/horror_ideas.md. Setting: a small housing society at night
(building/society, new after hostel, home and flat stories). Flat cartoon look (anim/gn/toon.py).

## People (new look for this story)
- **Bhola**: the new night watchman, young and thin, long face, khaki uniform shirt and pants, a blue
  guard cap, thin moustache, a torch and a lathi. Voice Gemini `Alnilam`.
- **Kaka (Ramesh Kaka)**: the old day watchman, heard on the phone in Part 1, seen in Part 2: stout, white
  stubble, glasses, a woollen monkey cap and a brown shawl. Voice Gemini `Enceladus`.
- **Woh (the visitor)**: a tall woman wrapped head to foot in a grey shawl, face always in shadow, only the
  chin and a thin hand show; she never walks with steps, she drifts. Drawn as her own figure (not a
  Villager). Voice Gemini `Sulafat`, ghost fx.
- Narrator Gemini `Algieba`.

## Places
- **The gate**: iron society gate, a small guard booth with a flickering tube light, a desk with the thick
  visitor register, a plastic chair, a wall with the board "SHANTI VIHAR", a neem tree whose leaves sway,
  fog on the street.
- **The courtyard / building front**: a 3-storey block (flats 101-304) seen from the gate, a dark staircase
  window on each floor, a water tank on the roof. In the scare a fourth row of windows is there that is not
  there in daylight.

## Part 1 (setup, first impossible event)
Shanti Vihar has only three floors, yet every night someone goes to flat 404. Bhola, alone on his first
night, yawns at 2 AM. The tube light flickers, a figure in a grey shawl is at the gate: "404, I have to go
up." She writes no name, only "Flat 404", and drifts into the dark building. Bhola phones Kaka; Kaka, wide
awake: there is no fourth floor in this building. Bhola looks up: above the third floor a fourth row of
windows, one lit, the woman in it. The tube light dies, silence, a whisper at his ear: "Bhola, you come up
too." **Cliffhanger:** her shadowed face right next to his.

## Part 2 (it gets worse, a clue)
Recap. Morning: the building has three floors, but the register has the 404 entry every night for 20
years, each written by a different watchman. Kaka comes and admits: the watchman before him, Shankar,
followed her up one night and was never seen again; his last entry was "Shankar, Flat 404". Next night Bhola
takes the stairs with his torch; above floor 3 the stairs keep going; a door numbered 404, a register-desk
inside like his gate booth. **Cliffhanger:** the door opens by itself and inside sits Shankar's empty chair,
the register open, a fresh line being written by itself: "Bhola".

## Part 3 (truth and twist)
Recap. Bhola runs down; the stairs end at the gate. Kaka finds him at dawn asleep at the desk. The woman was
a resident whose flat (404) was never built: the builder sold it twice and she waited at the gate for years;
she still comes for her home and takes a watchman to keep her gate. Bhola laughs it off and keeps the job.
**Loop:** a new watchman joins a month later; at 2 AM a man in a khaki uniform and a blue cap walks to the
gate and says "404, mujhe upar jaana hai" - it is Bhola.

## Made
- Part 1 (9 Dec): `anim/stories/flat-404-p1`.
- Part 2 (10 Dec): `anim/stories/flat-404-p2`, 61.8 s. New places: the building and the gate by day, the booth
  close-ups by day, the stairwell (`stairwell()`; also as Kaka's sepia memory), the stairs going on above floor 3,
  the dead corridor with door 404 (`door404()`), the room behind it (`room404()`: Shankar's rocking chair, his black
  cap, a 2006 calendar). Kaka is now on screen: `KAKA` (stout, white hair and moustache, glasses, brown shawl, grey
  sweater). Shankar in the memory: `SHANKAR` (black moustache, grey uniform, black cap). Voices: narrator Algieba,
  Bhola Alnilam, Kaka Enceladus, her Sulafat (whisper); lines sped up 8% (her line 15%) to fit 62 s.
  Ends on the register writing "Bhola" by itself, her whisper "Ab tumhari baari, Bhola", her face.
- Part 3 (11 Dec, last part): `anim/stories/flat-404-p3`, 61.1 s. Recap at the open door of 404 (her inside); Bhola
  runs down the endless stairs and bursts out at his own gate; at dawn (new: `gate_set(dawn=True)`) Kaka wakes him;
  Kaka tells the truth over two sepia memories (new: the half-built block with the builder's board "FLAT 101 - 404",
  `site()`; she waiting at the gate while days and rains pass); the caps on the booth wall (new: `caps_wall()`,
  Shankar's cap and an empty hook labelled BHOLA); Bhola laughs it off by day; a month later (new: `calendar()`,
  `clock()` at 2:00) a new watchman, `NEWG` (stout, bushy moustache, navy sweater, red muffler); out of the fog
  (new: `street_fog()`, seen through the bars) a dark shape in Bhola's cap walks to the gate; his pale face
  (`bhola_ghost()`, a figure of its own): "404, mujhe upar jaana hai." End card NAYI KAHANI / SOMVAAR SHAAM 6 BAJE.
  Voices: narrator Algieba, Bhola Alnilam (his last line hollow, `ghost_voice`), Kaka Enceladus; lines 1-11 sped up 9%.
