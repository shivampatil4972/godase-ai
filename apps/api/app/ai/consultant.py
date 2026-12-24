import re
from typing import Any

from app.ai.language import expand_cross_lingual_query
from app.schemas.chat import ConsultationProgressSchema, ProjectBriefSchema

CONSULTATION_SLOTS = [
    "business_category",
    "business_overview",
    "existing_process",
    "current_problems",
    "desired_solution",
    "required_features",
    "expected_users",
    "existing_systems",
    "required_integrations",
    "budget_range",
    "expected_timeline",
]

CORE_REQUIRED_SLOTS = [
    "business_category",
    "current_problems",
    "desired_solution",
    "required_features",
    "expected_users",
]

SLOT_QUESTIONS: dict[str, dict[str, str]] = {
    "business_category": {
        "en": "What type of business or industry is this for (for example: agriculture/pomegranate trading, retail shop, clinic, manufacturing, education)?",
        "mr": "हा प्रोजेक्ट कोणत्या व्यवसायासाठी किंवा उद्योगासाठी आहे (उदा. शेती/डाळिंब व्यापार, दुकान, क्लिनिक, कारखाना, शाळा)?",
        "hi": "यह प्रोजेक्ट किस व्यवसाय या उद्योग के लिए है (जैसे कृषि/अनार व्यापार, दुकान, क्लिनिक, विनिर्माण, शिक्षा)?",
    },
    "business_overview": {
        "en": "Could you briefly describe your business operations and location?",
        "mr": "आपल्या व्यवसायाचे कामकाज आणि ठिकाण याबद्दल थोडक्यात सांगाल का?",
        "hi": "कृपया अपने व्यवसाय के कामकाज और स्थान के बारे में संक्षेप में बताएं।",
    },
    "existing_process": {
        "en": "How are you managing this workflow right now (for example: paper registers, spreadsheets, WhatsApp/phone calls, or an older tool)?",
        "mr": "सध्या हे कामकाज कसे चालते (उदा. वह्या-रजिस्टर, Excel, WhatsApp/फोन कॉल्स किंवा जुने सॉफ्टवेअर)?",
        "hi": "अभी आप यह काम कैसे संभालते हैं (जैसे कागज़ के रजिस्टर, Excel, WhatsApp/फ़ोन कॉल या कोई पुराना सॉफ्टवेयर)?",
    },
    "current_problems": {
        "en": "What key challenges or bottlenecks are slowing your team down today?",
        "mr": "सध्या आपल्या कामात कोणत्या मुख्य अडचणी किंवा वेळखाऊ गोष्टी येत आहेत?",
        "hi": "वर्तमान प्रक्रिया में आपको कौन-सी मुख्य समस्याएं या रुकावटें आ रही हैं?",
    },
    "desired_solution": {
        "en": "What kind of digital solution are you envisioning—a business website, mobile app, custom ERP/CRM/billing software, e-commerce store, or AI chatbot?",
        "mr": "आपल्याला नेमके कोणते सोल्यूशन हवे आहे—वेबसाइट, मोबाईल अ‍ॅप, कस्टम ERP/CRM/बिलिंग सॉफ्टवेअर, ई-कॉमर्स स्टोअर की AI चॅटबॉट?",
        "hi": "आप किस प्रकार का समाधान बनवाना चाहते हैं—बिज़नेस वेबसाइट, मोबाइल ऐप, कस्टम ERP/CRM/बिलिंग सॉफ्टवेयर, ई-कॉमर्स या AI चैटबॉट?",
    },
    "required_features": {
        "en": "Which essential features must the system include first (for example: order/grading logs, GST billing, inventory, UPI payments, appointment booking)?",
        "mr": "सिस्टममध्ये पहिल्या टप्प्यात कोणती मुख्य वैशिष्ट्ये हवी आहेत (उदा. ऑर्डर/ग्रेडिंग नोंदी, GST बिलिंग, स्टॉक, UPI पेमेंट, अपॉइंटमेंट)?",
        "hi": "सिस्टम में पहले चरण में कौन-से प्रमुख फ़ीचर्स होने चाहिए (जैसे ऑर्डर/ग्रेडिंग रिकॉर्ड, GST बिलिंग, स्टॉक, UPI भुगतान, अपॉइंटमेंट)?",
    },
    "expected_users": {
        "en": "Roughly how many users will use this (internal staff, managers, or external customers/buyers)?",
        "mr": "अंदाजे किती लोक हे सॉफ्टवेअर वापरतील (कर्मचारी, व्यवस्थापक किंवा ग्राहक/खरेदीदार)?",
        "hi": "लगभग कितने उपयोगकर्ता इसका उपयोग करेंगे (स्टाफ, मैनेजर या ग्राहक/खरीदार)?",
    },
    "existing_systems": {
        "en": "Are you currently using any software tools (such as Tally, Excel, Shopify, or a CRM) that we should know about?",
        "mr": "आपण सध्या कोणते सॉफ्टवेअर वापरता का (जसे Tally, Excel, Shopify किंवा CRM)?",
        "hi": "क्या आप अभी कोई सॉफ्टवेयर उपयोग कर रहे हैं (जैसे Tally, Excel, Shopify या CRM)?",
    },
    "required_integrations": {
        "en": "Do you need integrations like WhatsApp notifications, UPI/payment gateways, SMS, or accounting sync?",
        "mr": "आपल्याला WhatsApp मेसेजेस, UPI/पेमेंट गेटवे, SMS किंवा अकाउंटिंग इंटिग्रेशनची गरज आहे का?",
        "hi": "क्या आपको WhatsApp नोटिफिकेशन, UPI/पेमेंट गेटवे, SMS या अकाउंटिंग इंटीग्रेशन की आवश्यकता है?",
    },
    "expected_timeline": {
        "en": "What is your expected timeline to get started or launch the first version, and (optional) do you have a budget range in mind?",
        "mr": "पहिला टप्पा सुरू करण्यासाठी आपली अंदाजे वेळेची अपेक्षा काय आहे, आणि (ऐच्छिक) आपले काही बजेट ठरवले आहे का?",
        "hi": "पहला वर्ज़न शुरू करने के लिए आपकी अनुमानित समय-सीमा क्या है, और (वैकल्पिक) क्या आपने कोई बजट सीमा सोची है?",
    },
}

