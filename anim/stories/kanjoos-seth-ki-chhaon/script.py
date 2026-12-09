"""The script of 'Kanjoos Seth ki Chhaon' (a ~4.5-minute Sunday story): every spoken line with who says it, the
feeling, the shot it is seen in and the pause before / after it, plus the silent acting beats. film.py builds the
timeline from this; make_storyboard() writes the voice storyboard from the same list, so they never drift apart.

Shots in the chowk: 'wide' (the whole chowk), 'seth', 'kamla', 'bhola', 'golu' (close on that person), 'shop' (Seth
and the tree), 'tapri' (Kamla's stall with whoever is there), 'board' (the sign on the tree).
Other places (owner, 9 Dec 2026: "ek hi location pr rhti hai to achha nhi lgta"): 'gaon' (the village lane, noon or
sunrise), 'dream' (Seth's room at night, counting coins in his sleep), 'kuan' (two women gossiping at the well),
'field' (Bhola on the burning field path), 'stormfield' (the storm rolling over the fields).
Acts: 'day' (sunny noon), 'evening' (the storm), 'morning' (the next day).
"""
CAST = {
    'narrator': dict(name='Kahani', gvoice='Sulafat', offscreen=True,
                     style='a warm, friendly Hindi storyteller telling a village story to children, clear and lively'),
    'seth': dict(name='Seth Dhaniram', gvoice='Fenrir',
                 style='a stout, loud, very stingy Indian village shopkeeper, comic and dramatic'),
    'kamla': dict(name='Kamla', gvoice='Kore', style='a kind, cheerful Indian village woman who runs a tea stall, warm and witty'),
    'bhola': dict(name='Bhola Kaka', gvoice='Enceladus', style='a thin, tired old Indian village farmer, gentle and a little grumbly'),
    'golu': dict(name='Golu', gvoice='Zephyr', style='a cheeky 10-year-old Indian village boy, quick and mischievous'),
}

