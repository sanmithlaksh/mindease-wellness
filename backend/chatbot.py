import re
import random
import httpx

# ─────────────────────────────────────────────
# MULTILINGUAL KNOWLEDGE BASE
# ─────────────────────────────────────────────

# Helper to support English, Hindi, Kannada, Tamil, Telugu responses
RESPONSES_BY_LANG = {
    "en": {
        "greeting": [
            "Hey! I'm MindEase. How are you feeling today?",
            "Hi there! I'm here to listen. What's on your mind?",
            "Hello! What's going on with you today?"
        ],
        "farewell": [
            "Take care. You can always come back if you need to talk. 💙",
            "Goodbye! Be kind to yourself. 🌿",
            "See you. Remember — asking for help is always okay. 💙"
        ],
        "crisis": [
            "I'm really concerned about what you just shared. Please know you're not alone in this.\n\nPlease reach out right now:\n  📞 iCall (TISS):       9152987821 (Mon-Sat, 8 AM-10 PM)\n  📞 Vandrevala Found.:  1860-2662-345 (24x7)\n  📞 NIMHANS:            080-46110007\n  📞 Emergency:          112\n\nYou deserve support. 💙"
        ],
        "capabilities": [
            "I'm MindEase — a mental health companion. I can help with anxiety, stress, exam pressure, family expectations, loneliness, and sleep. I can also help you log your mood, write journal entries, and find local support helplines. What's on your mind?"
        ],
        "default": [
            "I hear you. Tell me a bit more about what's going on.",
            "I'm listening. How has this been affecting you?",
            "I want to understand. Could you share a little more?"
        ]
    },
    "hi": { # Hindi
        "greeting": [
            "नमस्ते! मैं MindEase हूँ। आज आप कैसा महसूस कर रहे हैं?",
            "हैलो! मैं आपकी बात सुनने के लिए यहाँ हूँ। आपके मन में क्या है?",
            "नमस्ते! आज आपके साथ क्या चल रहा है?"
        ],
        "farewell": [
            "अपना ख्याल रखें। बात करने की जरूरत हो तो आप कभी भी वापस आ सकते हैं। 💙",
            "अलविदा! अपने प्रति दयालु रहें। 🌿",
            "फिर मिलते हैं। याद रखें - मदद मांगना हमेशा ठीक होता है। 💙"
        ],
        "crisis": [
            "आपने जो साझा किया है, उससे मैं बहुत चिंतित हूँ। कृपया जानें कि आप अकेले नहीं हैं।\n\nकृपया अभी संपर्क करें:\n  📞 iCall (TISS):       9152987821 (सोम-शनि, सुबह 8 - रात 10)\n  📞 वंदेवाला फाउंडेशन:  1860-2662-345 (24 घंटे)\n  📞 निमहंस (NIMHANS):   080-46110007\n  📞 आपातकालीन (Emergency): 112\n\nआप सहायता के हकदार हैं। 💙"
        ],
        "capabilities": [
            "मैं MindEase हूँ। मैं चिंता, तनाव, परीक्षा के दबाव, पारिवारिक उम्मीदों, अकेलेपन और नींद में मदद कर सकता हूँ। मैं मूड लॉग करने और हेल्पलाइन खोजने में भी मदद कर सकता हूँ।"
        ],
        "default": [
            "मैं सुन रहा हूँ। मुझे इस बारे में थोड़ा और बताएं।",
            "मैं आपकी बात सुन रहा हूँ। इससे आप पर क्या प्रभाव पड़ रहा है?",
            "मैं समझना चाहता हूँ। क्या आप कुछ और साझा कर सकते हैं?"
        ]
    },
    "kn": { # Kannada
        "greeting": [
            "ನಮಸ್ಕಾರ! ನಾನು MindEase. ಇಂದು ನಿಮಗೆ ಹೇಗನಿಸುತ್ತಿದೆ?",
            "ಹಲೋ! ನಾನು ನಿಮ್ಮ ಮಾತು ಕೇಳಲು ಇಲ್ಲಿದ್ದೇನೆ. ನಿಮ್ಮ ಮನಸ್ಸಿನಲ್ಲಿ ಏನಿದೆ?",
            "ನಮಸ್ಕಾರ! ಇಂದು ನಿಮ್ಮ ದಿನ ಹೇಗಿತ್ತು?"
        ],
        "farewell": [
            "ಕಾಳಜಿ ವಹಿಸಿ. ಮಾತನಾಡಲು ಬಯಸಿದಾಗ ಯಾವಾಗ ಬೇಕಾದರೂ ಹಿಂತಿರುಗಿ ಬರಬಹುದು. 💙",
            "ಹೋಗಿ ಬನ್ನಿ! ನಿಮ್ಮ ಬಗ್ಗೆ ಕಾಳಜಿ ಇರಲಿ. 🌿",
            "ಮತ್ತೆ ಸಿಗೋಣ. ನೆನಪಿಡಿ - ಸಹಾಯ ಕೇಳುವುದು ಯಾವಾಗಲೂ ತಪ್ಪು ಅಲ್ಲ. 💙"
        ],
        "crisis": [
            "ನೀವು ಹಂಚಿಕೊಂಡ ವಿಷಯದಿಂದ ನನಗೆ ಆತಂಕವಾಗಿದೆ. ನೀವು ಒಂಟಿಯಲ್ಲ ಎಂಬುದನ್ನು ದಯವಿಟ್ಟು ತಿಳಿಯಿರಿ.\n\nತಕ್ಷಣ ಸಂಪರ್ಕಿಸಿ:\n  📞 iCall (TISS):       9152987821 (ಸೋಮ-ಶನಿ, ಬೆಳಿಗ್ಗೆ 8 - ರಾತ್ರಿ 10)\n  📞 ವಂಡ್ರೇವಾಲಾ ಫೌಂ.:   1860-2662-345 (24 ಗಂಟೆ)\n  📞 ನಿಮ್ಹಾನ್ಸ್ (NIMHANS): 080-46110007\n  📞 ತುರ್ತು ಸೇವೆ (Emergency): 112\n\nನಿಮಗೆ ಬೆಂಬಲ ಸಿಗಬೇಕು. 💙"
        ],
        "capabilities": [
            "ನಾನು MindEase. ಆತಂಕ, ಒತ್ತಡ, ಪರೀಕ್ಷೆಯ ಒತ್ತಡ, ಕುಟುಂಬದ ನಿರೀಕ್ಷೆಗಳು, ಒಂಟಿತನ ಮತ್ತು ನಿದ್ರೆಯ ಸಮಸ್ಯೆಗಳಿಗೆ ನಾನು ಸಹಾಯ ಮಾಡಬಲ್ಲೆ."
        ],
        "default": [
            "ನಾನು ಕೇಳುತ್ತಿದ್ದೇನೆ. ಏನು ನಡೆಯುತ್ತಿದೆ ಎಂದು ಸ್ವಲ್ಪ ವಿವರವಾಗಿ ತಿಳಿಸಿ.",
            "ನಾನು ಗಮನಿಸುತ್ತಿದ್ದೇನೆ. ಇದು ನಿಮ್ಮ ಮೇಲೆ ಹೇಗೆ ಪರಿಣಾಮ ಬೀರುತ್ತಿದೆ?",
            "ನನಗೆ ಅರ್ಥಮಾಡಿಕೊಳ್ಳಲು ಸಹಾಯ ಮಾಡಿ. ಇನ್ನೂ ಸ್ವಲ್ಪ ಹಂಚಿಕೊಳ್ಳಬಹುದೇ?"
        ]
    },
    "ta": { # Tamil
        "greeting": [
            "வணக்கம்! நான் MindEase. இன்று நீங்கள் எப்படி உணர்கிறீர்கள்?",
            "ஹலோ! உங்கள் கதையைக் கேட்க நான் காத்திருக்கிறேன். உங்கள் மனதில் என்ன ஓடுகிறது?",
            "வணக்கம்! இன்று உங்களுடைய நாள் எப்படி இருந்தது?"
        ],
        "farewell": [
            "உடலை பார்த்துக்கொள்ளுங்கள். பேச வேண்டும் என்றால் எப்போது வேண்டுமானாலும் வரலாம். 💙",
            "சென்று வாருங்கள்! உங்கள் மீது அன்பாக இருங்கள். 🌿",
            "மீண்டும் சந்திப்போம். நினைவிருக்கட்டும் - உதவி கேட்பதில் தவறே இல்லை. 💙"
        ],
        "crisis": [
            "நீங்கள் பகிர்ந்துகொண்டது எனக்கு கவலையளிக்கிறது. நீங்கள் தனிமையில் இல்லை என்பதை நினைவில் கொள்ளுங்கள்.\n\nஉடனே தொடர்பு கொள்ளவும்:\n  📞 iCall (TISS):       9152987821 (திங்கள்-சனி, காலை 8 - இரவு 10)\n  📞 வந்தேவாலா ஃபவுண்டேஷன்: 1860-2662-345 (24 மணிநேரம்)\n  📞 நிம்ஹான்ஸ் (NIMHANS): 080-46110007\n  📞 அவசர உதவி (Emergency): 112\n\nஉங்களுக்கு ஆதரவு கிடைக்க வேண்டும். 💙"
        ],
        "capabilities": [
            "நான் MindEase. மன அழுத்தம், கவலை, தேர்வு பயம், குடும்ப எதிர்பார்ப்புகள், தனிமை மற்றும் தூக்கமின்மைக்கு நான் உதவ முடியும்."
        ],
        "default": [
            "நான் கேட்கிறேன். என்ன நடக்கிறது என்று கொஞ்சம் சொல்லுங்கள்.",
            "நான் கவனிக்கிறேன். இது உங்களை எப்படி பாதிக்கிறது?",
            "நான் புரிந்து கொள்ள விரும்புகிறேன். இன்னும் கொஞ்சம் பகிர்ந்து கொள்ள முடியுமா?"
        ]
    },
    "te": { # Telugu
        "greeting": [
            "నమస్కారం! నేను MindEase. ఈ రోజు ఎలా ఉన్నారు?",
            "హలో! మీ మాట వినడానికి నేను ఇక్కడ ఉన్నాను. మీ మనస్సులో ఏముంది?",
            "నమస్కారం! ఈ రోజు మీతో ఏం జరుగుతోంది?"
        ],
        "farewell": [
            "జాగ్రత్తగా ఉండండి. మాట్లాడాలనిపిస్తే ఎప్పుడైనా రావచ్చు. 💙",
            "వెళ్ళి రండి! మీ పట్ల దయతో ఉండండి. 🌿",
            "మళ్లీ కలుద్దాం. గుర్తుంచుకోండి - సహాయం కోరడం తప్పు కాదు. 💙"
        ],
        "crisis": [
            "మీరు పంచుకున్న విషయాలు నాకు ఆందోళన కలిగిస్తున్నాయి. మీరు ఒంటరిగా లేరని గ్రహించండి.\n\nవెంటనే సంప్రదించండి:\n  📞 iCall (TISS):       9152987821 (సోమ-శని, ఉదయం 8 - రాత్రి 10)\n  📞 వండ్రేవాలా ఫౌండేషన్: 1860-2662-345 (24 గంటలు)\n  📞 నిమ్హాన్స్ (NIMHANS): 080-46110007\n  📞 అత్యవసర సేవల నంబర్ (Emergency): 112\n\nమీరు సహాయానికి అర్హులు. 💙"
        ],
        "capabilities": [
            "నేను MindEase. ఆందోళన, ఒత్తిడి, పరీక్షల భయం, కుటుంబ అంచనాలు, ఒంటరితనం మరియు నిద్రలేమి సమస్యలపై నేను మీకు తోడుగా ఉండగలను."
        ],
        "default": [
            "నేను వింటున్నాను. ఏం జరుగుతుందో ఇంకొంచెం చెప్పండి.",
            "నేను గమనిస్తున్నాను. ఇది మిమ్మల్ని ఎలా ఇబ్బంది పెడుతోంది?",
            "నేను అర్థం చేసుకోవాలనుకుంటున్నాను. కొంచెం వివరంగా చెప్పగలరా?"
        ]
    }
}