CATEGORY_KEYWORDS = {
    "Agriculture / Agribusiness": [
        "agri", "agricult", "farm", "pomegranate", "dalimb", "डाळिंब", "अनार", "शेती",
        "शेतकरी", "किसान", "कृषि", "turmeric", "raisin", "dairy", "sugar", "orchard", "crop", "fpo",
    ],
    "Retail & E-Commerce": ["retail", "shop", "store", "kirana", "ecommerce", "e-commerce", "दुकान", "किराना", "d2c", "wholesale"],
    "Healthcare & Clinics": ["clinic", "hospital", "doctor", "medical", "patient", "healthcare", "क्लिनिक", "दवाखाना", "अस्पताल"],
    "Education & EdTech": ["school", "college", "coaching", "education", "student", "edtech", "शाळा", "कॉलेज", "स्कूल"],
    "Manufacturing & Textiles": ["manufactur", "factory", "plant", "textile", "loom", "foundry", "कारखाना"],
    "Logistics & Transport": ["transport", "logistics", "fleet", "delivery", "warehouse", "ट्रान्सपोर्ट", "वाहतूक"],
    "Finance & Co-operative": ["finance", "fintech", "bank", "credit", "society", "co-operative", "loan"],
}


def extract_slots_from_message(
    user_message: str,
    existing_slots: dict[str, str],
    last_asked_slot: str | None = None,
) -> dict[str, str]:
    slots = dict(existing_slots)
    text = user_message.strip()
    expanded = f"{text} {expand_cross_lingual_query(text)}".lower()

    # If the bot just asked a specific slot and the user answered concisely, record it cleanly
    if last_asked_slot and last_asked_slot not in slots and len(text) >= 2:
        if last_asked_slot == "expected_timeline":
            # Split timeline and optional budget if both mentioned
            budget_match = re.search(
                r"(\d[\d,\.]*\s*(?:k|lakh|lakhs|lac|cr|inr|rs|rupees|usd|\$|₹)|₹\s*\d[\d,\.]*)",
                text,
                re.I,
            )
            if budget_match:
                slots["budget_range"] = budget_match.group(0).strip()
            slots["expected_timeline"] = text[:160]
        elif last_asked_slot not in {"business_category"} or not any(
            kw in expanded for cat, kws in CATEGORY_KEYWORDS.items() for kw in kws
        ):
            slots[last_asked_slot] = text[:300]

    # Business category detection
    if "business_category" not in slots:
        for category, kws in CATEGORY_KEYWORDS.items():
            if any(kw in expanded for kw in kws):
                slots["business_category"] = category
                break

    # Business overview (capture rich initial description if missing)
    if "business_overview" not in slots and len(text.split()) >= 5:
        slots["business_overview"] = text[:280]

    # Desired solution detection (word boundaries prevent "ai" matching "email"/"retail")
    if "desired_solution" not in slots:
        sol_parts = []
        if re.search(r"\b(website|portal|web app|web application)\b|वेबसाइट", expanded):
            sol_parts.append("Websites & Mobile Apps")
        if re.search(r"\b(mobile app|android|ios|flutter)\b|अ‍ॅप|ऐप", expanded):
            sol_parts.append("Websites & Mobile Apps")
        if re.search(r"\b(software|erp|crm|billing|inventory)\b|सॉफ्टवेअर|सॉफ्टवेयर", expanded):
            sol_parts.append("Custom Business Software")
        if re.search(r"\b(ecommerce|e-commerce|online store|catalogue|catalog)\b|ई-कॉमर्स", expanded):
            sol_parts.append("E-Commerce & UPI Payments")
        if re.search(r"\b(ai|artificial intelligence|chatbot|rag|agent|automation)\b|चॅटबॉट|चैटबॉट", expanded):
            sol_parts.append("AI Solutions & Chatbots")
        if sol_parts:
            slots["desired_solution"] = ", ".join(dict.fromkeys(sol_parts))

    # Existing process
    if "existing_process" not in slots:
        proc_hits = [
            k for k in ["paper", "register", "excel", "spreadsheet", "manual", "phone call", "whatsapp", "notebook", "वह्या", "रजिस्टर", "कागज़"]
            if k in expanded
        ]
        if proc_hits:
            slots["existing_process"] = text[:220]

    # Current problems
    if "current_problems" not in slots:
        prob_hits = [
            k for k in ["problem", "issue", "delay", "mistake", "error", "slow", "manual", "missed", "hard", "difficult", "अडचण", "समस्या", "चूक", "गलती", "time consuming"]
            if k in expanded
        ]
        if prob_hits:
            slots["current_problems"] = text[:240]

    # Required features
    if "required_features" not in slots:
        feat_kws = [
            "billing", "invoice", "gst", "inventory", "stock", "order", "grading", "packing",
            "payment", "upi", "whatsapp", "booking", "appointment", "admission", "fee",
            "report", "dashboard", "tracking", "buyer", "credit", "catalogue", "login",
        ]
        found_feats = [f for f in feat_kws if f in expanded]
        if len(found_feats) >= 2:
            slots["required_features"] = ", ".join(dict.fromkeys(found_feats))

    # Expected users
    if "expected_users" not in slots:
        user_match = re.search(
            r"(\b\d+\s*(?:\+\s*)?(?:users|staff|employees|workers|people|members|admins|buyers|doctors|students|लोक|कर्मचारी|लोग)\b)",
            text,
            re.I,
        )
        if user_match:
            slots["expected_users"] = user_match.group(1)

    # Existing systems (word boundaries prevent "sap" matching "whatsapp")
    if "existing_systems" not in slots:
        sys_kws = ["tally", "excel", "zoho", "shopify", "wordpress", "sap", "none", "no software"]
        sys_hits = [k for k in sys_kws if re.search(rf"\b{re.escape(k)}\b", expanded)]
        if sys_hits:
            slots["existing_systems"] = ", ".join(dict.fromkeys(sys_hits))

    # Integrations
    if "required_integrations" not in slots:
        int_hits = [k for k in ["whatsapp", "upi", "razorpay", "stripe", "sms", "email", "tally", "erp", "gst", "google"] if k in expanded]
        if int_hits:
            slots["required_integrations"] = ", ".join(dict.fromkeys(int_hits))

    # Budget (optional)
    if "budget_range" not in slots:
        b_match = re.search(
            r"(?:budget|बजेट|बजट)\s*(?:is|around|of|:)?\s*([^\.,;\n]{3,40})",
            text,
            re.I,
        )
        if b_match:
            slots["budget_range"] = b_match.group(1).strip()

    # Timeline
    if "expected_timeline" not in slots:
        t_match = re.search(
            r"(\b\d+\s*(?:week|weeks|month|months|day|days)\b|urgent|immediately|next month|asap|लवकर|महिना|महीने)",
            text,
            re.I,
        )
        if t_match:
            slots["expected_timeline"] = t_match.group(0).strip()

    return slots


