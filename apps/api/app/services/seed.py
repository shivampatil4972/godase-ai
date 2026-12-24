from datetime import datetime, timedelta, timezone
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import hash_password, sha256_text
from app.models.entities import (
    AdminUser,
    ChatMessage,
    ChatSession,
    FAQ,
    HandoffRequest,
    Lead,
    Service,
    SystemSetting,
)
from app.rag.pipeline import sync_markdown_knowledge_base

DEFAULT_WIDGET_CONFIG = {
    "chatbot_name": "GODASE AI",
    "tagline": "Your Business. Understood.",
    "brand_colors": {
        "primary": "#00798C",
        "primary_dark": "#00606F",
        "accent": "#FCC53D",
        "ink": "#141413",
        "surface": "#F4F4F6",
    },
    "welcome_messages": {
        "en": (
            "Hello! Welcome to Godase Consultancy Services.\n\n"
            "I'm GODASE AI, your intelligent business assistant.\n\n"
            "I can help you explore our services, understand suitable technology solutions and discuss your project requirements.\n\n"
            "How can I assist you today?"
        ),
        "mr": (
            "नमस्कार! Godase Consultancy Services मध्ये आपले स्वागत आहे.\n\n"
            "मी GODASE AI, आपला बुद्धिमान डिजिटल सहाय्यक आहे.\n\n"
            "आमच्या सेवा, तंत्रज्ञानविषयक उपाय आणि आपल्या प्रोजेक्टच्या गरजांबद्दल माहिती मिळवण्यासाठी मी आपली मदत करू शकतो.\n\n"
            "मी आपली कशी मदत करू?"
        ),
        "hi": (
            "नमस्ते! Godase Consultancy Services में आपका स्वागत है।\n\n"
            "मैं GODASE AI, आपका बुद्धिमान डिजिटल सहायक हूँ।\n\n"
            "मैं आपको हमारी सेवाओं, तकनीकी समाधानों और आपके प्रोजेक्ट की आवश्यकताओं को समझने में मदद कर सकता हूँ।\n\n"
            "मैं आपकी कैसे सहायता कर सकता हूँ?"
        ),
    },
    "suggested_questions": {
        "en": [
            "What services does Godase Consultancy offer?",
            "I want to build a business website.",
            "I need custom business software.",
            "I want an AI-powered solution.",
            "I want to discuss a project.",
            "I want to contact the team.",
        ],
        "mr": [
            "Godase Consultancy Services कोणत्या सेवा देते?",
            "मला व्यवसायासाठी वेबसाइट बनवायची आहे.",
            "मला कस्टम बिझनेस सॉफ्टवेअर हवे आहे.",
            "मला AI आधारित सोल्यूशन हवे आहे.",
            "मला एका प्रोजेक्टबद्दल चर्चा करायची आहे.",
            "मला टीमशी संपर्क साधायचा आहे.",
        ],
        "hi": [
            "Godase Consultancy Services कौन-सी सेवाएं देती है?",
            "मुझे अपने व्यवसाय के लिए वेबसाइट बनवानी है।",
            "मुझे कस्टम बिज़नेस सॉफ्टवेयर चाहिए।",
            "मुझे AI आधारित समाधान चाहिए।",
            "मैं एक प्रोजेक्ट पर चर्चा करना चाहता हूँ।",
            "मैं टीम से संपर्क करना चाहता हूँ।",
        ],
    },
    "supported_languages": ["en", "mr", "hi"],
    "prototype_disclaimer": "GODASE AI Prototype — Grounded in public GCS data. Not an official contractual quote.",
}

