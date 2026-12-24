import React, { useState } from "react";
import { CheckCircle2, ShieldCheck } from "lucide-react";
import type { LeadCreatePayload, ProjectBrief } from "@godase-ai/shared-types";

interface LeadConsentFormProps {
  sessionId: string;
  brief?: ProjectBrief | null;
  defaultCategory?: string;
  defaultService?: string;
  defaultDescription?: string;
  isDemo?: boolean;
  onSubmit: (payload: LeadCreatePayload) => Promise<{ id: string; priority: string }>;
  onCancel: () => void;
}

const SERVICE_OPTIONS = [
  "Websites & Mobile Apps",
  "Custom Business Software",
  "E-Commerce & UPI Payments",
  "AI Solutions & Chatbots",
  "Cloud & DevOps",
  "Cybersecurity",
  "IT Staffing & Dedicated Teams",
];

function resolveServiceOption(raw: string): string {
  const lower = raw.toLowerCase();
  if (SERVICE_OPTIONS.includes(raw)) return raw;
  if (lower.includes("ai") || lower.includes("chatbot") || lower.includes("rag")) {
    return "AI Solutions & Chatbots";
  }
  if (lower.includes("ecommerce") || lower.includes("e-commerce") || lower.includes("upi")) {
    return "E-Commerce & UPI Payments";
  }
  if (lower.includes("cloud") || lower.includes("aws") || lower.includes("devops")) {
    return "Cloud & DevOps";
  }
  if (lower.includes("cyber") || lower.includes("security")) {
    return "Cybersecurity";
  }
  if (lower.includes("staff") || lower.includes("team")) {
    return "IT Staffing & Dedicated Teams";
  }
  if (lower.includes("website") || lower.includes("mobile") || lower.includes("portal")) {
    return "Websites & Mobile Apps";
  }
  return "Custom Business Software";
}