def missing_consultation_slots(slots: dict[str, str]) -> list[str]:
    ordered = [
        "business_category",
        "existing_process",
        "current_problems",
        "desired_solution",
        "required_features",
        "expected_users",
        "existing_systems",
        "required_integrations",
        "expected_timeline",
    ]
    return [s for s in ordered if not slots.get(s)]


def should_generate_brief(user_message: str, slots: dict[str, str]) -> bool:
    q = user_message.lower()
    explicit_req = any(
        phrase in q
        for phrase in [
            "generate brief", "project brief", "show brief", "summary", "create brief",
            "ready to review", "ब्रीफ तयार", "ब्रीफ दिखाएं", "सारांश",
        ]
    )
    if explicit_req and len(slots) >= 2:
        return True
    core_filled = sum(1 for s in CORE_REQUIRED_SLOTS if slots.get(s))
    return core_filled >= 4 and len(slots) >= 5


def build_project_brief(slots: dict[str, str]) -> ProjectBriefSchema:
    category = slots.get("business_category", "Business / Enterprise")
    solution = slots.get("desired_solution", "Custom Digital Software / Web Platform")
    overview = slots.get("business_overview") or f"{category} organization exploring digital transformation with GCS."
    problems = slots.get("current_problems") or (
        f"Manual operations ({slots.get('existing_process', 'spreadsheets / registers / phone coordination')}) causing operational overhead."
    )
    features_raw = slots.get("required_features", "Core workflow management, reporting dashboard, user access control")
    features = [f.strip().capitalize() for f in re.split(r"[,;\n]+", features_raw) if f.strip()]
    if not features:
        features = ["Core operational workflow automation", "Role-based dashboard & reporting"]

    integrations_raw = slots.get("required_integrations", "To be confirmed during discovery call (e.g., WhatsApp / UPI / Email)")
    integrations = [i.strip() for i in re.split(r"[,;\n]+", integrations_raw) if i.strip()]

    expected_users = slots.get("expected_users", "To be confirmed with client team")
    existing_sys = slots.get("existing_systems", "None specified / manual workflows")

    pending_questions = []
    for s in missing_consultation_slots(slots):
        if s in {"existing_systems", "required_integrations", "expected_timeline"}:
            pending_questions.append(SLOT_QUESTIONS[s]["en"])
    if not slots.get("budget_range"):
        pending_questions.append("Optional budget comfort range (if you wish to share during discovery).")

    tech_considerations = [
        "Clean web/mobile architecture with 100% client source code ownership upon completion (verified GCS policy).",
        f"Integration compatibility with existing tools: {existing_sys}.",
        "Role-based access control, encrypted HTTPS transport, and DPDP Act 2023 privacy-aligned data storage.",
        "Phased sprint delivery starting with the highest-impact workflow first.",
    ]

    confirmation_required = [
        "Exact project quotation / commercial pricing estimate (requires GCS discovery call).",
        f"Target timeline feasibility ({slots.get('expected_timeline', 'Not specified')}) pending technical scoping.",
        "Third-party gateway/messaging API fees (e.g., WhatsApp Business API, Razorpay/UPI, cloud hosting) if applicable.",
    ]

    solution_label = solution if solution.lower().startswith("custom ") else f"Custom {solution}"
    return ProjectBriefSchema(
        project_title=f"{solution} for {category}",
        customer_business_overview=overview,
        problem_statement=problems,
        proposed_solution=f"{solution_label} engineered by Godase Consultancy Services in phased sprints, tailored to {category} workflows with full source code ownership.",
        functional_requirements=features[:8],
        technical_considerations=tech_considerations,
        integrations=integrations[:6],
        expected_users=expected_users,
        budget_range=slots.get("budget_range"),
        pending_questions=pending_questions[:4],
        confirmation_required_items=confirmation_required,
        recommended_next_action=(
            "Review this Project Brief below. Once you confirm accuracy and grant consent, submit your enquiry so "
            "Sushant Godase and the GCS team can schedule your free discovery consultation call."
        ),
    )


