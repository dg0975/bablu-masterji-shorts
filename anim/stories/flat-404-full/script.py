"""The script of 'Flat 404 ki mehmaan: Poori Kahani' (Sunday 13 Dec 2026, the full horror story retold as one ~5 minute
16:9 film). Every spoken line with who says it, the feeling, the shot it is seen in and the pauses, plus the silent
beats. film.py builds the timeline from this; make_storyboard() writes the voice storyboard from the same list.

New material against the three Shorts (not a re-upload): a new cold open, no recaps and no "Part N" cards, new scenes
the Shorts skipped (the handover at dusk with Kaka's joke, the midnight paratha and the cat, the rest of that night at
the gate, Sharma aunty in the morning, the roof by day with the old 404 plate), and a longer ending (the new watchman
phones Kaka, the register, two people in the fourth-floor window). Comic relief (owner, 12 Dec 2026) only in the
handover, the cat and the aunty: never in the hook, the scares or the ending.

Shots (film.py draws each): street, look4, tease, dusk, kakad, bholad, out, night, tiffin, cat, clock, pov, two, reg,
drift, think, phone, look, dark, jump1, cling, count, morn, court, aunty, desk, pages, kakac, bholac, flash, old,
climbday, roof, plate, roofc, nightwalk, stairs, up, panic, door, room, write, jump2, run, gaten, dawn, bholaw, kakaw,
site, wait, kakaw2, hooks, laugh, month, newg, fog, guard, face, newphone, kakahome, regend, final, jumpend.
"""
CAST = {
    'narrator': dict(name='Kahani', gvoice='Algieba', offscreen=True,
                     style='a deep, hushed male Hindi horror-story narrator telling a scary story late at night, intimate and '
                           'suspenseful, building tension, steady storytelling pace, short dramatic pauses only at commas'),
    'bhola': dict(name='Bhola', gvoice='Alnilam',
                  style='a young Indian night watchman at a housing society gate, simple small-town man'),
    'kaka': dict(name='Kaka', gvoice='Enceladus', style='an old Indian security guard, gruff, slow and warm, a little secretive'),
    'ghost': dict(name='Woh', gvoice='Sulafat', fx='ghost',
                  style='a ghostly woman\'s voice, soft, cold and hollow, very slow, flat and distant, as if speaking from far away'),
    'aunty': dict(name='Sharma Aunty', gvoice='Aoede',
                  style='a chatty, sharp-tongued middle-aged Indian housing-society aunty, comic timing, bossy but kind'),
    'newg': dict(name='Naya chaukidar', gvoice='Umbriel', style='a stout young Indian night watchman on the phone, nervous'),
    'bholaghost': dict(name='Bhola', gvoice='Alnilam', fx='ghost',
                       style='a young Indian man\'s voice gone cold, hollow and flat, very slow, as if from far away'),
}