# The main intent knowledge base from user requirements
KNOWLEDGE_BASE = {
    "greeting": {
        "patterns": [
            r"\bhello\b", r"\bhi\b", r"\bhey\b", r"\bgreetings\b",
            r"\bgood (morning|afternoon|evening)\b",
            r"\bwhat'?s up\b", r"\bsup\b", r"\bhiya\b", r"\bnamaste\b",
            r"नमस्ते", r"ನಮಸ್ಕಾರ", r"வணக்கம்", r"నమస్కారం"
        ],
        "responses": RESPONSES_BY_LANG["en"]["greeting"]
    },
    "farewell": {
        "patterns": [
            r"\bbye\b", r"\bgoodbye\b", r"\bsee you\b", r"\bsee ya\b",
            r"\bgotta go\b", r"\bquit\b", r"\bexit\b", r"\bleave\b"
        ],
        "responses": RESPONSES_BY_LANG["en"]["farewell"]
    },
    "how_are_you": {
        "patterns": [
            r"\bhow are you\b", r"\bhow r u\b", r"\bare you okay\b",
            r"\bhow do you feel\b", r"\bwhat about you\b"
        ],
        "responses": [
            "I'm just a bot, but I'm here and I'm listening! More importantly — how are *you* doing?",
            "I don't have feelings, but thank you for asking! How are you holding up?",
        ]
    },
    "doing_okay": {
        "patterns": [
            r"\bi('?m| am) (okay|ok|fine|alright|good|doing well|not bad|decent)\b",
            r"\b(pretty |quite |fairly )?(good|okay|ok|fine|alright)\b",
            r"\bnot (too |that )?(bad|terrible)\b",
            r"\bcould be worse\b", r"\bmanaging\b", r"\bgetting by\b"
        ],
        "responses": [
            "Glad to hear that! Is there anything on your mind you'd like to talk about?",
            "Good to know. I'm here if anything's bothering you.",
            "That's nice! Sometimes just checking in with yourself matters. Anything you want to share?"
        ]
    },
    "not_great": {
        "patterns": [
            r"\bnot (great|good|okay|ok|well|fine|doing well|the best|wonderful|fantastic)\b",
            r"\bcould be better\b", r"\bnot really\b",
            r"\bkinda (bad|rough|low|off|sad|down|meh|blah|flat)\b",
            r"\b(a )?bit (low|off|down|rough|sad|flat|tired|drained|meh)\b",
            r"\bnot the best\b", r"\bmeh\b", r"\bblah\b",
            r"\bquite (tired|drained|flat|rough|off|low)\b",
            r"\bpretty (rough|low|tired|off|bad|flat)\b",
            r"\bslightly (off|down|low|tired|rough)\b",
            r"\ba little (off|down|low|tired|rough|sad|lost)\b",
            r"\bfeeling (off|flat|grey|blah|meh|dull|heavy)\b",
            r"\bnot (feeling )?myself\b", r"\bout of sorts\b",
            r"\bunder the weather\b", r"\bworn out\b", r"\brun down\b"
        ],
        "responses": [
            "Sorry to hear that. Do you want to talk about what's going on?",
            "That's okay — not every day is great. What's been making it rough?",
            "I hear you. What's been going on?"
        ]
    },
    "academic_stress": {
        "patterns": [
            r"\bjee\b", r"\bneet\b", r"\bboard(s| exam)\b",
            r"\b(failed|failing) (my |the |an )?exam\b", r"\bfailed (jee|neet|boards?|test)\b",
            r"\b(exam|test) (stress|pressure|anxiety|results?|marks?)\b",
            r"\bstudy(ing)? (stress|pressure|hard|all night)\b",
            r"\bacademic (pressure|stress|failure|performance)\b",
            r"\bcollege (pressure|stress|admission|entrance)\b",
            r"\bcoaching (class|centre|pressure)\b",
            r"\b(bad|poor|low) (result|score|grade|marks|performance)\b",
            r"\bdid(n'?t| not) (pass|clear|qualify|do well)\b",
            r"\bcouldn'?t (pass|clear|qualify|focus|concentrate)\b",
            r"\bnot able to (study|focus|concentrate|learn)\b",
            r"\bcan'?t (study|concentrate|focus on studies)\b",
            r"\btrouble (studying|focusing|concentrating)\b",
            r"\bwant to talk about.*(study|studies|exam|school|college)\b",
            r"\b(study|studies|studying).*(problem|hard|difficult|can'?t|not able)\b"
        ],
        "responses": [
            "Academic pressure is really real, especially with competitive exams like JEE/NEET. It can feel like everything is riding on one result — but it isn't.\n\nHere's what can help:\n  • Try the 45-15 Rule: 45 min focused study, 15 min fully away from books.\n  • Separate your performance from your worth. One exam does not define you.\n  • Break the syllabus into micro-targets — daily wins, not just the big goal.\n  • Sleep and food are not optional. Your brain consolidates memory during sleep.",
            "That sounds exhausting. Studying under that kind of pressure takes a toll on your mental health too.\n\nSome things to try:\n  • Talk to someone — a friend, a mentor, even a helpline. Isolation makes it worse.\n  • Reduce comparison with peers. Their progress is not your standard.\n  • Give yourself one enjoyable activity per day, even just 20 minutes."
        ]
    },
    "family_pressure": {
        "patterns": [
            r"\bparent(s)?\b", r"\bmom\b", r"\bdad\b", r"\bmother\b", r"\bfather\b",
            r"\bfamily\b", r"\bdisappoint(ed|ing|ment)?\b",
            r"\bexpectation(s)?\b", r"\bscold(ed|ing)?\b",
            r"\byell(ed|ing)?\b", r"\bfight(ing)? (with|at) (my )?(mom|dad|parents|family)\b"
        ],
        "responses": [
            "Family pressure — especially around academics — can feel suffocating.\n\nHere's how to cope:\n  • Create physical space when things escalate. Step away to drink water. Literally.\n  • Write your thoughts out in a journal before responding to pressure — it lowers reactivity.\n  • Remind yourself: their expectations come from fear, not malice. That doesn't make it okay, but it helps reframe it.\n  • Build a peer support network or hobby completely separate from home dynamics.",
            "Feeling like you've disappointed the people you love is one of the hardest feelings. But their expectations don't define your worth.\n\nSome concrete steps:\n  • Have one calm, direct conversation with your parent — use 'I feel' statements, not accusations.\n  • Find one trusted adult (teacher, relative, counsellor) who can mediate or just listen.\n  • Protect your mental bandwidth by setting small daily rituals that are just yours."
        ]
    },
    "comparison": {
        "patterns": [
            r"\beveryone (else|around me|i know)\b",
            r"\bmy friend(s)?\b",
            r"\bcompare(d)?\b", r"\bbetter than me\b",
            r"\bleft behind\b", r"\bleft out\b",
            r"\bfalling behind\b", r"\bwhy (can'?t i|am i not)\b",
            r"\bthey (all|always|got|cleared|passed)\b"
        ],
        "responses": [
            "Comparing yourself to others is exhausting — and it's never a fair comparison. You see their wins, not their bad days.\n\nHere's how to break the spiral:\n  • Unfollow or mute people on social media who trigger comparison.\n  • Keep a private log of your own progress — even tiny things.\n  • Replace 'Why can't I be like them?' with 'What's one thing I can improve today?'\n  • Remind yourself: you're on a different timeline, not a lesser one."
        ]
    },
    "feeling_lost": {
        "patterns": [
            r"\bdon'?t know what to do\b", r"\bno idea what\b",
            r"\bfeel(ing)? lost\b", r"\bconfused\b", r"\bno direction\b",
            r"\bno purpose\b", r"\bno motivation\b", r"\bwhat'?s the point\b",
            r"\bcan'?t (focus|concentrate|think|study|do anything)\b",
            r"\bdon'?t feel like (doing )?anything\b",
            r"\bno energy\b", r"\bno interest\b",
            r"\bno ambition\b", r"\blistless\b", r"\bapathetic\b",
            r"\bdrained\b", r"\bnumb\b", r"\bvoid\b",
            r"\bjust (eat and sleep|sleeping and eating|rotting)\b",
            r"\bdoing nothing( all day)?\b", r"\bjust existing\b",
            r"\b(wake up and do nothing|wake up.*do nothing)\b",
            r"\b(no routine|no structure|nothing to do)\b",
            r"\bfeel(ing)? (so )?(useless|stuck|empty|hollow|numb|nothing|lost|flat)\b",
            r"\bgoing nowhere\b", r"\bno goals?\b",
            r"\bno (drive|spark|will|desire|point)\b",
            r"\bcan't (get up|move|start|begin|function)\b",
            r"\bfeeling of empty\b", r"\bfeel(ing)? empty\b"
        ],
        "responses": [
            "Feeling lost or having no motivation is really draining. Here's what tends to actually help:\n  • Lower your targets drastically. Pick ONE tiny action daily — read one page, stand outside 3 minutes.\n  • Fix anchor points: a set wake-up time and a set meal time. Structure fights emptiness.\n  • Move your body before your brain is ready. Action creates motivation — not the other way.\n  • If this has lasted more than 2 weeks, consider speaking to a counsellor. It may be more than just a rough patch.",
            "Losing the ability to focus or feel motivated can sometimes be a sign your mind needs rest, not more pushing.\n  • Don't chase productivity. Chase stability first — sleep, food, basic movement.\n  • Reduce decision fatigue: plan your next day the night before, even loosely.\n  • Talk to one person about how you're feeling. Saying it out loud helps more than it seems."
        ]
    },
    "anxiety": {
        "patterns": [
            r"\banxi(ous|ety)\b", r"\bworr(y|ied|ying)\b", r"\bnervous\b",
            r"\bpanic(k?ing|k attack)?\b", r"\bstress(ed|ful|ing)?\b",
            r"\boverwhelmed\b", r"\bscared\b", r"\bafraid\b",
            r"\bconstant(ly)? (thinking|worrying|overthinking)\b",
            r"\boverthink(ing)?\b", r"\bcan'?t stop thinking\b",
            r"\brain won'?t (stop|shut off|quiet)\b"
        ],
        "responses": [
            "Anxiety and overthinking are exhausting. Here are things that genuinely help:\n  • Grounding technique: name 5 things you can see, 4 you can touch, 3 you can hear, 2 you can smell, 1 you can taste.\n  • Box breathing: inhale 4 sec → hold 4 → exhale 4 → hold 4. Repeat 4 times.\n  • Write the worry down. Getting it out of your head and onto paper reduces its power.\n  • Ask yourself: 'Is this a real problem right now, or a projected fear?' Most anxious thoughts are future-based.\n  • Limit caffeine and doom-scrolling — both directly spike anxiety."
        ]
    },
    "sadness": {
        "patterns": [
            r"\b(feel(ing)?|am|'?m) (so |really |very |extremely )?(sad|upset|unhappy|miserable|terrible|awful|horrible|devastated|heartbroken|gloomy|grim|desolate|wretched|sorrowful|melancholy|blue|dismal|lousy)\b",
            r"\bfeel(ing)? (like (a |total )?)?failure\b",
            r"\bfeel(ing)? (so )?(empty|hollow|numb|nothing|void|blank)\b",
            r"\bfeel(ing)? (so )?(hopeless|worthless|useless|pathetic|insignificant|pointless)\b",
            r"\bfeel(ing)? (really )?(low|down|bad|rough|drained|flat|heavy|grey|dark)\b",
            r"\bquite (desolate|sad|low|down|empty|hollow|hopeless|lost)\b",
            r"\breally (desolate|sad|low|down|empty|hollow|hopeless|drained)\b",
            r"\b(so |very |pretty )?(broken|drained|depleted|defeated|crushed|shattered)\b",
            r"\bhurting\b", r"\bin pain\b", r"\bcry(ing)?\b", r"\btear(s|ful)?\b",
            r"\bbroken( inside| up)?\b", r"\bfalling apart\b", r"\bfell apart\b"
        ],
        "responses": [
            "I'm really sorry you're feeling that way. That's a heavy thing to carry.\n\nSome things that can help when you're feeling low:\n  • Let yourself feel it — suppressing sadness makes it last longer.\n  • Do one small physical thing: step outside, splash water on your face, make tea.\n  • Text or call one person, even just to say 'I'm not doing great today.'\n  • If sadness has been around for more than 2 weeks, please consider speaking to a counsellor.",
            "Those feelings are valid — even if they're painful. You don't have to pretend to be okay.\n\nHere's what tends to help:\n  • Don't isolate. Even low-effort social contact (a meme shared with a friend) helps.\n  • Avoid making major decisions when you're in this headspace.\n  • Write down three things that happened today — even tiny neutral ones. It shifts focus gently."
        ]
    },
    "depression": {
        "patterns": [
            r"\bdepress(ed|ion|ing)?\b",
            r"\bcan'?t get (out of bed|up|going)\b",
            r"\bno will to (live|do anything|go on)\b",
            r"\bsleep(ing)? all day\b", r"\bstopped (eating|sleeping|going out)\b",
            r"\beverything feels (pointless|heavy|hard|grey|dark)\b"
        ],
        "responses": [
            "Depression is real and it's serious — and it's not a character flaw or weakness.\n\nSome things that help even when everything feels heavy:\n  • One tiny task at a time — even just making your bed counts.\n  • Tell one person how you're feeling. You don't have to explain everything.\n  • Step outside even for 10 minutes. Light and movement are clinically proven to help.\n  • Please speak to a professional. A counsellor or psychiatrist can make a real difference. You don't have to manage this alone."
        ]
    },
    "loneliness": {
        "patterns": [
            r"\blone(ly|liness)\b", r"\balone\b", r"\bisolat(ed|ion)\b",
            r"\bno (one|friends|support|one to talk to)\b",
            r"\bnobody (cares|understands|gets it|listens)\b",
            r"\bdon'?t belong\b", r"\boutcast\b", r"\bleft out\b"
        ],
        "responses": [
            "Feeling alone — especially when surrounded by people — is one of the hardest feelings.\n\nHere's how to cope:\n  • Seek micro-connections: talk to a shopkeeper, sit in a café, join an online community around something you like.\n  • Loneliness often improves when you do something for someone else — volunteering or helping a neighbour.\n  • Separate physical solitude from emotional isolation. They're different problems with different solutions."
        ]
    },
    "sleep": {
        "patterns": [
            r"\bcan'?t sleep\b", r"\bnot sleep(ing)?\b", r"\binsomnia\b",
            r"\bawake (all night|at night|till late)\b",
            r"\btired (all the time|always|constantly)\b",
            r"\bexhaust(ed|ion)\b", r"\bnightmare(s)?\b",
            r"\bwaking up (early|in the middle|constantly)\b",
            r"\bsleep(ing)? too (much|little)\b"
        ],
        "responses": [
            "Sleep issues and mental health are tightly linked — each one makes the other worse.\n\nThings that actually help:\n  • Same sleep/wake time every day — yes, weekends too.\n  • No screens 30 min before bed. Blue light delays melatonin.\n  • If you can't sleep after 20 min, get up and do something calm in dim light. Don't lie there.\n  • Try a pre-sleep brain dump: write everything on your mind onto paper to get it out of your head."
        ]
    },
    "resources": {
        "patterns": [
            r"\bneed help\b", r"\bwhere (can i|do i) get help\b",
            r"\bhelplines?\b", r"\btherapist\b", r"\bcounsellor\b",
            r"\bpsychiatrist\b", r"\bmental health (support|help|professional)\b",
            r"\bwho (can i|should i) talk to\b", r"\bget help\b",
            r"\bcontact(s)? (of |for )?(a |some |the )?helplines?\b",
            r"\bphone number(s)? (for|to)\b"
        ],
        "responses": [
            "Here are some resources available in India:\n\n📞 Helplines:\n  • iCall (TISS):         9152987821  (Mon–Sat, 8 AM–10 PM)\n  • Vandrevala Found.:   1860-2662-345  (24×7)\n  • NIMHANS Bengaluru:   080-46110007\n\n🌐 Online Therapy:\n  • YourDOST — yourdost.com\n  • InnerHour — theinnerhour.com\n\n🏥 Free option: Government district hospitals under NMHP offer free psychiatric care."
        ]
    },
    "anger": {
        "patterns": [
            r"\bangr(y|ier)\b", r"\bfurious\b", r"\brage\b",
            r"\birrita(ted|ble|ting)\b", r"\bfrustrat(ed|ing|ion)\b",
            r"\bpissed( off)?\b", r"\bfed up\b", r"\bsick of\b",
            r"\bcan'?t stand\b", r"\bhate (everything|everyone|myself|my life)\b"
        ],
        "responses": [
            "That frustration is completely valid. Anger usually means something important to you is being threatened or ignored.\n\nHere's how to work through it:\n  • Before reacting, pause for 10 seconds. Physical pause lowers the cortisol spike.\n  • Move your body — a fast walk, push-ups. Anger is physical energy.\n  • Write down exactly what made you angry. Specificity defuses it."
        ]
    },
    "thanks": {
        "patterns": [
            r"\bthank(s| you| u)\b", r"\bthankful\b", r"\bgrateful\b",
            r"\bthat helped\b", r"\bfeel(ing)? better\b", r"\bhelped\b"
        ],
        "responses": [
            "Really glad I could help. Take care of yourself. 💙",
            "Of course. You deserve support — don't forget that.",
            "Glad it helped a little. I'm here if you need to talk more."
        ]
    },
    "capabilities": {
        "patterns": [
            r"\bwhat (can|do) you (do|help with|talk about|know)\b",
            r"\bwhat are you (for|about|capable of)\b",
            r"\bhow can you help\b",
            r"\btell me (about yourself|what you do)\b",
            r"\bwho are you\b", r"\bwhat are you\b"
        ],
        "responses": RESPONSES_BY_LANG["en"]["capabilities"]
    },
    "therapy_info": {
        "patterns": [
            r"\bwhat (do|does) (a |the )?therapist(s)? do\b",
            r"\bwhat is therapy\b", r"\bhow does therapy work\b",
            r"\bhow to approach (a |the )?therapist\b",
            r"\b(approach|see|talk to|find) (a |the )?therapist\b"
        ],
        "responses": [
            "Going to a therapist for the first time can feel intimidating. Here's what to expect:\n\n  • The first session is mostly them getting to know you — no pressure to share everything.\n  • You can literally say: 'I don't know where to start' — that's completely fine.\n  • They won't judge you. That's literally their job.\n  • If the first therapist doesn't feel right, you can try another. It's normal."
        ]
    }
}