def format_brief_message(brief: ProjectBriefSchema, language: str) -> str:
    reqs = "\n".join(f"- {r}" for r in brief.functional_requirements)
    tech = "\n".join(f"- {t}" for t in brief.technical_considerations[:3])
    confirms = "\n".join(f"- {c}" for c in brief.confirmation_required_items)
    ints = ", ".join(brief.integrations)
    if language == "mr":
        return (
            f"आपल्या माहितीवरून मी **संरचित प्रोजेक्ट ब्रीफ (Structured Project Brief)** तयार केला आहे:\n\n"
            f"**प्रोजेक्ट:** {brief.project_title}\n"
            f"**व्यवसाय आढावा:** {brief.customer_business_overview}\n"
            f"**समस्या:** {brief.problem_statement}\n"
            f"**प्रस्तावित उपाय:** {brief.proposed_solution}\n"
            f"**प्रमुख वैशिष्ट्ये:**\n{reqs}\n"
            f"**तांत्रिक बाबी:**\n{tech}\n"
            f"**इंटिग्रेशन्स:** {ints}\n"
            f"**अपेक्षित वापरकर्ते:** {brief.expected_users}\n\n"
            f"**GCS टीमकडून पुष्टी आवश्यक बाबी:**\n{confirms}\n\n"
            f"कृपया खालील प्रोजेक्ट ब्रीफ तपासा. सर्व माहिती योग्य असल्यास आपल्या संमतीसह चौकशी (Enquiry) सबमिट करा."
        )
    if language == "hi":
        return (
            f"आपकी जानकारी के आधार पर मैंने **संरचित प्रोजेक्ट ब्रीफ (Structured Project Brief)** तैयार किया है:\n\n"
            f"**प्रोजेक्ट:** {brief.project_title}\n"
            f"**व्यवसाय विवरण:** {brief.customer_business_overview}\n"
            f"**मुख्य समस्या:** {brief.problem_statement}\n"
            f"**प्रस्तावित समाधान:** {brief.proposed_solution}\n"
            f"**प्रमुख आवश्यकताएं:**\n{reqs}\n"
            f"**तकनीकी बिंदु:**\n{tech}\n"
            f"**इंटीग्रेशन्स:** {ints}\n"
            f"**अपेक्षित उपयोगकर्ता:** {brief.expected_users}\n\n"
            f"**GCS टीम द्वारा पुष्टि हेतु बिंदु:**\n{confirms}\n\n"
            f"कृपया नीचे दिए गए ब्रीफ की समीक्षा करें। सब सही होने पर अपनी सहमति के साथ अपनी इंक्वायरी सबमिट करें।"
        )
    return (
        f"I have prepared your **Structured Project Brief** for review:\n\n"
        f"**Project Title:** {brief.project_title}\n"
        f"**Business Overview:** {brief.customer_business_overview}\n"
        f"**Problem Statement:** {brief.problem_statement}\n"
        f"**Proposed Solution:** {brief.proposed_solution}\n"
        f"**Key Functional Requirements:**\n{reqs}\n"
        f"**Technical Considerations:**\n{tech}\n"
        f"**Integrations:** {ints}\n"
        f"**Expected Users:** {brief.expected_users}\n\n"
        f"**Items Requiring GCS Confirmation:**\n{confirms}\n\n"
        f"Please review the brief card below. When you're ready, provide consent and submit your contact details so the GCS team can follow up."
    )