# (kind, who/event, text, mood, shot, pause_before, pause_after)
S = [
    # ---- cold open (new): the building from the street, a fourth floor for a moment, her face
    ('beat', 'open', None, None, 'street', 0, 1.6),
    ('line', 'narrator', 'शांति विहार सोसाइटी में, सिर्फ़ तीन मंज़िलें हैं।', 'quiet, setting the scene, eerie', 'street', 0, .4),
    ('line', 'narrator', 'पर बीस साल से, हर रात दो बजे, कोई चौथी मंज़िल पर जाता है।', 'low, chilling, slow', 'look4', 0, .3),
    ('beat', 'tease', None, None, 'tease', 0, 1.3),
    # ---- dusk: the handover (new scene, comic beat 1)
    ('beat', 'dusk', None, None, 'dusk', 0, 1.8),
    ('line', 'narrator', 'ये कहानी उस शाम शुरू हुई, जब नया चौकीदार भोला आया।', 'calm, beginning the story', 'dusk', 0, .3),
    ('line', 'kaka', 'आओ भोला, आज से रात की ड्यूटी तुम्हारी।', 'friendly, handing over the job, a little tired', 'kakad', 0, .3),
    ('line', 'kaka', 'रात में जो भी आए, रजिस्टर में नाम ज़रूर लिखवाना।', 'serious, tapping the register', 'kakad', 0, .3),
    ('line', 'bhola', 'और अगर कोई भूत आया तो, काका?', 'joking nervously, a little laugh in his voice', 'bholad', 0, .2),
    ('line', 'kaka', 'तो उसका भी नाम लिखवाना!', 'laughing loudly, teasing', 'kakad', 0, .2),
    ('line', 'bhola', 'हैं? भूत भी साइन करता है क्या?', 'comic, confused, wide-eyed', 'bholad', 0, .5),
    ('line', 'narrator', 'काका हँसते हुए चले गए। पर गेट पर रुककर, उन्होंने एक बार ऊपर देखा।', 'the smile fading, ominous', 'out', 0, .6),
    # ---- midnight: the paratha and the cat (new scene, comic beat 2)
    ('beat', 'night', None, None, 'night', 0, 1.2),
    ('line', 'narrator', 'रात के बारह बजे। सोसाइटी सो गई, बस ट्यूबलाइट जाग रही थी।', 'quiet, lonely night', 'night', 0, .3),
    ('line', 'bhola', 'अरे वाह, आलू के पराठे! माँ ज़िंदाबाद।', 'happy, opening his tiffin, relaxed and hungry', 'tiffin', 0, .3),
    ('beat', 'cat', None, None, 'cat', 0, 1.1),
    ('line', 'bhola', 'कौन है? कौन है वहाँ?', 'startled, scared, voice cracking', 'tiffin', 0, .3),
    ('line', 'bhola', 'अरे बिल्ली मौसी! आधा पराठा ले लो, पर डराओ मत।', 'relieved, laughing at himself, comic', 'cat', 0, .7),
    # ---- two o'clock: she comes (Part 1)
    ('line', 'narrator', 'फिर बजे दो। और ट्यूबलाइट, अपने आप फड़फड़ाने लगी।', 'tense, slow, ominous', 'clock', 0, .2),
    ('beat', 'pov', None, None, 'pov', 0, 2.1),
    ('line', 'ghost', 'चार सौ चार। मुझे ऊपर जाना है।', 'cold, slow, flat', 'two', 0, .3),
    ('line', 'bhola', 'जी, रजिस्टर में नाम लिख दीजिए।', 'polite but scared, trying to stay calm', 'two', 0, .2),
    ('line', 'narrator', 'उसने नाम नहीं लिखा। बस लिखा, फ़्लैट चार सौ चार।', 'whispering, creepy', 'reg', 0, .3),
    ('line', 'narrator', 'और वो बिना आवाज़ के, अंधेरी सीढ़ियों में चली गई।', 'hushed, eerie', 'drift', 0, .4),
    ('line', 'bhola', 'चार सौ चार? यहाँ तो फ़्लैट सिर्फ़ तीन सौ चार तक हैं।', 'confused, uneasy, thinking aloud', 'think', 0, .3),
    ('line', 'bhola', 'हैलो काका? चार सौ चार वाली मैडम, अभी ऊपर गई हैं।', 'on the phone, uneasy', 'phone', 0, .3),
    ('line', 'kaka', 'भोला, इस बिल्डिंग में चौथी मंज़िल है ही नहीं।', 'on the phone, suddenly wide awake and scared, slow and serious', 'phone', 0, .3),
    ('line', 'narrator', 'भोला ने धीरे से, ऊपर देखा।', 'very slow, dread', 'phone', 0, .1),
    ('beat', 'four', None, None, 'look', 0, 1.9),
    ('line', 'narrator', 'तीसरी मंज़िल के ऊपर, एक चौथी मंज़िल थी। और एक खिड़की में, वही औरत।', 'chilling, slow', 'look', 0, .3),
    ('beat', 'dies', None, None, 'dark', 0, 1.0),
    ('line', 'ghost', 'भोला, तुम भी ऊपर चलो।', 'a whisper right at his ear, cold', 'dark', 0, .3),
    ('beat', 'jump1', None, None, 'jump1', 0, 1.5),
    # ---- the rest of that night, and the morning (new scenes; comic beat 3 with Sharma aunty)
    ('line', 'narrator', 'उस रात भोला, सुबह तक टॉर्च पकड़े, गेट से चिपका रहा।', 'low, sympathetic, tense', 'cling', 0, .3),
    ('line', 'bhola', 'एक, दो, तीन। बस तीन। तीन ही हैं, भोला।', 'whispering to himself, trembling, counting', 'count', 0, .6),
    ('beat', 'morn', None, None, 'morn', 0, 1.4),
    ('line', 'narrator', 'सुबह हुई। बिल्डिंग में फिर से, सिर्फ़ तीन मंज़िलें थीं।', 'relief mixed with doubt', 'morn', 0, .3),
    ('line', 'aunty', 'भोला! रात भर गेट पर खड़े खड़े, क्या गिन रहे थे?', 'loud, nosy, comic', 'court', 0, .2),
    ('line', 'bhola', 'आंटी, चौथी मंज़िल पर कोई रहता है क्या?', 'tired, serious, a little afraid', 'court', 0, .2),
    ('line', 'aunty', 'चौथी? बेटा, तीसरी मंज़िल पर तो पानी नहीं आता, चौथी कहाँ से लाऊँ!', 'comic, exasperated, laughing', 'aunty', 0, .2),
    ('line', 'aunty', 'रात की ड्यूटी में, नींद पूरी किया करो।', 'bossy, walking off, comic', 'aunty', 0, .5),
    # ---- the register by day, Kaka, Shankar (Part 2)
    ('line', 'bhola', 'काका, रजिस्टर देखो। रात दो बजे, फ़्लैट चार सौ चार!', 'urgent, pointing at the page', 'desk', 0, .2),
    ('line', 'kaka', 'बीस साल से, हर चौकीदार यही लिखता आया है।', 'heavy, slow, secretive', 'pages', 0, .3),
    ('line', 'bhola', 'मुझसे पहले यहाँ कौन था?', 'quiet, afraid', 'bholac', 0, .3),
    ('line', 'kaka', 'शंकर। एक रात वो उसके पीछे ऊपर गया, और कभी नहीं लौटा।', 'sad, low, remembering', 'kakac', 0, .3),
    ('line', 'narrator', 'शंकर की आख़िरी एंट्री थी, फ़्लैट चार सौ चार।', 'hushed, ominous', 'old', 0, .5),
    # ---- the roof by day (new scene)
    ('line', 'narrator', 'दोपहर में भोला, ख़ुद सीढ़ियाँ गिनते हुए, छत तक गया।', 'curious, determined', 'climbday', 0, .3),
    ('line', 'bhola', 'छत पर तो बस पानी की टंकी है। चौथी मंज़िल कहाँ?', 'puzzled, a little relieved', 'roof', 0, .3),
    ('beat', 'plate', None, None, 'plate', 0, 1.0),
    ('line', 'narrator', 'टंकी के पीछे, धूल में पड़ी थी, पीतल की एक पुरानी प्लेट।', 'slow, eerie discovery', 'plate', 0, .3),
    ('line', 'bhola', 'चार सौ चार? जो फ़्लैट है ही नहीं, उसकी प्लेट यहाँ कैसे?', 'shaken, whispering', 'roofc', 0, .6),
    # ---- the next night: up the stairs, door 404 (Part 2)
    ('line', 'narrator', 'अगली रात, ठीक दो बजे, भोला टॉर्च लेकर सीढ़ियाँ चढ़ा।', 'tense, building', 'nightwalk', 0, .3),
    ('line', 'bhola', 'तीन। बस, इसके ऊपर तो छत है।', 'breathless whisper, climbing', 'stairs', 0, .4),
    ('line', 'bhola', 'पर ये सीढ़ियाँ, ख़त्म क्यों नहीं हो रहीं?', 'panicking, breathless', 'panic', 0, .3),
    ('line', 'narrator', 'सामने, चार सौ चार का दरवाज़ा, अपने आप खुल गया।', 'very slow, dread', 'door', 0, .5),
    ('line', 'narrator', 'अंदर शंकर की ख़ाली कुर्सी, अब भी हिल रही थी।', 'whispering, chilling', 'room', 0, .4),
    ('beat', 'write', None, None, 'write', 0, 1.8),
    ('line', 'ghost', 'अब तुम्हारी बारी, भोला।', 'a cold whisper, close', 'write', 0, .3),
    ('beat', 'jump2', None, None, 'jump2', 0, 1.2),
    # ---- the run, dawn, the truth (Part 3)
    ('line', 'bhola', 'नहीं! मैं ऊपर नहीं जाऊँगा!', 'shouting in terror while running down dark stairs, panting', 'run', 0, .2),
    ('line', 'narrator', 'भोला नीचे भागा। और सीढ़ियाँ, सीधे उसके गेट पर ख़त्म हुईं।', 'fast, then slowing, eerie', 'run', 0, .6),
    ('beat', 'dawn', None, None, 'dawn', 0, 1.2),
    ('line', 'kaka', 'भोला, उठो! सुबह हो गई।', 'gruff, shaking him awake, worried', 'dawn', 0, .3),
    ('line', 'bhola', 'काका, वो औरत कौन है? सच बताओ।', 'desperate, firm', 'bholaw', 0, .3),
    ('line', 'kaka', 'बिल्डर ने उसे फ़्लैट चार सौ चार बेचा था, जो कभी बना ही नहीं।', 'slow, sad, telling an old secret', 'kakaw', 0, .3),
    ('line', 'kaka', 'बरसों वो इसी गेट पर, अपने घर का इंतज़ार करती रही।', 'sad, remembering', 'wait', 0, .3),
    ('line', 'kaka', 'अब वो अपने गेट के लिए, एक चौकीदार ले जाती है।', 'low, grim, a warning', 'kakaw2', 0, .3),
    ('line', 'bhola', 'हा हा, मैं कहीं नहीं जाऊँगा, काका।', 'laughing it off, too loud, hiding fear', 'laugh', 0, .6),
    # ---- the longer ending (new)
    ('line', 'narrator', 'एक महीने बाद, शांति विहार में नया चौकीदार आया।', 'calm, then ominous', 'month', 0, .3),
    ('line', 'narrator', 'रात के ठीक दो बजे, धुंध में से कोई गेट की तरफ़ आया।', 'slow, suspense', 'clock2', 0, .3),
    ('line', 'narrator', 'ख़ाकी वर्दी, नीली टोपी।', 'a whisper, dread', 'guard', 0, .3),
    ('line', 'bholaghost', 'चार सौ चार। मुझे ऊपर जाना है।', 'cold, hollow, slow', 'face', 0, .6),
    ('line', 'newg', 'हैलो काका? एक चौकीदार ऊपर गया है। फ़्लैट चार सौ चार।', 'nervous, whispering into the phone', 'newphone', 0, .3),
    ('line', 'kaka', 'रजिस्टर में, नाम क्या लिखा है?', 'on the phone, very slow, frightened', 'kakahome', 0, .4),
    ('beat', 'regend', None, None, 'regend', 0, 1.8),
    ('line', 'narrator', 'शांति विहार में आज भी, सिर्फ़ तीन मंज़िलें हैं।', 'quiet, final', 'street2', 0, .3),
    ('line', 'narrator', 'पर रात दो बजे, चौथी मंज़िल की खिड़की में, अब दो लोग खड़े होते हैं।', 'very slow, chilling last line', 'final', 0, .5),
    ('beat', 'jumpend', None, None, 'jumpend', 0, 1.3),
]

