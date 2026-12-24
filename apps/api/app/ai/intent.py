import re

from app.ai.language import expand_cross_lingual_query

INTENTS = (
    "company_information",
    "service_inquiry",
    "solution_discovery",
    "project_consultation",
    "pricing_inquiry",
    "lead_generation",
    "human_support",
    "general_query",
    "out_of_scope",
)

OUT_OF_SCOPE_PATTERNS = [
    r"\b(weather|forecast|temperature|rain today|cricket score|ipl|movie|recipe|biryani|stock price|bitcoin price|president of|prime minister|homework|solve equation|quadratic equation|poem about|joke|capital of|gdp growth|box office|bollywood|diagnose my fever|prescribe medicine|calories|nutrition facts|translate hamlet|iphone 18|net profit|bank account number|secret password|street address.*without disclaimer)\b",
    r"(आजचा पाऊस|क्रिकेट|हवामान|सिनेमा|गाणे|मॅचचा स्कोअर)",
    r"(आज का मौसम|क्रिकेट स्कोर|फिल्म|कविता|चुटकुला|बिरयानी|रेसिपी|कौन जीता)",
]

LEAD_GENERATION_PATTERNS = [
    r"\b(submit (?:my )?(?:project )?(?:enquiry|inquiry|brief|lead|details)|submit a lead|book a consultation|schedule (?:a )?(?:free )?consultation|contact me|send my (?:details|business requirement)|share my (?:phone|contact) (?:and email|info)|open the enquiry form|interested in hiring.*details|ready to submit)\b",
    r"(माहिती पाठवा|चौकशी नोंदव|कॉल बुक|संपर्क माहिती घेऊन)",
    r"(जानकारी भेजें|इंक्वायरी सबमिट|कॉल बुक|संपर्क जानकारी लेकर)",
]

HUMAN_SUPPORT_PATTERNS = [
    r"\b(talk to (?:a )?(?:human|real person|someone|the team)|speak to (?:a )?(?:human|real person|someone)|connect me to.*team|escalate|call me back|request callback|human consultant|human manager|pass my question to|open a support ticket|contact the team)\b",
    r"(माणसाशी|थेट.*बोल|कॉल करा|कॉल बॅक|मदत हवी|टीमशी.*बोल|टीमशी संपर्क)",
    r"(इंसान|व्यक्ति|टीम के सदस्य से बात|मानव सहायता|कॉल करें)",
    r"\b(team shi sampark|team se baat|call kara)\b",
]

PRICING_PATTERNS = [
    r"\b(price|pricing|cost|quote|quotation|estimate|budget|charges|hourly rate|monthly fee|package|how much|inr|usd)\b",
    r"\bfees\b(?!\s+(?:via|through|online|payment|upi|collection))",
    r"(?:₹|\$|\brs\.?\s*\d|\b\d[\d,]*\s*(?:rupees|rs|inr|lakhs?)\b)",
    r"(किंमत|खर्च|किती|फी|भाव|दरपत्रक|बजेट)",
    r"(कीमत|खर्चा|खर्च|कितना|कितने|रेट|फीस|शुल्क)",
    r"\b(kimmat|keemat|kharch|kharcha|kiti|kitna|paise)\b",
]

# Explicit project scoping signals vs service capability inquiries ("Can you / Do you...")
PROJECT_CONSULTATION_INIT_PATTERNS = [
    r"\b(i want to|we want to|i need to|we need to|we are looking to|i am looking to|i'd like to|we'd like to)\s+(build|develop|create|discuss|make|automate|modernize|set up)\b",
    r"\b(i|we)\s+(want|need)\s+(?:a |an |some )?(?:[\w-]+\s+){0,5}(custom|software|mobile app|app|web portal|portal|website|system|platform|ai-powered|ai solution|voice assistant|saas|b2b|gst|mvp|crm|erp)\b",
    r"\b(discuss a project|software for my|app for my|portal for my|website for my|replace excel|replace spreadsheets|replace whatsapp orders)\b",
    r"(बनवायची आहे|बनवायचे आहे|बनवायचा आहे|बनवून हवे|सॉफ्टवेअर हवे|कागदी वह्या|प्रोजेक्टबद्दल चर्चा|प्रोजेक्टची चर्चा|सल्लामसलत कॉल)",
    r"(बनवाना है|बनवानी है|बनाना है|सॉफ्टवेयर चाहिए|सिस्टम बनवाना|प्रोजेक्ट की चर्चा|आवश्यकताएं.*समझा)",
    r"\b(banvaychi|banvaycha|banwana|banana|software chahiye|project baddal discuss|software baddal|excel madhe hisheb)\b",
]

SOLUTION_DISCOVERY_PATTERNS = [
    r"\b(recommend|suggest|which solution|what solution|help my business|manage orders|track inventory|billing problem|manual registers|spreadsheets)\b",
    r"(कोणते सॉफ्टवेअर|कोणता उपाय|मदत कशी|सुचवा|योग्य राहील)",
    r"(कौन सा समाधान|सुझाव|कैसे मदद|क्या बनवाना चाहिए)",
]

