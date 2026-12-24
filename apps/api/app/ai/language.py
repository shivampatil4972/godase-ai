import re

# Common Marathi vs Hindi lexical markers (Devanagari + Romanized transliteration)
MARATHI_DEVANAGARI_MARKERS = {
    "मी", "आम्ही", "तुम्ही", "आमच्या", "तुमच्या", "तुमच्याकडून", "आमच्याकडून",
    "माझ्या", "माझी", "माझे", "आहे", "आहेत", "आहेस", "नाही", "काय", "कसे", "कशी", "कसा",
    "किती", "कुठे", "बद्दल", "साठी", "सांगा", "द्या", "हवे", "हवी", "हवा", "पाहिजे",
    "बनवायची", "बनवायचे", "बनवायचा", "करता", "करतात", "घेता", "येतात", "येते",
    "मिळेल", "मिळतो", "मिळते", "कोणत्या", "कोणता", "मध्ये", "सांगोला",
    "डाळिंब", "शेतकरी", "व्यवसाय", "किंमत", "संपर्क", "मदत", "सेवा", "मराठी",
    "नमस्कार", "कळवा", "ठेवायचे", "विक्री", "पैसे", "थेट", "बोलू", "सल्लामसलत",
}

HINDI_DEVANAGARI_MARKERS = {
    "मैं", "मुझे", "हमें", "हम", "आप", "आपको", "हमारी", "आपकी", "आपका", "आपकी", "आपके",
    "मेरा", "मेरी", "मेरे", "है", "हैं", "हूँ", "नहीं", "क्या", "कैसे", "कैसी",
    "कितना", "कितनी", "कहाँ", "कहां", "बारे", "लिए", "बताइए", "बताएं", "दीजिए",
    "चाहिए", "चाहता", "चाहती", "बनाना", "बनवाना", "करते", "सकता", "सकती", "सकते",
    "मिलेगा", "मिलता", "किराना", "व्यापार", "कीमत", "और", "संपर्क", "मदद", "सहायता",
    "सेवाएं", "सेवाएँ", "हिंदी", "हिन्दी", "नमस्ते", "बोलना", "बात", "खर्च", "खर्चा",
    "आवश्यकताएं",
}

ROMAN_MARATHI_MARKERS = {
    "mala", "amhi", "tumhi", "amchya", "tumchya", "majhya", "majha", "majhi",
    "ahe", "aahe", "ahet", "nahi", "kay", "kaay", "kasa", "kashi", "kase",
    "kiti", "kuthe", "sathi", "baddal", "sanga", "dya", "hava", "havi",
    "pahije", "banvaychi", "banvaycha", "banvayche", "karta", "kartat",
    "milel", "dalimb", "shetkari", "vyavasay", "vyavsay", "kimmat",
    "sampark", "madat", "seva", "namaskar", "bolayche", "bolu", "bolta",
    "zala", "hisheb", "thevto", "aadhi", "amhala", "milte", "madhe",
}

ROMAN_HINDI_MARKERS = {
    "mujhe", "hum", "aap", "hamari", "aapki", "mera", "meri", "mere", "aapka", "aapke",
    "hai", "hain", "nahi", "nahin", "kya", "kaise", "kaisi", "kitna", "kitni",
    "kahan", "baare", "liye", "bataiye", "batao", "chahiye", "chahta", "chahti",
    "banana", "banwana", "karte", "milega", "milta", "vyapar", "keemat",
    "kharch", "kharcha", "sahayata", "sevayen", "namaste", "baat",
    "karna", "karni", "karwana", "apni", "banate", "banati", "dukan",
}