# Crisis high-priority intercept patterns
CRISIS_PATTERNS = [
    r"\bsuicid(e|al)\b", r"\bkill (my)?self\b", r"\bend my life\b",
    r"\bwant to die\b", r"\bwish i was dead\b",
    r"\bno reason to live\b", r"\bhurt(ing)? myself\b",
    r"\bself.harm\b", r"\bcut(ting)? myself\b",
    r"\bdon'?t want to (be here|exist|live) anymore\b"
]

# Lexicon for Sentiment & Emotion mapping
SENTIMENT_LEXICON = {
    # Positive
    "happy": ("positive", "happiness", 0.8),
    "good": ("positive", "happiness", 0.5),
    "great": ("positive", "happiness", 0.8),
    "amazing": ("positive", "happiness", 0.9),
    "better": ("positive", "happiness", 0.4),
    "glad": ("positive", "happiness", 0.6),
    "relieved": ("positive", "happiness", 0.6),
    "hopeful": ("positive", "happiness", 0.7),
    "proud": ("positive", "happiness", 0.8),
    "smile": ("positive", "happiness", 0.5),
    "thanks": ("positive", "happiness", 0.4),
    "thank": ("positive", "happiness", 0.4),
    
    # Negative / Sadness
    "sad": ("negative", "sadness", 0.7),
    "unhappy": ("negative", "sadness", 0.6),
    "miserable": ("negative", "sadness", 0.8),
    "terrible": ("negative", "sadness", 0.8),
    "awful": ("negative", "sadness", 0.7),
    "horrible": ("negative", "sadness", 0.7),
    "hopeless": ("negative", "sadness", 0.9),
    "worthless": ("negative", "sadness", 0.9),
    "useless": ("negative", "sadness", 0.8),
    "empty": ("negative", "sadness", 0.7),
    "lonely": ("negative", "sadness", 0.7),
    "alone": ("negative", "sadness", 0.5),
    "lost": ("negative", "sadness", 0.6),
    "cry": ("negative", "sadness", 0.6),
    "crying": ("negative", "sadness", 0.7),
    "failure": ("negative", "sadness", 0.8),
    
    # Anxiety / Fear
    "anxious": ("negative", "anxiety", 0.8),
    "anxiety": ("negative", "anxiety", 0.8),
    "worry": ("negative", "anxiety", 0.5),
    "worried": ("negative", "anxiety", 0.6),
    "worrying": ("negative", "anxiety", 0.6),
    "nervous": ("negative", "anxiety", 0.6),
    "panic": ("negative", "anxiety", 0.9),
    "scared": ("negative", "anxiety", 0.7),
    "afraid": ("negative", "anxiety", 0.7),
    "fear": ("negative", "anxiety", 0.8),
    "stress": ("negative", "anxiety", 0.5),
    "stressed": ("negative", "anxiety", 0.6),
    "overwhelmed": ("negative", "anxiety", 0.8),
    "overthinking": ("negative", "anxiety", 0.6),
    
    # Anger
    "angry": ("negative", "anger", 0.7),
    "mad": ("negative", "anger", 0.7),
    "furious": ("negative", "anger", 0.9),
    "irritated": ("negative", "anger", 0.5),
    "frustrated": ("negative", "anger", 0.6),
    "annoyed": ("negative", "anger", 0.5),
    "pissed": ("negative", "anger", 0.8),
    "hate": ("negative", "anger", 0.8)
}