def handle_consultation_turn(
    *,
    user_message: str,
    language: str,
    state: dict[str, Any],
) -> tuple[str, dict[str, Any], ConsultationProgressSchema, bool]:
    """
    Processes one turn of the AI Project Consultant workflow.
    Returns (assistant_reply, updated_state, progress_dto, request_lead_consent).
    """
    slots: dict[str, str] = dict(state.get("collected_fields") or {})
    last_asked = state.get("last_asked_slot")

    slots = extract_slots_from_message(user_message, slots, last_asked_slot=last_asked)
    missing = missing_consultation_slots(slots)

    if should_generate_brief(user_message, slots):
        brief = build_project_brief(slots)
        reply = format_brief_message(brief, language)
        new_state = {
            "active": True,
            "collected_fields": slots,
            "last_asked_slot": None,
            "ready_for_brief": True,
            "brief": brief.model_dump(),
        }
        progress = ConsultationProgressSchema(
            active=True,
            collected_fields=slots,
            missing_fields=missing,
            ready_for_brief=True,
            brief=brief,
            brief_reviewed=False,
        )
        return reply, new_state, progress, True

    # Ask next 1-2 uncollected conversational questions without overwhelming the user
    next_slot = missing[0] if missing else "expected_timeline"
    q_primary = SLOT_QUESTIONS[next_slot].get(language, SLOT_QUESTIONS[next_slot]["en"])

    cat = slots.get("business_category")
    scope_suffix = f" for your {cat} scope" if cat else ""
    ack_prefix = {
        "en": f"Got it—I've noted those project details{scope_suffix}.",
        "mr": "ठीक आहे—मी आपल्या व्यवसायाच्या प्रोजेक्टची ही माहिती नोंदवली आहे.",
        "hi": "समझ गया—मैंने आपके व्यवसाय प्रोजेक्ट की यह जानकारी नोट कर ली है।",
    }.get(language, "Got it—I've noted that down.")

    if len(slots) <= 1 and next_slot == "business_category":
        ack_prefix = {
            "en": "I'd be happy to help scope your project step by step.",
            "mr": "आपल्या प्रोजेक्टची गरज टप्प्याटप्प्याने समजून घेण्यात मला आनंद होईल.",
            "hi": "मैं चरण-दर-चरण आपके प्रोजेक्ट की आवश्यकताएं समझने में आपकी मदद करूंगा।",
        }.get(language, "I'd be happy to help scope your project step by step.")

    reply = f"{ack_prefix} {q_primary}"
    new_state = {
        "active": True,
        "collected_fields": slots,
        "last_asked_slot": next_slot,
        "ready_for_brief": False,
        "brief": state.get("brief"),
    }
    progress = ConsultationProgressSchema(
        active=True,
        collected_fields=slots,
        missing_fields=missing,
        ready_for_brief=False,
        brief=ProjectBriefSchema(**state["brief"]) if state.get("brief") else None,
        brief_reviewed=False,
    )
    return reply, new_state, progress, False
