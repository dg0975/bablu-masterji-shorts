# Hostel ka missed call (story slug `missed-call-amma`), 3 parts, 4-6 Dec 2026

Setting: girls' hostel, room 214, nights (setting group: hostel + phone horror).
Original story; halka spooky: calls, knocks, a double at the door, no gore, nobody hurt on screen.

## Cast mapping (keep in every part)
- Neha (lead, college girl, room 214) = `pinky`, Gemini `Sulafat`, young scared whisper, `rate` 1.
- "Phone" voice = Neha's own voice from the phone: offscreen cast `phone`, Gemini `Sulafat`, `fx` ghost.
- "Darwaze ke bahar se" = the same voice from outside the door: offscreen cast `bahar`, Sulafat, `fx` ghost.
- The double at the door (looks exactly like Neha) = `pinky` with `"ghost":true,"alpha":.8`.
  The engine draws one `pinky` per shot, so real Neha and the double never share a shot: cut between them
  (room shot / corridor or peephole shot).
- Amma (old hostel warden, Parts 2-3) = `dadi`, Gemini `Gacrux`.
- Narrator: off screen, Gemini `Algieba`, third person ("नेहा ..."), trial narrator style.

## Sets (bgjs in `storyboards/2026-12-04-horror-missed-call-amma-p1.json`)
- ROOM: hostel room 214: barred window with moon and swaying curtain (left), red digital wall clock "2:14"
  (centre top), bed, wooden door "214" on the right with a light strip under it (feet shadows when someone
  stands outside; the door shakes on knocks), flickering tube light.
- PHONE: dark room with a big phone screen insert on the right (incoming / missed / calling / connected).
- CORR: hostel corridor in perspective, doors 211-216, flickering tube light, door 214 in front;
  `fgjs` peephole mask (round view) for "she looked through the peephole".
- Part 2 adds Amma's warden room (old register, landline phone, key board).

## Part 1/3 (4 Dec): setup and the first impossible event
- Hook: "Apne hi *number* se call?!"
- Shots: teaser (the double at door 214, knocking) · room: 2:14 call from her own number, she is alone ·
  phone insert: "Neha (Me)" calling, she picks up, it cuts, missed call · room: the next nights the same,
  she decides to call back · phone insert: someone picks up, her own voice: "दरवाज़ा मत खोलना" · room: knock
  knock knock, her own voice outside: "दरवाज़ा खोलो ना, मैं हूँ" · peephole: Neha herself stands outside.
- Scariest image (teaser): the pale double standing at door 214.
- Ending (cliffhanger): through the peephole, Neha sees herself outside. Endnote "PART 2 / KAL 6:30 PM".

## Part 2/3 (5 Dec): it gets worse, a normal person reveals a clue
- Hook: "Darwaze ke bahar *main*?!"
- Recap: "पिछली बार, नेहा को रात दो बजकर चौदह मिनट पर अपने ही नंबर से कॉल आया था, और दरवाज़े के बाहर वो ख़ुद खड़ी थी।"
- Shots: Neha does not open; the knocking stops at 2:15, the feet shadows under the door walk away ·
  morning, she tells warden Amma; Amma goes quiet: "दो सौ चौदह? बीस साल पहले उस कमरे में काव्या (Kavya) रहती थी।
  उसे भी अपने ही नंबर से कॉल आते थे।" · Amma's old register: Kavya's phone number is the same as Neha's
  (old numbers get given out again) · "एक रात उसने दरवाज़ा खोल दिया। सुबह कमरा खाली था, बस उसका फ़ोन बज रहा था।" ·
  that night Neha switches her phone off and sleeps in Amma's room; at 2:14 Amma's landline rings, Amma
  says "नेहा, तेरे लिए है"; her own voice: "तुम कमरे से बाहर क्यों आईं? अब दरवाज़ा खुला है।"
- Scariest image (teaser): door 214 standing open in the dark corridor, the double inside, waving.
- Ending: corridor, door 214 open by itself, the double waves from inside. Endnote "PART 3 (LAST)".

## Part 3/3 (6 Dec): the truth and the twist, a chilling loop
- Hook: "Ab *number* badal diya, phir?"
- Recap: one line (own-number calls, the double at the door, Kavya had the same number).
- Shots: Neha and Amma at the open door with a torch; the room is empty, her switched-off phone rings on the
  bed, the screen says "Kavya" · she answers; the voice (her own) tells the truth: "मैं काव्या हूँ। जो दरवाज़े
  पर आता है, वो उसी की शक्ल ले लेता है जो अंदर है। मैं बस सबको रोकती हूँ।" · Neha gets a new SIM and leaves
  the hostel · a month later, new flat, 2:14: the phone rings, the caller is her NEW number · a knock on the
  new door; through the peephole, herself again.
- Loop line: "कहानी उस कमरे में नहीं थी, उस नंबर में भी नहीं। वो नेहा के साथ चल रही थी।" No moral.
- Scariest image (teaser): the double at the new flat's door. Endnote "NAYI KAHANI / KAL 6:30 PM".
- Part 3 first comment: "Agli kahani kis par ho? A) Shaadi ki photo B) Last bus C) School ki ghanti 👇"

## Part 3 look (owner, 5 Dec 2026: "3rd part esa hi dalna" = like the remade Part 2 v2)
Follow `storyboards/2026-12-05-horror-missed-call-amma-p2-v2.json` and HORROR_RUN.md "Owner feedback 5 Dec":
- Painted sets: `hostel_room` (night) for the open room / phone ringing on the bed / Neha packing and
  walking out; `warden_room` (night) if Amma's room appears; the new flat = painted `livingroom` or
  `bedroom` with `"night":true`. Drawn corridor/peephole (`bgjs` from Part 2) for at most 2 shots.
- Movement every shot: Neha and Amma walk in through the door with the torch (`enter`), Neha walks to
  the bed and picks up the phone, Neha walks out with her bag (`move` off screen), at the new flat she
  walks to the door, the double walks toward the camera at the end.
- Mostly dialogue (Neha, Amma, the phone voice); narrator only for the recap, "ek mahine baad" and the
  loop line. Old Part 2 stays posted as it is (not reposted).