def analyze_text_sentiment_and_emotion(text: str) -> dict:
    """Analyzes sentiment (polarity, label) and scores emotions (happiness, sadness, anxiety, anger, fear)"""
    tokens = re.findall(r"\b\w+\b", text.lower())
    
    polarity = 0.0
    sentiment_label = "neutral"
    
    # Emotion accumulations
    emotions = {
        "happiness": 0.0,
        "sadness": 0.0,
        "anxiety": 0.0,
        "anger": 0.0,
        "fear": 0.0
    }
    
    match_count = 0
    stress_level = 0.0
    
    for token in tokens:
        if token in SENTIMENT_LEXICON:
            sent, emotion, intensity = SENTIMENT_LEXICON[token]
            match_count += 1
            if sent == "positive":
                polarity += intensity
            else:
                polarity -= intensity
                
            if emotion in emotions:
                emotions[emotion] = min(1.0, emotions[emotion] + intensity)
                
            # Treat anxiety, anger, fear, sadness tokens as contributors to stress
            if emotion in ("anxiety", "fear", "anger"):
                stress_level = min(1.0, stress_level + intensity * 0.4)
            elif emotion == "sadness":
                stress_level = min(1.0, stress_level + intensity * 0.2)
                
    if match_count > 0:
        # Normalize polarity between -1.0 and 1.0
        polarity = max(-1.0, min(1.0, polarity / match_count))
    else:
        # Default neutral values
        polarity = 0.0
        
    if polarity > 0.1:
        sentiment_label = "positive"
        emotions["happiness"] = max(0.1, emotions["happiness"])
    elif polarity < -0.1:
        sentiment_label = "negative"
    else:
        sentiment_label = "neutral"
        
    # Scale stress to percent
    stress_pct = round(stress_level * 100)
    # Emotional intensity = highest emotion score
    intensity_score = round(max(emotions.values()) * 100)
    if intensity_score == 0 and sentiment_label == "neutral":
        intensity_score = 10  # baseline
        
    return {
        "polarity": round(polarity, 2),
        "sentiment": sentiment_label,
        "emotions": {k: round(v, 2) for k, v in emotions.items()},
        "stress_level": stress_pct,
        "emotional_intensity": intensity_score
    }