LINES = [x for x in S if x[0] == 'line']


def make_storyboard():
    cast = {}
    for k, v in CAST.items():
        cast[k] = dict(name=v['name'], engine='gemini', gvoice=v['gvoice'], rate=1)
        if v.get('offscreen'):
            cast[k]['offscreen'] = True
        if v.get('fx'):
            cast[k]['fx'] = v['fx']
    beats = [dict(who=w, say=txt, style=CAST[w]['style'] + '. ' + mood) for _, w, txt, mood, *_ in LINES]
    return {"kind": "skit", "theme": "horror", "look": "toon", "format": "horror", "long": True,
            "handle": "@bablu.masterji", "tts": "sarvam", "sarvam_speaker": "harpreet_pa_narration", "sarvam_pace": 0.97,
            "title": "Flat 404 ki mehmaan: Poori Kahani", "hook": "Chauthi *manzil*", "series": "RAAT KI KAHANI · POORI KAHANI",
            "post_title": "Flat 404 ki mehmaan | Poori Kahani | Hindi Horror Story",
            "cast": cast, "scenes": [{"image": "", "cast": list(CAST), "beats": beats}]}


if __name__ == '__main__':
    import json, sys
    sb = make_storyboard()
    if len(sys.argv) > 2:                     # voice in batches: keep only lines [a:b]
        a, b = int(sys.argv[2]), int(sys.argv[3])
        sb['scenes'][0]['beats'] = sb['scenes'][0]['beats'][a:b]
    json.dump(sb, open(sys.argv[1], 'w'), ensure_ascii=False, indent=1)
    print(len(sb['scenes'][0]['beats']), 'lines', sum(len(b['say'].split()) for b in sb['scenes'][0]['beats']), 'words')