# (kind, who/event, text, mood, shot, pause_before, pause_after, act)
S = [
    ('beat', 'open', None, None, 'wide', 0, 1.4, 'day'),
    ('line', 'narrator', 'सोनपुर गाँव के चौक पर, एक बड़ा सा नीम का पेड़ था।', 'setting the scene, cheerful', 'gaon', 0, .5, 'day'),
    ('line', 'narrator', 'और उसी पेड़ के नीचे थी, सेठ धनीराम की किराने की दुकान।', 'introducing, amused', 'shop', 0, .4, 'day'),
    ('line', 'narrator', 'सेठ जी इतने कंजूस थे, कि सपने में भी पैसे गिनते थे।', 'teasing, funny', 'dream', 0, .3, 'day'),
    ('line', 'seth', 'एक, दो, तीन, अरे! एक सिक्का कम कैसे?', 'counting coins, then shocked and panicky', 'dream', 0, .5, 'day'),
    ('line', 'golu', 'सेठ जी, एक टॉफ़ी देना।', 'sweet, innocent', 'golu', 0, .3, 'day'),
    ('line', 'seth', 'एक रुपया।', 'flat, businesslike', 'seth', 0, .3, 'day'),
    ('line', 'golu', 'पचास पैसे ही हैं।', 'shy, holding out a coin', 'golu', 0, .5, 'day'),
    ('line', 'seth', 'तो ले, आधी टॉफ़ी!', 'snapping the toffee in half, pleased with himself', 'seth', 0, .6, 'day'),
    ('line', 'narrator', 'गाँव वाले कहते थे, सेठ जी की मुट्ठी से तो हवा भी नहीं निकलती।', 'gossipy and funny', 'kuan', 0, .6, 'day'),
    ('beat', 'bhola_in', None, None, 'field', 0, 2.6, 'day'),
    ('line', 'narrator', 'एक दोपहर, धूप से बेहाल भोला काका, नीम की छाँव में आकर खड़े हो गए।', 'sympathetic, hot sunny afternoon', 'field', 0, .3, 'day'),
    ('line', 'bhola', 'आह! इस छाँव में तो जान आ गई।', 'relieved, tired, sighing', 'bhola', 0, .4, 'day'),
    ('line', 'seth', 'रुको रुको काका! ये छाँव मुफ़्त नहीं है।', 'rushing out, bossy', 'seth', 0, .3, 'day'),
    ('line', 'bhola', 'छाँव का भी पैसा? पेड़ तो पूरे गाँव का है!', 'astonished, offended', 'bhola', 0, .3, 'day'),
    ('line', 'seth', 'पेड़ गाँव का, पर ज़मीन मेरी दुकान की। एक रुपया, एक घंटा!', 'smug, like a businessman', 'seth', 0, .5, 'day'),
    ('line', 'golu', 'काका, सेठ जी तो कल हवा का भी किराया लेंगे!', 'giggling, cheeky', 'golu', 0, .3, 'day'),
    ('line', 'seth', 'चुप कर गोलू! आइडिया मत दे।', 'annoyed, then thinking it is a good idea', 'seth', 0, .7, 'day'),
    ('line', 'narrator', 'बेचारे काका उठकर, सामने कमला की चाय की टपरी पर चले गए।', 'a little sad', 'wide', 0, .4, 'day'),
    ('line', 'kamla', 'आओ काका, बैठो। पहले चाय पियो, पैसे बाद में।', 'welcoming, warm', 'kamla', 0, .3, 'day'),
    ('line', 'bhola', 'कमला बिटिया, आज तो जेब ख़ाली है।', 'embarrassed, soft', 'bhola', 0, .3, 'day'),
    ('line', 'kamla', 'तो क्या हुआ? यहाँ चाय और प्यार, दोनों उधार मिलते हैं।', 'laughing, kind', 'kamla', 0, .4, 'day'),
    ('line', 'golu', 'और मेरे लिए? एक कप, आधी चीनी, पूरा प्यार!', 'cheeky, sweet', 'golu', 0, .3, 'day'),
    ('line', 'kamla', 'ले, शैतान!', 'laughing fondly', 'tapri', 0, .6, 'day'),
    ('line', 'seth', 'कमला! तेरी बेंच पर भी मेरे पेड़ की छाँव गिरती है। आधा किराया दे!', 'shouting across the chowk, greedy', 'seth', 0, .4, 'day'),
    ('line', 'kamla', 'सेठ जी, शाम को मेरी टपरी की छाँव, आपकी दुकान पर गिरती है। हिसाब बराबर!', 'sweetly sharp, winning the argument', 'kamla', 0, .3, 'day'),
    ('line', 'golu', 'सेठ जी, हिसाब में हार गए!', 'laughing loudly', 'golu', 0, .6, 'day'),
    ('line', 'narrator', 'सेठ जी दूर से देखते, और बड़बड़ाते।', 'funny', 'shop', 0, .2, 'day'),
    ('line', 'seth', 'मुफ़्त की चाय! ऐसे तो ये टपरी एक दिन डूब जाएगी।', 'grumbling, jealous', 'seth', 0, .9, 'day'),
    ('beat', 'storm_in', None, None, 'stormfield', 0, 2.2, 'evening'),
    ('line', 'narrator', 'फिर एक शाम, अचानक काली आँधी आई।', 'tense, dramatic', 'stormfield', 0, .3, 'evening'),
    ('line', 'narrator', 'हवा इतनी तेज़, कि सेठ जी की दुकान का छप्पर ही उड़ गया!', 'dramatic, fast', 'shop', 0, 1.6, 'evening'),
    ('line', 'seth', 'अरे मेरा छप्पर! मेरे गेहूँ के बोरे भीग जाएँगे!', 'shouting in panic over the wind', 'seth', 0, .3, 'evening'),
    ('line', 'seth', 'कोई है? बचाओ! कोई मदद करो!', 'desperate, shouting', 'seth', 0, .4, 'evening'),
    ('line', 'narrator', 'सेठ जी ने बोरा पकड़ा, तो फिसले, और सीधे कीचड़ में!', 'comic, quick', 'shop', 0, .4, 'evening'),
    ('line', 'seth', 'अरे अरे! कोई मुझे उठाओ!', 'flailing in the mud, comic', 'seth', 0, .3, 'evening'),
    ('line', 'golu', 'सेठ जी, मदद का किराया कितना लगेगा?', 'cheeky even in the storm, shouting', 'golu', 0, .3, 'evening'),
    ('line', 'seth', 'गोलू! अभी मज़ाक का टाइम नहीं है!', 'pleading, wet and desperate', 'seth', 0, .3, 'evening'),
    ('line', 'kamla', 'चलो सब! बोरे मेरी टपरी में रखो, वहाँ छत पक्की है!', 'taking charge, shouting over the rain', 'kamla', 0, .5, 'evening'),
    ('beat', 'carry', None, None, 'wide', 0, 3.4, 'evening'),
    ('line', 'narrator', 'काका, गोलू, कमला, सब भीगते हुए, एक एक बोरा उठा लाए।', 'warm, admiring', 'wide', 0, .5, 'evening'),
    ('line', 'bhola', 'ले सेठ, तेरा आख़िरी बोरा भी बच गया।', 'out of breath, kind', 'bhola', 0, 1.0, 'evening'),
    ('beat', 'calm', None, None, 'wide', 0, 1.6, 'evening'),
    ('line', 'narrator', 'बारिश रुकी। सेठ जी भीगे खड़े थे, और आँखें भी भीगी थीं।', 'soft, touching', 'seth', 0, .5, 'evening'),
    ('line', 'seth', 'मैंने तुमसे छाँव का किराया माँगा, और तुमने मेरा सब कुछ बचा लिया।', 'emotional, ashamed, voice breaking', 'seth', 0, .5, 'evening'),
    ('line', 'kamla', 'सेठ जी, गाँव में मदद का कोई किराया नहीं होता।', 'gentle, kind smile', 'kamla', 0, .6, 'evening'),
    ('line', 'bhola', 'पेड़ छाँव देता है, किराया नहीं माँगता। हम तो बस, पेड़ से सीख रहे थे।', 'wise, gentle, smiling', 'bhola', 0, .7, 'evening'),
    ('line', 'seth', 'कमला, एक कप चाय मिलेगी? पैसे, पैसे मैं दूँगा। सबके!', 'sniffing, then bravely generous', 'seth', 0, .4, 'evening'),
    ('line', 'golu', 'सबके?! सेठ जी, आपकी तबीयत तो ठीक है?', 'shocked, comic', 'golu', 0, 1.2, 'evening'),
    ('line', 'kamla', 'ये लो सेठ जी, कड़क चाय। और आज, उधार भी नहीं!', 'teasing, warm', 'tapri', 0, 1.0, 'evening'),
    ('beat', 'night_to_day', None, None, 'gaon', 0, 1.8, 'morning'),
    ('line', 'narrator', 'अगली सुबह, नीम के पेड़ पर एक नया बोर्ड लगा था।', 'curious, bright', 'wide', 0, .4, 'morning'),
    ('line', 'golu', 'छाँव मुफ़्त, चाय मुफ़्त, सेठ धनीराम की तरफ़ से!', 'reading aloud, amazed', 'board', 0, .3, 'morning'),
    ('line', 'bhola', 'अरे वाह! आज सूरज पश्चिम से निकला क्या?', 'happily surprised', 'bhola', 0, .3, 'morning'),
    ('line', 'golu', 'पर नीचे छोटे अक्षरों में लिखा है, सिर्फ़ रविवार को!', 'squinting, then laughing', 'board', 0, .3, 'morning'),
    ('line', 'seth', 'अरे, धीरे धीरे सुधरूँगा ना!', 'sheepish, funny', 'seth', 0, .7, 'morning'),
    ('line', 'narrator', 'उस दिन से नीम की छाँव, सचमुच पूरे गाँव की हो गई।', 'warm ending, the lesson', 'wide', 0, .3, 'morning'),
    ('line', 'narrator', 'और हर रविवार, कमला की टपरी पर सबसे ज़्यादा भीड़, सेठ जी की होती थी!', 'happy, funny last line', 'tapri', 0, 1.0, 'morning'),
]