def detect_intent(text: str) -> str:
    """Classifies user intent based on regex pattern matching"""
    text_lower = text.lower()
    for intent, info in KNOWLEDGE_BASE.items():
        for pattern in info.get("patterns", []):
            if re.search(pattern, text_lower):
                return intent
    return "fallback"

def generate_gemini_response(user_input: str, lang: str = "en", api_key: str = None) -> str:
    """Calls the Google Gemini API to generate an empathetic response in the target language"""
    if not api_key or api_key == "your_gemini_api_key_here":
        return None
        
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    headers = {"Content-Type": "application/json"}
    
    lang_names = {
        "en": "English",
        "hi": "Hindi",
        "kn": "Kannada",
        "ta": "Tamil",
        "te": "Telugu"
    }
    target_lang = lang_names.get(lang, "English")
    
    system_instruction = (
        "You are MindEase, a compassionate, warm, and highly empathetic mental health counselor. "
        "Your goal is to validate the user's emotions, show deep active listening, and offer gentle support. "
        "Keep your responses conversational, supportive, and relatively concise (usually 2-4 sentences). Avoid long lists or bullet points. "
        f"The user has selected the language: {target_lang}. You MUST reply entirely in {target_lang}. "
        "If the user expresses thoughts of self-harm or suicide, reply with a short, compassionate message urging them to connect with immediate support, and remind them that they are not alone."
    )
    
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": user_input}
                ]
            }
        ],
        "systemInstruction": {
            "parts": [
                {"text": system_instruction}
            ]
        },
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 300
        }
    }
    
    try:
        response = httpx.post(url, json=payload, headers=headers, timeout=10.0)
        if response.status_code == 200:
            data = response.json()
            text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
            return text
        else:
            print(f"Gemini API returned error code {response.status_code}: {response.text}")
            return None
    except Exception as e:
        print(f"Exception calling Gemini API: {str(e)}")
        return None