VERIFIED_SERVICES = [
    {
        "slug": "web-mobile",
        "name": "Websites & Mobile Apps",
        "category": "Web & Mobile Engineering",
        "summary": "Fast business websites, custom web apps, native iOS (Swift) & Android (Kotlin), and cross-platform Flutter apps with 100% source code ownership.",
        "capabilities": ["Business Websites", "Web Applications", "iOS & Android Apps", "Cross-Platform (Flutter)"],
        "target_segments": ["Startups", "Local Businesses", "Enterprises", "Growers & Clinics"],
        "source_url": "https://www.godaseconsultancy.com/services/web-mobile",
    },
    {
        "slug": "custom-software",
        "name": "Custom Business Software",
        "category": "Enterprise Software",
        "summary": "Tailored ERP, CRM, billing, GST invoicing, inventory, and workflow automation replacing spreadsheets and paper registers.",
        "capabilities": ["Custom ERP", "Enterprise CRM", "Supply Chain & Inventory", "Distributed Microservices"],
        "target_segments": ["Agri Traders", "Manufacturers", "Distributors", "Co-operatives"],
        "source_url": "https://www.godaseconsultancy.com/services/custom-software",
    },
    {
        "slug": "ecommerce",
        "name": "E-Commerce & UPI Payments",
        "category": "E-Commerce & Retail",
        "summary": "D2C storefronts, B2B wholesale portals, multi-vendor marketplaces, and headless commerce with UPI checkout and delivery tracking.",
        "capabilities": ["D2C Storefronts", "B2B Wholesale Commerce", "Multi-Vendor Marketplaces", "Headless Commerce"],
        "target_segments": ["Retail Brands", "Wholesale Traders", "Exporters"],
        "source_url": "https://www.godaseconsultancy.com/services/ecommerce",
    },
    {
        "slug": "ai-data",
        "name": "AI Solutions & Chatbots",
        "category": "AI & Data Intelligence",
        "summary": "Private, grounded AI chatbots, RAG knowledge assistants, AI agents, support/sales automation, and voice assistants built on your verified data.",
        "capabilities": ["AI Chatbots", "RAG Development", "Enterprise Knowledge Assistants", "AI Agents & Automation"],
        "target_segments": ["Customer Support", "Sales Teams", "Healthcare", "Education"],
        "source_url": "https://www.godaseconsultancy.com/services/ai-data",
    },
    {
        "slug": "cloud-infrastructure",
        "name": "Cloud & DevOps",
        "category": "Cloud Infrastructure",
        "summary": "Secure hosting, migration, Kubernetes orchestration, Terraform IaC, backups, and monitoring across AWS, Azure, and Google Cloud.",
        "capabilities": ["AWS Cloud Architecture", "Kubernetes & DevOps", "Terraform IaC", "Monitoring & Backups"],
        "target_segments": ["SaaS Companies", "Enterprises", "FinTech"],
        "source_url": "https://www.godaseconsultancy.com/services/cloud-infrastructure",
    },
    {
        "slug": "cybersecurity",
        "name": "Cybersecurity",
        "category": "Security & Compliance",
        "summary": "Penetration testing (VAPT), Zero-Trust access architecture, managed SOC telemetry, and ISO 27001 / SOC 2 readiness.",
        "capabilities": ["Penetration Testing (VAPT)", "Zero-Trust Architecture", "24/7 SOC Telemetry", "Compliance Readiness"],
        "target_segments": ["FinTech", "Healthcare", "Regulated Enterprises"],
        "source_url": "https://www.godaseconsultancy.com/services/cybersecurity",
    },
    {
        "slug": "it-staffing",
        "name": "IT Staffing & Dedicated Teams",
        "category": "Engineering Capacity",
        "summary": "Dedicated agile squads and senior full-stack or mobile engineers on flexible monthly terms with immediate client IP ownership.",
        "capabilities": ["Dedicated Engineering Squads", "Senior Full-Stack Developers", "Senior Mobile Engineers"],
        "target_segments": ["IT Teams", "Funded Startups", "Digital Agencies"],
        "source_url": "https://www.godaseconsultancy.com/services/it-staffing",
    },
]

