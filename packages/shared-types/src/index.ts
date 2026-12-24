export type SupportedLanguage = "en" | "mr" | "hi";

export type IntentType =
  | "company_information"
  | "service_inquiry"
  | "solution_discovery"
  | "project_consultation"
  | "pricing_inquiry"
  | "lead_generation"
  | "human_support"
  | "general_query"
  | "out_of_scope";

export type LeadPriority = "high" | "medium" | "low";

export type LeadStatus =
  | "new"
  | "contacted"
  | "qualified"
  | "in_discussion"
  | "converted"
  | "closed"
  | "not_interested";

export type HandoffStatus =
  | "pending"
  | "assigned"
  | "in_progress"
  | "resolved"
  | "cancelled";

export type AdminRole =
  | "super_admin"
  | "manager"
  | "support_agent"
  | "knowledge_manager";

export interface SourceReference {
  document_id: string;
  title: string;
  source_url: string;
  category: string;
  verification_status: string;
  score?: number;
}

export interface ProjectBrief {
  project_title: string;
  customer_business_overview: string;
  problem_statement: string;
  proposed_solution: string;
  functional_requirements: string[];
  technical_considerations: string[];
  integrations: string[];
  expected_users: string;
  budget_range?: string | null;
  pending_questions: string[];
  confirmation_required_items: string[];
  recommended_next_action: string;
}

export interface ConsultationProgress {
  active: boolean;
  collected_fields: Record<string, string>;
  missing_fields: string[];
  ready_for_brief: boolean;
  brief?: ProjectBrief | null;
  brief_reviewed?: boolean;
}

export interface WidgetConfig {
  chatbot_name: string;
  tagline: string;
  brand_colors: {
    primary: string;
    primary_dark: string;
    accent: string;
    ink: string;
    surface: string;
  };
  welcome_messages: Record<SupportedLanguage, string>;
  suggested_questions: Record<SupportedLanguage, string[]>;
  supported_languages: SupportedLanguage[];
  prototype_disclaimer: string;
}

export interface ChatMessageDTO {
  id: string;
  session_id: string;
  role: "user" | "assistant" | "system";
  content: string;
  detected_language?: SupportedLanguage;
  intent?: IntentType;
  confidence_score?: number;
  sources?: SourceReference[];
  provider_used?: string;
  latency_ms?: number;
  created_at: string;
}

export interface ChatResponseDTO {
  request_id: string;
  session_id: string;
  message: ChatMessageDTO;
  suggested_actions: string[];
  consultation?: ConsultationProgress | null;
  handoff_recommended: boolean;
  handoff_reason?: string | null;
  request_lead_consent: boolean;
}

export interface LeadCreatePayload {
  session_id?: string;
  full_name: string;
  phone: string;
  email: string;
  business_category: string;
  interested_service: string;
  project_description: string;
  project_brief?: ProjectBrief | null;
  budget_range?: string | null;
  timeline?: string | null;
  consent_given: boolean;
  consent_text?: string;
  lead_source?: string;
  is_demo?: boolean;
}