export const LeadConsentForm: React.FC<LeadConsentFormProps> = ({
  sessionId,
  brief,
  defaultCategory = "",
  defaultService = "Custom Business Software",
  defaultDescription = "",
  isDemo = false,
  onSubmit,
  onCancel,
}) => {
  const [fullName, setFullName] = useState("");
  const [phone, setPhone] = useState("");
  const [email, setEmail] = useState("");
  const [businessCategory, setBusinessCategory] = useState(
    defaultCategory || (brief ? brief.customer_business_overview.slice(0, 80) : "")
  );
  const [interestedService, setInterestedService] = useState(() =>
    resolveServiceOption(defaultService)
  );
  const [projectDescription, setProjectDescription] = useState(
    defaultDescription || (brief ? brief.problem_statement : "")
  );

  React.useEffect(() => {
    if (!businessCategory && (defaultCategory || brief?.customer_business_overview)) {
      setBusinessCategory(defaultCategory || (brief?.customer_business_overview || "").slice(0, 80));
    }
    if (!projectDescription && (defaultDescription || brief?.problem_statement)) {
      setProjectDescription(defaultDescription || brief?.problem_statement || "");
    }
    if (defaultService) {
      setInterestedService(resolveServiceOption(defaultService));
    }
  }, [brief, defaultCategory, defaultDescription, defaultService, businessCategory, projectDescription]);
  const [budgetRange, setBudgetRange] = useState("");
  const [timeline, setTimeline] = useState("");
  const [consentGiven, setConsentGiven] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [receipt, setReceipt] = useState<{ id: string; priority: string } | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    if (!consentGiven) {
      setError("Please check the consent box before submitting your details.");
      return;
    }
    setSubmitting(true);
    try {
      const result = await onSubmit({
        session_id: sessionId,
        full_name: fullName,
        phone,
        email,
        business_category: businessCategory || "Business Inquiry",
        interested_service: interestedService,
        project_description: projectDescription || "Project consultation inquiry",
        project_brief: brief || null,
        budget_range: budgetRange || null,
        timeline: timeline || null,
        consent_given: true,
        consent_text:
          "I consent to Godase Consultancy Services storing these details to respond to my business enquiry in accordance with the Privacy Policy (DPDP Act 2023).",
        lead_source: brief ? "consultation_brief" : isDemo ? "demo_widget" : "widget",
        is_demo: isDemo,
      });
      setReceipt(result);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Could not save enquiry. Please verify inputs.");
    } finally {
      setSubmitting(false);
    }
  };

  if (receipt) {
    return (
      <div className="rounded-2xl border border-emerald-200 bg-emerald-50 p-3.5 text-xs text-emerald-950">
        <div className="flex items-center gap-1.5 font-bold text-emerald-800">
          <CheckCircle2 className="h-4 w-4" />
          <span>Enquiry Saved Successfully</span>
        </div>
        <p className="mt-1 leading-relaxed">
          Your enquiry reference <span className="font-mono font-bold">{receipt.id.slice(0, 8)}</span>{" "}
          (priority: <span className="uppercase font-semibold">{receipt.priority}</span>) has been saved
          for the Godase Consultancy Services team.
        </p>
        <button
          type="button"
          onClick={onCancel}
          className="mt-2 rounded-lg border border-emerald-300 bg-white px-2.5 py-1 text-[11px] font-semibold text-emerald-900 hover:bg-emerald-100"
        >
          Close Form
        </button>
      </div>
    );
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="space-y-2 rounded-2xl border border-[#DCE5E4] bg-white p-3.5 text-xs shadow-sm"
    >
      <div className="flex items-start gap-2 rounded-xl bg-[#E3F6F8] p-2.5 text-[11px] text-[#00606F]">
        <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-[#00798C]" />
        <p>
          <strong>Why we ask:</strong> Your contact details and project summary are used solely by the
          GCS team to review your requirements and contact you—never sold or used for spam (DPDP Act
          2023 aligned).
        </p>
      </div>

      <div className="grid grid-cols-1 gap-2">
        <input
          type="text"
          required
          aria-required="true"
          minLength={2}
          value={fullName}
          onChange={(e) => setFullName(e.target.value)}
          placeholder="Your Full Name *"
          aria-label="Full Name"
          className="rounded-lg border border-[#DCE5E4] px-2.5 py-1.5 text-xs focus:border-[#00798C] focus:outline-none"
        />
        <input
          type="tel"
          required
          aria-required="true"
          minLength={7}
          value={phone}
          onChange={(e) => setPhone(e.target.value)}
          placeholder="Phone / WhatsApp Number *"
          aria-label="Phone Number"
          className="rounded-lg border border-[#DCE5E4] px-2.5 py-1.5 text-xs focus:border-[#00798C] focus:outline-none"
        />
        <input
          type="email"
          required
          aria-required="true"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          placeholder="Work Email Address *"
          aria-label="Email Address"
          className="rounded-lg border border-[#DCE5E4] px-2.5 py-1.5 text-xs focus:border-[#00798C] focus:outline-none"
        />
        <input
          type="text"
          required
          aria-required="true"
          value={businessCategory}
          onChange={(e) => setBusinessCategory(e.target.value)}
          placeholder="Business Category (e.g., Agriculture, Retail) *"
          aria-label="Business Category"
          className="rounded-lg border border-[#DCE5E4] px-2.5 py-1.5 text-xs focus:border-[#00798C] focus:outline-none"
        />
        <select
          value={interestedService}
          onChange={(e) => setInterestedService(e.target.value)}
          aria-label="Interested Service"
          className="rounded-lg border border-[#DCE5E4] bg-white px-2.5 py-1.5 text-xs focus:border-[#00798C] focus:outline-none"
        >
          <option value="Websites & Mobile Apps">Websites & Mobile Apps</option>
          <option value="Custom Business Software">Custom Business Software (ERP/CRM/Billing)</option>
          <option value="E-Commerce & UPI Payments">E-Commerce & UPI Payments</option>
          <option value="AI Solutions & Chatbots">AI Solutions & Chatbots</option>
          <option value="Cloud & DevOps">Cloud & DevOps</option>
          <option value="Cybersecurity">Cybersecurity</option>
          <option value="IT Staffing & Dedicated Teams">IT Staffing & Dedicated Teams</option>
        </select>
        <textarea
          required
          minLength={5}
          rows={2}
          value={projectDescription}
          onChange={(e) => setProjectDescription(e.target.value)}
          placeholder="Brief description of your requirement *"
          aria-label="Project Description"
          className="rounded-lg border border-[#DCE5E4] px-2.5 py-1.5 text-xs focus:border-[#00798C] focus:outline-none"
        />
        <div className="grid grid-cols-2 gap-2">
          <input
            type="text"
            value={budgetRange}
            onChange={(e) => setBudgetRange(e.target.value)}
            placeholder="Budget (optional)"
            aria-label="Budget Range"
            className="rounded-lg border border-[#DCE5E4] px-2.5 py-1.5 text-xs focus:border-[#00798C] focus:outline-none"
          />
          <input
            type="text"
            value={timeline}
            onChange={(e) => setTimeline(e.target.value)}
            placeholder="Timeline (optional)"
            aria-label="Expected Timeline"
            className="rounded-lg border border-[#DCE5E4] px-2.5 py-1.5 text-xs focus:border-[#00798C] focus:outline-none"
          />
        </div>
      </div>

      <label className="flex items-start gap-2 pt-1 text-[11px] text-[#50504C]">
        <input
          type="checkbox"
          checked={consentGiven}
          onChange={(e) => setConsentGiven(e.target.checked)}
          className="mt-0.5 accent-[#00798C]"
        />
        <span>
          I explicitly consent to Godase Consultancy Services storing my details to respond to this
          enquiry.
        </span>
      </label>

      {error && <p className="rounded-lg bg-red-50 px-2.5 py-1.5 text-[11px] text-red-700">{error}</p>}

      <div className="flex items-center gap-2 pt-1">
        <button
          type="submit"
          disabled={submitting}
          className="flex-1 rounded-xl bg-[#00798C] px-3 py-2 text-xs font-bold text-white transition hover:bg-[#00606F] disabled:opacity-60"
        >
          {submitting ? "Submitting..." : "Submit Enquiry"}
        </button>
        <button
          type="button"
          onClick={onCancel}
          className="rounded-xl border border-[#DCE5E4] px-3 py-2 text-xs font-semibold text-[#50504C] hover:bg-[#F4F4F6]"
        >
          Cancel
        </button>
      </div>
    </form>
  );
};