VERIFIED_FAQS = [
    {
        "question": "What does Godase Consultancy Services (GCS) do?",
        "answer": "GCS designs and builds websites, mobile apps (iOS, Android, Flutter), custom business software (ERP, CRM, billing), e-commerce stores with UPI, AI chatbots and RAG solutions, cloud hosting, cybersecurity audits, and IT staffing.",
        "language": "en",
        "category": "services",
        "source_url": "https://www.godaseconsultancy.com/",
        "display_order": 1,
    },
    {
        "question": "Who owns the source code on custom projects?",
        "answer": "Clients receive 100% ownership of the source code, designs, and data on every custom project, with no vendor lock-in.",
        "language": "en",
        "category": "ownership",
        "source_url": "https://www.godaseconsultancy.com/terms",
        "display_order": 2,
    },
    {
        "question": "Can you build a website or order software for pomegranate businesses in Sangola?",
        "answer": "Yes. GCS builds produce showcase websites, enquiry/WhatsApp buttons, and simple grading, packing, billing, and buyer-tracking software for Sangola pomegranate growers, exporters, and traders.",
        "language": "en",
        "category": "locations",
        "source_url": "https://www.godaseconsultancy.com/locations/sangola",
        "display_order": 3,
    },
    {
        "question": "सांगोला येथील डाळिंब व्यवसाय किंवा दुकानासाठी तुम्ही वेबसाइट आणि सॉफ्टवेअर बनवता का?",
        "answer": "होय. सांगोला येथील डाळिंब उत्पादक, निर्यातदार, कृषी व्यापारी व स्थानिक व्यवसायांसाठी GCS वेबसाइट्स, ऑर्डर/ग्रेडिंग/पॅकिंग नोंदी, बिलिंग व WhatsApp/UPI प्रणाली तयार करते. काम सुरू करण्यापूर्वी आपण मराठीत संपूर्ण चर्चा करू शकता.",
        "language": "mr",
        "category": "locations",
        "source_url": "https://www.godaseconsultancy.com/locations/sangola",
        "display_order": 4,
    },
    {
        "question": "क्या हम अपनी प्रोजेक्ट की जानकारी हिंदी या मराठी में समझा सकते हैं?",
        "answer": "हाँ, बिल्कुल। आप Godase Consultancy Services के साथ अपनी आवश्यकताओं पर हिंदी, मराठी या अंग्रेजी में बात कर सकते हैं, और टीम सरल शब्दों में स्पष्ट योजना तैयार करती है।",
        "language": "hi",
        "category": "company",
        "source_url": "https://www.godaseconsultancy.com/locations",
        "display_order": 5,
    },
]


def resolve_kb_root() -> Path:
    for parent in Path(__file__).resolve().parents:
        candidate = parent / "knowledge_base"
        if candidate.exists():
            return candidate
    for fallback in (Path("/app/knowledge_base"), Path.cwd() / "knowledge_base"):
        if fallback.exists():
            return fallback
    return Path.cwd() / "knowledge_base"


def bootstrap_system_data(db: Session, *, seed_demo_samples: bool = False) -> None:
    settings = get_settings()

    # 1. Bootstrap Super Admin if zero admin users exist
    existing_admin = db.scalar(select(AdminUser).limit(1))
    if not existing_admin:
        db.add(
            AdminUser(
                email=settings.bootstrap_admin_email.lower(),
                full_name=settings.bootstrap_admin_name,
                password_hash=hash_password(settings.bootstrap_admin_password),
                role="super_admin",
                is_active=True,
            )
        )
        db.commit()

    # 2. Default system settings
    if not db.get(SystemSetting, "widget_config"):
        db.add(SystemSetting(key="widget_config", value=DEFAULT_WIDGET_CONFIG))
    if not db.get(SystemSetting, "ai_provider"):
        db.add(SystemSetting(key="ai_provider", value={"provider": settings.ai_provider}))
    if not db.get(SystemSetting, "retention_policy"):
        db.add(
            SystemSetting(
                key="retention_policy",
                value={
                    "retention_days_analytics": settings.retention_days_analytics,
                    "retention_days_leads_chats": settings.retention_days_leads_chats,
                },
            )
        )
    if not db.get(SystemSetting, "widget_security"):
        db.add(
            SystemSetting(
                key="widget_security",
                value={"allowed_origins": settings.widget_allowed_origins},
            )
        )
    db.commit()

    # 3. Verified Services catalog
    for svc in VERIFIED_SERVICES:
        if not db.scalar(select(Service).where(Service.slug == svc["slug"])):
            db.add(Service(**svc))
    db.commit()

    # 4. Initial published FAQs
    if not db.scalar(select(FAQ).limit(1)):
        for faq in VERIFIED_FAQS:
            db.add(FAQ(**faq))
        db.commit()

    # 5. Sync verified knowledge_base/ Markdown corpus
    kb_root = resolve_kb_root()
    sync_markdown_knowledge_base(db, kb_root)

    # 6. Optional clearly labeled synthetic demo records (strictly is_demo=True)
    if seed_demo_samples and not db.scalar(select(ChatSession).where(ChatSession.is_demo.is_(True)).limit(1)):
        _seed_synthetic_demo_records(db)


