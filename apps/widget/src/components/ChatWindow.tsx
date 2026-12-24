import React, { useEffect, useRef } from "react";
import {
  AlertCircle,
  ClipboardCheck,
  FileCheck2,
  Headphones,
  Layers,
  PhoneCall,
  RefreshCw,
} from "lucide-react";
import type {
  ChatMessageDTO,
  ConsultationProgress,
  LeadCreatePayload,
  SupportedLanguage,
} from "@godase-ai/shared-types";
import { ChatHeader } from "./ChatHeader";
import { ChatInput } from "./ChatInput";
import { LeadConsentForm } from "./LeadConsentForm";
import { MessageList } from "./MessageList";
import { ProjectBriefCard } from "./ProjectBriefCard";
import { QuickReplies } from "./QuickReplies";

interface ChatWindowProps {
  chatbotName: string;
  tagline: string;
  disclaimer?: string;
  sessionId: string;
  language: SupportedLanguage;
  supportedLanguages: SupportedLanguage[];
  messages: ChatMessageDTO[];
  suggestedQuestions: string[];
  suggestedActions: string[];
  isLoadingSession: boolean;
  isSending: boolean;
  streamingContent: string;
  errorMessage: string | null;
  consultation: ConsultationProgress | null;
  showBriefReview: boolean;
  briefReviewed: boolean;
  showLeadForm: boolean;
  handoffRecommended: boolean;
  handoffReceipt: { id: string; notification_dispatched: boolean } | null;
  isDemo: boolean;
  isMaximized: boolean;
  onLanguageChange: (lang: SupportedLanguage) => void;
  onSendMessage: (text: string) => void;
  onRetryLast: () => void;
  onReset: () => void;
  onToggleMaximize: () => void;
  onClose: () => void;
  onRate: (messageId: string, rating: "up" | "down") => void;
  onApproveBrief: () => void;
  onToggleLeadForm: () => void;
  onSubmitLead: (payload: LeadCreatePayload) => Promise<{ id: string; priority: string }>;
  onDismissLeadForm: () => void;
  onRequestHandoff: () => void;
}

const STARTER_LABELS: Record<SupportedLanguage, string> = {
  en: "Quick Start Topics",
  mr: "त्वरित विषय निवडा",
  hi: "त्वरित विषय चुनें",
};

const NEXT_STEP_LABELS: Record<SupportedLanguage, string> = {
  en: "Suggested Next Steps",
  mr: "पुढील सुचवलेले पर्याय",
  hi: "सुझाए गए अगले कदम",
};

const FIELD_LABELS: Record<string, string> = {
  business_category: "Industry",
  business_overview: "Overview",
  existing_process: "Current Process",
  current_problems: "Pain Points",
  desired_solution: "Target Solution",
  required_features: "Features",
  expected_users: "Users",
  existing_systems: "Existing Tools",
  integrations: "Integrations",
  budget_range: "Budget",
  timeline: "Timeline",
};