# Cross-lingual concept dictionary mapping Marathi/Hindi/Transliterated terms -> English RAG terms
CROSS_LINGUAL_GLOSSARY: dict[str, str] = {
    # Greetings & general
    "नमस्कार": "hello company overview services",
    "नमस्ते": "hello company overview services",
    "namaskar": "hello company overview services",
    "namaste": "hello company overview services",
    # Services & software
    "सेवा": "services offerings",
    "सेवाएं": "services offerings",
    "सेवाएँ": "services offerings",
    "seva": "services offerings",
    "sevayen": "services offerings",
    "वेबसाइट": "website development web",
    "वेबसाईट": "website development web",
    "अ‍ॅप": "mobile app android ios flutter",
    "ॲप": "mobile app android ios flutter",
    "ऐप": "mobile app android ios flutter",
    "एप": "mobile app android ios flutter",
    "सॉफ्टवेअर": "custom business software erp crm billing inventory",
    "सॉफ्टवेयर": "custom business software erp crm billing inventory",
    "बिलिंग": "billing gst invoice software",
    "ई-कॉमर्स": "ecommerce online store upi payments",
    "दुकान": "shop business website online store catalogue upi",
    "dukaan": "shop business website online store catalogue upi",
    "dukan": "shop business website online store catalogue upi",
    "चॅटबॉट": "ai chatbot assistant automation",
    "चैटबॉट": "ai chatbot assistant automation",
    "एआय": "ai artificial intelligence chatbot agent rag",
    "क्लाउड": "cloud devops aws azure google cloud",
    "सुरक्षा": "cybersecurity security privacy",
    "स्टाफिंग": "it staffing dedicated team developers",
    "डेडिकेटेड डेवलपर्स": "it staffing dedicated developers team",
    "भारत के बाहर": "outside india remote global time zone",
    "सोलापुर": "solapur maharashtra textile",
    "कोल्हापुर": "kolhapur maharashtra foundry dairy",
    "मैनुअल रजिस्टर": "manual registers spreadsheets custom business software",
    "वह्या": "manual registers spreadsheets custom business software",
    "व्हाट्सएप": "whatsapp contact phone",
    "व्हॉट्सअॅप": "whatsapp contact phone",
    "कॉल बॅक": "callback human support",
    "मानव सहायता": "human support escalation",
    "चौकशी नोंदव": "submit enquiry lead generation",
    "इंक्वायरी": "submit enquiry lead generation",
    # Sangola & Agriculture
    "सांगोला": "sangola solapur district",
    "sangola": "sangola solapur district",
    "डाळिंब": "pomegranate grower exporter grading packing sangola",
    "अनार": "pomegranate grower exporter grading packing sangola",
    "dalimb": "pomegranate grower exporter grading packing sangola",
    "शेतकरी": "farmers agriculture grower agri trader",
    "शेती": "agriculture farming agribusiness",
    "shetkari": "farmers agriculture grower",
    "sheti": "agriculture farming agribusiness",
    "kisan": "farmers agriculture",
    "किसान": "farmers agriculture",
    "व्यापार": "business traders dealers",
    "व्यापारी": "traders dealers agri",
    "व्यवसाय": "business software website",
    "vyavasay": "business software website",
    "vyavsay": "business software website",
    "vyapar": "business traders",
    # Code ownership & process
    "सोर्स कोड": "100% source code ownership",
    "कोड": "source code ownership",
    "मालकी": "ownership 100% source code",
    "malaki": "ownership 100% source code",
    # Pricing & Contact & Human support
    "किंमत": "pricing price estimate cost quote",
    "खर्च": "pricing cost estimate budget",
    "कीमत": "pricing price estimate cost quote",
    "दर": "pricing rate quote",
    "kimmat": "pricing price estimate cost",
    "keemat": "pricing price estimate cost",
    "kharch": "pricing cost estimate budget",
    "kharcha": "pricing cost estimate budget",
    "paise": "pricing cost budget",
    "kiti": "how much pricing cost",
    "kitna": "how much pricing cost",
    "संपर्क": "contact phone whatsapp email",
    "नंबर": "phone whatsapp number contact",
    "फोन": "phone whatsapp call contact",
    "ईमेल": "email info@godaseconsultancy.com contact",
    "सपोर्ट": "support technical help human",
    "मदत": "help support contact",
    "मदद": "help support contact",
    "sampark": "contact phone whatsapp email",
    "madat": "help support",
    "madad": "help support",
    "बोलू": "talk human support consultation",
    "बोलना": "talk human support consultation",
    "baat": "talk human support consultation",
    "bolayche": "talk human support consultation",
    # Privacy & GoOnlineUp
    "गोपनीयता": "privacy policy dpdp gdpr data",
    "डेटा": "data privacy ownership",
    "प्रोजेक्ट": "project consultation requirements",
    "बनवायची": "build develop website app software",
    "बनवायचे": "build develop website app software",
    "बनवाना": "build develop website app software",
    "banvaychi": "build develop website app software",
    "banvaycha": "build develop website app software",
    "banwana": "build develop website app software",
    "banana": "build develop website app software",
    "पुणे": "pune maharashtra",
    "मुंबई": "mumbai maharashtra",
    "सोलापूर": "solapur maharashtra",
    "कोल्हापूर": "kolhapur maharashtra",
    "सांगली": "sangli maharashtra",
    "पंढरपूर": "pandharpur maharashtra",
    "मोहोळ": "mohol maharashtra",
    "आटपाडी": "atpadi maharashtra",
    "सुशांत गोडसे": "sushant godase founder",
    "गोऑनलाइनअप": "goonlineup platform",
    "goonlineup": "goonlineup platform in development",
}