LINES = [x for x in S if x[0] == 'line']


def make_storyboard():
    cast = {}
    for k, v in CAST.items():
        cast[k] = dict(name=v['name'], engine='gemini', gvoice=v['gvoice'], rate=1, style=v['style'])
        if v.get('offscreen'):
            cast[k]['offscreen'] = True
    beats = [dict(who=w, say=txt, style=CAST[w]['style'] + '. ' + mood) for _, w, txt, mood, *_ in LINES]
    return {"kind": "skit", "theme": "village", "look": "toon", "format": "kahani", "long": True,
            "handle": "@bablu.masterji", "tts": "sarvam", "sarvam_speaker": "harpreet_pa_narration", "sarvam_pace": 0.97,
            "title": "Kanjoos Seth ki Chhaon", "hook": "Chhaon ka *kiraya*", "series": "RAVIVAAR KI KAHANI",
            "post_title": "Kanjoos Seth ki Chhaon | Gaon ki Mazedaar Kahani | Hindi Cartoon Story",
            "cast": cast, "scenes": [{"image": "", "cast": ["seth", "kamla", "bhola", "golu"], "beats": beats}]}


if __name__ == '__main__':
    import json, sys
    sb = make_storyboard()
    if len(sys.argv) > 2:                     # voice in batches: keep only lines [a:b]
        a, b = int(sys.argv[2]), int(sys.argv[3])
        sb['scenes'][0]['beats'] = sb['scenes'][0]['beats'][a:b]
    json.dump(sb, open(sys.argv[1], 'w'), ensure_ascii=False, indent=1)
    print(len(sb['scenes'][0]['beats']), 'lines', sum(len(b['say'].split()) for b in sb['scenes'][0]['beats']), 'words')