export const ChatWindow: React.FC<ChatWindowProps> = ({
  chatbotName,
  tagline,
  disclaimer = "GODASE AI Prototype • Grounded in verified GCS data",
  sessionId,
  language,
  supportedLanguages,
  messages,
  suggestedQuestions,
  suggestedActions,
  isLoadingSession,
  isSending,
  streamingContent,
  errorMessage,
  consultation,
  showBriefReview,
  briefReviewed,
  showLeadForm,
  handoffRecommended,
  handoffReceipt,
  isDemo,
  isMaximized,
  onLanguageChange,
  onSendMessage,
  onRetryLast,
  onReset,
  onToggleMaximize,
  onClose,
  onRate,
  onApproveBrief,
  onToggleLeadForm,
  onSubmitLead,
  onDismissLeadForm,
  onRequestHandoff,
}) => {
  const showStarterReplies = messages.length <= 1 && suggestedQuestions.length > 0;
  const showDynamicActions =
    messages.length > 1 &&
    suggestedActions.length > 0 &&
    !isSending &&
    !showLeadForm;

  const collectedEntries = Object.entries(consultation?.collected_fields || {}).filter(
    ([, val]) => Boolean(val && String(val).trim())
  );
  const discoveryPct = Math.min(100, Math.round((collectedEntries.length / 5) * 100));
  const briefAnchorRef = useRef<HTMLDivElement>(null);
  const leadFormAnchorRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (showLeadForm && leadFormAnchorRef.current) {
      leadFormAnchorRef.current.scrollIntoView?.({ behavior: "smooth", block: "start" });
    }
  }, [showLeadForm]);

  useEffect(() => {
    if (showBriefReview && consultation?.ready_for_brief && !showLeadForm && briefAnchorRef.current) {
      briefAnchorRef.current.scrollIntoView?.({ behavior: "smooth", block: "start" });
    }
  }, [showBriefReview, consultation?.ready_for_brief, showLeadForm]);

  return (
    <section
      role="dialog"
      aria-label={`${chatbotName} chat window`}
      className={`gcs-window flex flex-col overflow-hidden transition-all duration-200 ${
        isMaximized
          ? "h-[min(calc(100vh-76px),800px)] w-[min(calc(100vw-24px),600px)]"
          : "h-[min(calc(100vh-88px),680px)] w-[min(calc(100vw-24px),432px)]"
      }`}
    >
      <ChatHeader
        chatbotName={chatbotName}
        tagline={tagline}
        language={language}
        supportedLanguages={supportedLanguages}
        isMaximized={isMaximized}
        onLanguageChange={onLanguageChange}
        onReset={onReset}
        onToggleMaximize={onToggleMaximize}
        onClose={onClose}
      />

      {consultation?.active && !showBriefReview && (
        <div className="shrink-0 border-b border-[#D6E6E9] bg-[#E6F5F7] px-3.5 py-2">
          <div className="flex items-center justify-between gap-2 text-[11px]">
            <span className="inline-flex items-center gap-1.5 font-bold text-[#005B69]">
              <Layers className="h-3.5 w-3.5 text-[#00798C]" />
              <span>Project Discovery ({collectedEntries.length} captured)</span>
            </span>
            <button
              type="button"
              disabled={isSending}
              onClick={() => onSendMessage("Generate my structured project brief")}
              className="inline-flex cursor-pointer items-center gap-1 rounded-full bg-[#00798C] px-2.5 py-0.5 text-[10.5px] font-bold text-white transition hover:bg-[#005B69] disabled:opacity-50"
            >
              <FileCheck2 className="h-3 w-3" />
              <span>Generate Brief</span>
            </button>
          </div>
          <div className="mt-1.5 h-1.5 w-full overflow-hidden rounded-full bg-white/80">
            <div
              className="h-full rounded-full bg-[#00798C] transition-all duration-300"
              style={{ width: `${Math.max(15, discoveryPct)}%` }}
            />
          </div>
          {collectedEntries.length > 0 && (
            <div className="mt-1.5 flex flex-wrap gap-1">
              {collectedEntries.slice(0, 5).map(([k]) => (
                <span
                  key={k}
                  className="rounded-md bg-white/90 px-1.5 py-0.5 text-[9.5px] font-semibold text-[#005B69]"
                >
                  ✓ {FIELD_LABELS[k] || k}
                </span>
              ))}
            </div>
          )}
        </div>
      )}

      {isLoadingSession ? (
        <div className="flex flex-1 flex-col items-center justify-center gap-2 bg-[#F5F7F8] p-6 text-sm font-medium text-[#5A6B6F]">
          <div className="flex items-center gap-1.5">
            <span className="gcs-dot-1 h-2.5 w-2.5 rounded-full bg-[#00798C]" />
            <span className="gcs-dot-2 h-2.5 w-2.5 rounded-full bg-[#00A5BE]" />
            <span className="gcs-dot-3 h-2.5 w-2.5 rounded-full bg-[#FCC53D]" />
          </div>
          <span>Connecting to GODASE AI...</span>
        </div>
      ) : (
        <MessageList
          messages={messages}
          isTyping={isSending}
          streamingContent={streamingContent}
          onRate={onRate}
        >
          {showStarterReplies && (
            <div className="rounded-2xl border border-[#DCE8EA] bg-white/85 p-3">
              <QuickReplies
                label={STARTER_LABELS[language]}
                questions={suggestedQuestions}
                onSelect={onSendMessage}
                disabled={isSending}
              />
            </div>
          )}

          {consultation?.ready_for_brief && consultation.brief && showBriefReview && (
            <div ref={briefAnchorRef} className="scroll-mt-2">
              <ProjectBriefCard
                brief={consultation.brief}
                reviewed={briefReviewed || showLeadForm}
                onApproveForSubmission={onApproveBrief}
              />
            </div>
          )}

          {showLeadForm && sessionId && (
            <div ref={leadFormAnchorRef} className="scroll-mt-2">
              <LeadConsentForm
                sessionId={sessionId}
                brief={consultation?.brief}
                defaultCategory={consultation?.collected_fields?.business_category || ""}
                defaultService={consultation?.collected_fields?.desired_solution || "Custom Business Software"}
                isDemo={isDemo}
                onSubmit={onSubmitLead}
                onCancel={onDismissLeadForm}
              />
            </div>
          )}

          {handoffRecommended && !handoffReceipt && (
            <div
              className="flex flex-wrap items-center justify-between gap-2 rounded-2xl border border-[#FCC53D]/70 bg-[#FFFBEB] px-3.5 py-2.5 text-xs"
              style={{ boxShadow: "0 2px 8px rgba(15, 35, 39, 0.05)" }}
            >
              <span className="font-semibold text-[#141413]">
                Connect with a GCS human consultant for detailed review?
              </span>
              <button
                type="button"
                onClick={onRequestHandoff}
                className="inline-flex shrink-0 cursor-pointer items-center gap-1.5 rounded-full bg-[#FCC53D] px-3 py-1.5 text-[11px] font-bold text-[#141413] transition hover:bg-[#DE9C32]"
              >
                <PhoneCall className="h-3 w-3" />
                <span>Request Handoff</span>
              </button>
            </div>
          )}

          {handoffReceipt && (
            <div className="rounded-2xl border border-[#00798C]/30 bg-[#E6F5F7] px-3.5 py-2.5 text-xs text-[#005B69]">
              <strong>Escalation Logged</strong> (Ref:{" "}
              <span className="font-mono font-bold">{handoffReceipt.id.slice(0, 8)}</span>). Your
              conversation summary is queued for the GCS team.
              {!handoffReceipt.notification_dispatched && (
                <span>
                  {" "}
                  For direct contact, reach{" "}
                  <a href="mailto:info@godaseconsultancy.com" className="font-semibold underline">
                    info@godaseconsultancy.com
                  </a>{" "}
                  or +91 96997 99935.
                </span>
              )}
            </div>
          )}

          {showDynamicActions && (
            <div className="pt-0.5">
              <QuickReplies
                label={NEXT_STEP_LABELS[language]}
                questions={suggestedActions}
                onSelect={onSendMessage}
                disabled={isSending}
                compact
              />
            </div>
          )}

          {errorMessage && (
            <div className="flex items-center justify-between gap-2 rounded-xl border border-red-200 bg-red-50 px-3 py-2 text-xs text-red-800">
              <div className="flex items-center gap-1.5">
                <AlertCircle className="h-4 w-4 shrink-0" />
                <span>{errorMessage}</span>
              </div>
              <button
                type="button"
                onClick={onRetryLast}
                className="inline-flex shrink-0 cursor-pointer items-center gap-1 rounded-lg bg-red-100 px-2 py-1 font-semibold text-red-900 hover:bg-red-200"
              >
                <RefreshCw className="h-3 w-3" />
                <span>Retry</span>
              </button>
            </div>
          )}
        </MessageList>
      )}

      {/* Persistent Interactive Action Bar + Auto-Growing Input Composer */}
      <div className="shrink-0 border-t border-[#DCE6E8] bg-white">
        <div className="flex items-center justify-between gap-2 px-3 pt-2 pb-0.5">
          <div className="flex flex-wrap items-center gap-1.5">
            <button
              type="button"
              disabled={!sessionId || isLoadingSession}
              onClick={onToggleLeadForm}
              className={`inline-flex cursor-pointer items-center gap-1 rounded-full border px-2.5 py-1 text-[10.5px] font-semibold transition disabled:opacity-50 ${
                showLeadForm
                  ? "border-[#00798C] bg-[#E6F5F7] text-[#005B69]"
                  : "border-[#D4E2E5] bg-[#F5F7F8] text-[#414F53] hover:border-[#00798C] hover:text-[#005B69]"
              }`}
            >
              <ClipboardCheck className="h-3 w-3 text-[#00798C]" />
              <span>{showLeadForm ? "Hide Enquiry Form" : "Project Enquiry Form"}</span>
            </button>

            {!handoffReceipt && (
              <button
                type="button"
                disabled={!sessionId || isLoadingSession}
                onClick={onRequestHandoff}
                className="inline-flex cursor-pointer items-center gap-1 rounded-full border border-[#D4E2E5] bg-[#F5F7F8] px-2.5 py-1 text-[10.5px] font-semibold text-[#414F53] transition hover:border-[#DE9C32] hover:bg-[#FFFBEB] hover:text-[#141413] disabled:opacity-50"
              >
                <Headphones className="h-3 w-3 text-[#00798C]" />
                <span>Human Support</span>
              </button>
            )}
          </div>
          <span className="hidden text-[9.5px] font-medium text-[#526065] sm:inline">
            Enter to send
          </span>
        </div>

        <ChatInput
          onSend={onSendMessage}
          disabled={isLoadingSession || isSending || !sessionId}
          language={language}
        />

        <footer className="px-3 pb-2 pt-0.5 text-center text-[10px] text-[#526065]">
          {disclaimer} •{" "}
          <a
            href="https://www.godaseconsultancy.com/privacy"
            target="_blank"
            rel="noopener noreferrer"
            className="font-medium underline hover:text-[#00798C]"
          >
            Privacy
          </a>
        </footer>
      </div>
    </section>
  );
};