def _has_devanagari(text: str) -> bool:
    return any("\u0900" <= ch <= "\u097f" for ch in text)


def detect_language(text: str, preferred_language: str = "en") -> tuple[str, bool]:
    """
    Returns (detected_language, is_mixed_or_transliterated).
    Supports English ('en'), Marathi ('mr'), Hindi ('hi'), mixed code-switching,
    and common Romanized Marathi/Hindi transliterations.
    """
    cleaned = text.strip()
    if not cleaned:
        return preferred_language if preferred_language in {"en", "mr", "hi"} else "en", False

    # Exclude Devanagari danda punctuation (। \u0964, ॥ \u0965) so sentence-final tokens match markers
    tokens = re.findall(r"[\w\u0900-\u0963\u0966-\u097f]+", cleaned.lower())
    token_set = set(tokens)
    has_dev = _has_devanagari(cleaned)
    has_latin = bool(re.search(r"[a-zA-Z]{2,}", cleaned))

    if has_dev:
        mr_score = len(token_set & MARATHI_DEVANAGARI_MARKERS)
        hi_score = len(token_set & HINDI_DEVANAGARI_MARKERS)
        # Marathi character ळ (\u0933) and ॲ (\u0972) are strong Marathi indicators;
        # borrowed vowel matra ॉ (\u0949) appears in both Hindi & Marathi loanwords (e.g. सॉफ्टवेयर), so only tie-break.
        if "ळ" in cleaned or "ॲ" in cleaned:
            mr_score += 2
        elif "ॉ" in cleaned and mr_score == hi_score and mr_score > 0:
            mr_score += 1
        if mr_score > hi_score:
            return "mr", has_latin
        if hi_score > mr_score:
            return "hi", has_latin
        if preferred_language in {"mr", "hi"}:
            return preferred_language, has_latin
        # Common Devanagari inflection hints
        if any(t.endswith(("यचे", "यची", "यचा", "ावे", "तोय", "तेय", "कडून", "मध्ये")) for t in tokens):
            return "mr", has_latin
        return "hi", has_latin

    # Check Romanized Marathi / Hindi
    roman_mr = len(token_set & ROMAN_MARATHI_MARKERS)
    roman_hi = len(token_set & ROMAN_HINDI_MARKERS)
    if roman_mr > 0 or roman_hi > 0:
        if roman_mr > roman_hi:
            return "mr", True
        if roman_hi > roman_mr:
            return "hi", True
        if preferred_language in {"mr", "hi"}:
            return preferred_language, True
        return "hi", True

    # If message is purely a short/ambiguous word or number (e.g. "Yes", "10 users", "Sangola"), preserve preference
    if len(tokens) <= 2 and preferred_language in {"mr", "hi"}:
        return preferred_language, False

    return "en", False


def expand_cross_lingual_query(query: str) -> str:
    """Expands Marathi, Hindi, and transliterated terms with English retrieval anchors."""
    q_lower = query.lower()
    expansions: list[str] = [query]
    for term, eng_equiv in CROSS_LINGUAL_GLOSSARY.items():
        if term.isascii():
            if re.search(rf"\b{re.escape(term)}\b", q_lower):
                expansions.append(eng_equiv)
        elif term in q_lower:
            expansions.append(eng_equiv)
    # Also normalize punctuation for clean tokenization
    return " ".join(expansions)
