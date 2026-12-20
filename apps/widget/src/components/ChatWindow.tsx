import React from "react";
import { AlertCircle, PhoneCall, RefreshCw } from "lucide-react";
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
  sessionId: string;
  language: SupportedLanguage;
  supportedLanguages: SupportedLanguage[];
  messages: ChatMessageDTO[];
  suggestedQuestions: string[];
  isLoadingSession: boolean;
  isSending: boolean;
  streamingContent: string;
  errorMessage: string | null;
  consultation: ConsultationProgress | null;
  showBriefReview: boolean;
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
  onSubmitLead: (payload: LeadCreatePayload) => Promise<{ id: string; priority: string }>;
  onDismissLeadForm: () => void;
  onRequestHandoff: () => void;
}

export const ChatWindow: React.FC<ChatWindowProps> = ({
  chatbotName,
  tagline,
  sessionId,
  language,
  supportedLanguages,
  messages,
  suggestedQuestions,
  isLoadingSession,
  isSending,
  streamingContent,
  errorMessage,
  consultation,
  showBriefReview,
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
  onSubmitLead,
  onDismissLeadForm,
  onRequestHandoff,
}) => {
  const showStarterReplies = messages.length <= 1 && suggestedQuestions.length > 0;

  return (
    <section
      role="dialog"
      aria-label={`${chatbotName} chat window`}
      className={`flex flex-col overflow-hidden rounded-3xl border border-[#DCE5E4] bg-white shadow-[0_24px_60px_rgba(20,20,19,0.22)] transition-all duration-200 ${
        isMaximized
          ? "h-[min(86vh,720px)] w-[min(94vw,540px)]"
          : "h-[min(80vh,590px)] w-[min(94vw,400px)]"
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

      {isLoadingSession ? (
        <div className="flex flex-1 items-center justify-center bg-[#F4F4F6] p-6 text-sm font-medium text-[#647477]">
          Initializing GODASE AI...
        </div>
      ) : (
        <MessageList
          messages={messages}
          isTyping={isSending}
          streamingContent={streamingContent}
          onRate={onRate}
        >
          {showStarterReplies && (
            <div className="pt-1">
              <QuickReplies
                questions={suggestedQuestions}
                onSelect={onSendMessage}
                disabled={isSending}
              />
            </div>
          )}

          {consultation?.ready_for_brief && consultation.brief && showBriefReview && (
            <ProjectBriefCard
              brief={consultation.brief}
              reviewed={showLeadForm}
              onApproveForSubmission={onApproveBrief}
            />
          )}

          {showLeadForm && sessionId && (
            <LeadConsentForm
              sessionId={sessionId}
              brief={consultation?.brief}
              defaultCategory={consultation?.collected_fields?.business_category || ""}
              defaultService={consultation?.collected_fields?.desired_solution || "Custom Business Software"}
              isDemo={isDemo}
              onSubmit={onSubmitLead}
              onCancel={onDismissLeadForm}
            />
          )}

          {handoffRecommended && !handoffReceipt && (
            <div className="flex items-center justify-between gap-2 rounded-2xl border border-[#00798C]/25 bg-white px-3 py-2.5 text-xs shadow-xs">
              <span className="font-medium text-[#141413]">
                Want a GCS human consultant to review this conversation?
              </span>
              <button
                type="button"
                onClick={onRequestHandoff}
                className="inline-flex shrink-0 items-center gap-1 rounded-full bg-[#FCC53D] px-3 py-1.5 text-[11px] font-bold text-[#141413] transition hover:bg-[#DE9C32]"
              >
                <PhoneCall className="h-3 w-3" />
                <span>Request Handoff</span>
              </button>
            </div>
          )}

          {handoffReceipt && (
            <div className="rounded-2xl border border-[#00798C]/30 bg-[#E3F6F8] px-3 py-2.5 text-xs text-[#00606F]">
              <strong>Escalation Logged</strong> (Ref: {handoffReceipt.id.slice(0, 8)}). Your
              conversation summary is saved for the GCS team in the admin queue.
              {!handoffReceipt.notification_dispatched && (
                <span>
                  {" "}
                  For immediate assistance, contact{" "}
                  <a href="mailto:info@godaseconsultancy.com" className="underline">
                    info@godaseconsultancy.com
                  </a>{" "}
                  or +91 96997 99935.
                </span>
              )}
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
                className="inline-flex shrink-0 items-center gap-1 rounded-lg bg-red-100 px-2 py-1 font-semibold text-red-900 hover:bg-red-200"
              >
                <RefreshCw className="h-3 w-3" />
                <span>Retry</span>
              </button>
            </div>
          )}
        </MessageList>
      )}

      <ChatInput
        onSend={onSendMessage}
        disabled={isLoadingSession || isSending || !sessionId}
      />

      <footer className="border-t border-[#F4F4F6] bg-white px-3 py-1.5 text-center text-[10px] text-[#8B8F96]">
        GODASE AI Prototype • Grounded in public GCS data •{" "}
        <a
          href="https://www.godaseconsultancy.com/privacy"
          target="_blank"
          rel="noopener noreferrer"
          className="underline hover:text-[#00798C]"
        >
          Privacy
        </a>
      </footer>
    </section>
  );
};