def generate_response(user_input: str, lang: str = "en", api_key: str = None) -> dict:
    """Generates localized chatbot response, handles crisis intercepts, and performs sentiment logging"""
    user_input_clean = user_input.strip()
    
    # 1. Crisis Check (Highest Priority)
    is_crisis = False
    for pattern in CRISIS_PATTERNS:
        if re.search(pattern, user_input_clean.lower()):
            is_crisis = True
            break
            
    if is_crisis:
        # Return crisis level responses based on language
        crisis_resp = RESPONSES_BY_LANG.get(lang, RESPONSES_BY_LANG["en"])["crisis"][0]
        nlp_data = analyze_text_sentiment_and_emotion(user_input_clean)
        return {
            "response": crisis_resp,
            "intent": "crisis",
            "sentiment": "negative",
            "polarity": -0.9,
            "emotions": {"sadness": 0.9, "anxiety": 0.8, "fear": 0.8, "happiness": 0.0, "anger": 0.2},
            "stress_level": 95,
            "emotional_intensity": 90,
            "crisis_level": 3
        }

    # 2. General Intent Detection
    intent = detect_intent(user_input_clean)
    
    # 3. Formulate Localized Response (Gemini API or Fallback)
    response_text = None
    if api_key and api_key != "your_gemini_api_key_here":
        response_text = generate_gemini_response(user_input_clean, lang, api_key)
        
    if not response_text:
        # Fallback to local regex-patterned templates if Gemini API fails or is not configured
        if lang in RESPONSES_BY_LANG and intent in RESPONSES_BY_LANG[lang]:
            response_text = random.choice(RESPONSES_BY_LANG[lang][intent])
        elif intent in KNOWLEDGE_BASE and KNOWLEDGE_BASE[intent].get("responses"):
            # English templates
            response_text = random.choice(KNOWLEDGE_BASE[intent]["responses"])
        else:
            # Fallback response
            fallback_templates = RESPONSES_BY_LANG.get(lang, RESPONSES_BY_LANG["en"])["default"]
            response_text = random.choice(fallback_templates)
        
    # 4. Sentiment/Emotion analysis
    nlp_data = analyze_text_sentiment_and_emotion(user_input_clean)
    
    return {
        "response": response_text,
        "intent": intent,
        "sentiment": nlp_data["sentiment"],
        "polarity": nlp_data["polarity"],
        "emotions": nlp_data["emotions"],
        "stress_level": nlp_data["stress_level"],
        "emotional_intensity": nlp_data["emotional_intensity"],
        "crisis_level": 0
    }