def _seed_synthetic_demo_records(db: Session) -> None:
    now = datetime.now(timezone.utc)
    demo_session = ChatSession(
        visitor_id="demo-visitor-sangola-01",
        language="mr",
        preferred_language="mr",
        origin="http://localhost:8080/demo",
        conversation_summary="[DEMO SAMPLE] Sangola pomegranate export & grading tracking enquiry.",
        consultation_state={
            "active": True,
            "collected_fields": {
                "business_category": "Agriculture / Pomegranate Export (DEMO)",
                "desired_solution": "Order, Grading & Buyer Portal",
                "expected_users": "12 staff and 40 wholesale buyers",
            },
            "ready_for_brief": True,
        },
        is_demo=True,
        retention_expires_at=now + timedelta(days=90),
    )
    db.add(demo_session)
    db.flush()

    db.add_all(
        [
            ChatMessage(
                session_id=demo_session.id,
                role="user",
                content="[SYNTHETIC DEMO] मला सांगोला येथील डाळिंब निर्यात व्यवसायासाठी ऑर्डर आणि पॅकिंग सॉफ्टवेअर हवे आहे.",
                detected_language="mr",
                intent="project_consultation",
                confidence_score=0.92,
                provider_used="demo_seed",
            ),
            ChatMessage(
                session_id=demo_session.id,
                role="assistant",
                content="[SYNTHETIC DEMO] नक्कीच! सांगोला येथील डाळिंब व्यवसायासाठी ऑर्डर, ग्रेडिंग, पॅकिंग आणि ग्राहक नोंदींचे सॉफ्टवेअर तयार करता येते.",
                detected_language="mr",
                intent="project_consultation",
                confidence_score=0.94,
                provider_used="local_grounded",
            ),
        ]
    )

    demo_lead = Lead(
        session_id=demo_session.id,
        full_name="Demo Sample — Ramesh Patil",
        phone="+919000000001",
        email="demo.sample@example.invalid",
        business_category="Agriculture / Pomegranate Export (DEMO)",
        interested_service="Custom Business Software",
        project_description="[SYNTHETIC DEMO RECORD] Grading, packing, buyer ledger, and WhatsApp dispatch alerts for pomegranate trading.",
        project_brief={
            "project_title": "[DEMO] Pomegranate Grading & Order Portal",
            "customer_business_overview": "Synthetic sample pomegranate grower & trader in Sangola.",
            "problem_statement": "Manual registers and phone calls cause grading and payment tracking delays.",
            "proposed_solution": "Web + mobile order, grading, packing, and buyer ledger system.",
            "functional_requirements": ["Lot grading & box count logs", "Buyer balance & UPI receipts", "WhatsApp dispatch alerts"],
            "technical_considerations": ["100% source code ownership", "Mobile-friendly UI for low bandwidth"],
            "integrations": ["WhatsApp Business", "UPI"],
            "expected_users": "12 staff and 40 buyers",
            "pending_questions": ["Confirm multi-season archive duration"],
            "confirmation_required_items": ["Exact project quotation requires GCS consultation"],
            "recommended_next_action": "Synthetic demo record for showcase only.",
        },
        consent_given=True,
        consent_text="Synthetic demo consent record.",
        priority="high",
        priority_reason="HIGH: [SYNTHETIC DEMO] Active project consultation with structured brief.",
        status="qualified",
        lead_source="demo_seed",
        dedup_hash=sha256_text("demo.sample@example.invalid|919000000001|custom business software"),
        is_demo=True,
        retention_expires_at=now + timedelta(days=90),
    )
    db.add(demo_lead)
    db.flush()

    db.add(
        HandoffRequest(
            session_id=demo_session.id,
            lead_id=demo_lead.id,
            trigger_type="pricing_quote",
            reason="[SYNTHETIC DEMO] Visitor requested pricing estimate after project brief generation.",
            conversation_summary="[SYNTHETIC DEMO] Sangola pomegranate export software scope gathered.",
            customer_contact={"name": "Demo Sample — Ramesh Patil", "email": "demo.sample@example.invalid"},
            status="pending",
            notification_dispatched=False,
            is_demo=True,
        )
    )
    db.commit()