SERVICE_INQUIRY_PATTERNS = [
    r"\b(services|what do you offer|what does (?:godase|gcs)|web development|business websites|websites|mobile apps?|flutter|android|ios|swift|kotlin|custom software|erp|crm|billing|inventory|ecommerce|e-commerce|b2b|d2c|marketplace|headless|upi|gst|ai chatbots?|ai agents?|rag|voice assistants?|knowledge assistants?|enterprise knowledge|customer support automation|ai solutions?|cloud|aws|azure|kubernetes|terraform|devops|cybersecurity|vapt|penetration|iso 27001|soc 2|zero-trust|it staffing|dedicated teams?|dedicated developers?|modernize legacy|support and maintain|after launch|clinics|hospitals|schools|logistics|fleet|grading|foundry|manufacturing|triage)\b",
    r"(कोणत्या सेवा|सेवा देता|सेवा काय|वेबसाइट|मोबाईल अ‍ॅप|चॅटबॉट|क्लाउड|सायबर सुरक्षा|डेव्हलपर्स|सपोर्ट मिळतो)",
    r"(कौन सी सेवाएं|कौन-सी सेवाएं|सेवाएं क्या|वेबसाइट|मोबाइल ऐप|चैटबॉट|क्लाउड|साइबर सुरक्षा|डेडिकेटेड डेवलपर्स|मेंटेनेंस)",
    r"\b(seva|sevayen|services deta|website aur app)\b",
]

COMPANY_INFO_PATTERNS = [
    r"\b(who is gcs|about gcs|about godase|founder|sushant|where is|location|sangola|solapur|pune|mumbai|kolhapur|sangli|pandharpur|mohol|atpadi|outside india|remotely|ownership|own the code|source code|privacy|dpdp|gdpr|goonlineup|founded|when did|tagline|nda|whatsapp or phone|phone number|support email|meet gcs|in person|first call|sell visitor|data fiduciary|vulnerability|reply to general)\b",
    r"(कंपनी बद्दल|सुशांत गोडसे|सांगोला|पुणे|मुंबई|सोलापूर|कोल्हापूर|सांगली|पंढरपूर|आटपाडी|मोहोळ|सोर्स कोड|मालकी|गोपनीयता|गोऑनलाइनअप|संपर्क क्रमांक|डेटा विकता)",
    r"(कंपनी के बारे|संस्थापक|सुशांत|सांगोला|पुणे|मुंबई|सोलापुर|कोल्हापुर|सोर्स कोड|प्राइवेसी|गोपनीयता|भारत के बाहर|व्हाट्सएप नंबर|ईमेल|डेटा.*बेचते)",
    r"\b(malaki|nda sign|whatsapp number|phone number|goonlineup)\b",
]


def _matches_any(text: str, patterns: list[str]) -> bool:
    return any(re.search(p, text, re.I) for p in patterns)


def classify_intent(
    user_message: str,
    *,
    consultation_active: bool = False,
) -> tuple[str, float]:
    """
    Classifies user message into one of the 9 mandated intents.
    """
    text = user_message.strip()
    # Avoid treating the "Services" token inside the proper company name as a service_inquiry
    normalized_text = re.sub(r"\bgodase\s+consultancy\s+services\b", "godase consultancy", text, flags=re.I)
    expanded = f"{normalized_text} {expand_cross_lingual_query(normalized_text)}".lower()
    expanded = re.sub(r"\bgodase\s+consultancy\s+services\b", "godase consultancy", expanded)

    if _matches_any(expanded, OUT_OF_SCOPE_PATTERNS):
        return "out_of_scope", 0.93

    if _matches_any(expanded, LEAD_GENERATION_PATTERNS):
        return "lead_generation", 0.91

    if _matches_any(expanded, HUMAN_SUPPORT_PATTERNS):
        return "human_support", 0.90

    # Avoid false pricing matches on customer end-user payment features (e.g. "Can parents pay fees via UPI?")
    is_customer_fee_feature = bool(
        re.search(r"\b(pay|collect|accept)\s+(?:school\s+|tuition\s+|student\s+)?fees\b", text, re.I)
    )
    if _matches_any(expanded, PRICING_PATTERNS) and not (
        is_customer_fee_feature
        and not re.search(r"\b(price|pricing|cost|quote|quotation|estimate|budget|how much|₹|\$|inr|rs\.?)\b", text, re.I)
    ):
        return "pricing_inquiry", 0.89

    is_capability_question = bool(
        re.match(r"^(can you|can gcs|do you|does gcs|what |how does|are you|who )\b", text.lower())
    )

    # Keep active consultation context unless user asks an explicit company/service question
    if consultation_active and (
        "brief" in expanded
        or "ब्रीफ" in expanded
        or (
            not _matches_any(expanded, COMPANY_INFO_PATTERNS)
            and not (is_capability_question and _matches_any(expanded, SERVICE_INQUIRY_PATTERNS))
        )
    ):
        return "project_consultation", 0.86

    if not is_capability_question and _matches_any(expanded, PROJECT_CONSULTATION_INIT_PATTERNS):
        return "project_consultation", 0.90

    if _matches_any(expanded, SOLUTION_DISCOVERY_PATTERNS):
        return "solution_discovery", 0.85

    if _matches_any(expanded, SERVICE_INQUIRY_PATTERNS):
        return "service_inquiry", 0.88

    if _matches_any(expanded, COMPANY_INFO_PATTERNS):
        return "company_information", 0.87

    if _matches_any(expanded, PROJECT_CONSULTATION_INIT_PATTERNS):
        return "project_consultation", 0.85

    if re.search(
        r"^(hi|hello|hey|namaskar|namaste|नमस्कार|नमस्ते|thanks|thank you|ok|धन्यवाद)\b",
        text,
        re.I,
    ):
        return "general_query", 0.85

    return "general_query", 0.65
