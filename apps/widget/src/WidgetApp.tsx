import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type {
  ChatMessageDTO,
  ConsultationProgress,
  LeadCreatePayload,
  SupportedLanguage,
  WidgetConfig,
} from "@godase-ai/shared-types";
import { WidgetApiClient } from "./api/client";
import { ChatLauncher } from "./components/ChatLauncher";
import { ChatWindow } from "./components/ChatWindow";

const FALLBACK_CONFIG: WidgetConfig = {
  chatbot_name: "GODASE AI",
  tagline: "Your Business. Understood.",
  brand_colors: {
    primary: "#00798C",
    primary_dark: "#00606F",
    accent: "#FCC53D",
    ink: "#141413",
    surface: "#F4F4F6",
  },
  welcome_messages: {
    en: "Hello! Welcome to Godase Consultancy Services.\n\nI'm GODASE AI, your intelligent business assistant.\n\nI can help you explore our services, understand suitable technology solutions and discuss your project requirements.\n\nHow can I assist you today?",
    mr: "नमस्कार! Godase Consultancy Services मध्ये आपले स्वागत आहे.\n\nमी GODASE AI, आपला बुद्धिमान डिजिटल सहाय्यक आहे.\n\nआमच्या सेवा, तंत्रज्ञानविषयक उपाय आणि आपल्या प्रोजेक्टच्या गरजांबद्दल माहिती मिळवण्यासाठी मी आपली मदत करू शकतो.\n\nमी आपली कशी मदत करू?",
    hi: "नमस्ते! Godase Consultancy Services में आपका स्वागत है।\n\nमैं GODASE AI, आपका बुद्धिमान डिजिटल सहायक हूँ।\n\nमैं आपको हमारी सेवाओं, तकनीकी समाधानों और आपके प्रोजेक्ट की आवश्यकताओं को समझने में मदद कर सकता हूँ।\n\nमैं आपकी कैसे सहायता कर सकता हूँ?",
  },
  suggested_questions: {
    en: [
      "What services does Godase Consultancy offer?",
      "I want to build a business website.",
      "I need custom business software.",
      "I want an AI-powered solution.",
      "I want to discuss a project.",
      "I want to contact the team.",
    ],
    mr: [
      "Godase Consultancy Services कोणत्या सेवा देते?",
      "मला व्यवसायासाठी वेबसाइट बनवायची आहे.",
      "मला कस्टम बिझनेस सॉफ्टवेअर हवे आहे.",
    ],
    hi: [
      "Godase Consultancy Services कौन-सी सेवाएं देती है?",
      "मुझे अपने व्यवसाय के लिए वेबसाइट बनवानी है।",
      "मैं एक प्रोजेक्ट पर चर्चा करना चाहता हूँ।",
    ],
  },
  supported_languages: ["en", "mr", "hi"],
  prototype_disclaimer: "GODASE AI Prototype • Grounded in verified GCS data",
};

export interface WidgetAppProps {
  apiUrl: string;
  company?: string;
  defaultLanguage?: SupportedLanguage;
  isDemo?: boolean;
  defaultOpen?: boolean;
}

export const WidgetApp: React.FC<WidgetAppProps> = ({
  apiUrl,
  defaultLanguage = "en",
  isDemo = false,
  defaultOpen = false,
}) => {
  const client = useMemo(() => new WidgetApiClient(apiUrl), [apiUrl]);

  const [isOpen, setIsOpen] = useState(defaultOpen);
  const [isMaximized, setIsMaximized] = useState(false);
  const [config, setConfig] = useState<WidgetConfig>(FALLBACK_CONFIG);
  const [language, setLanguage] = useState<SupportedLanguage>(defaultLanguage);
  const [sessionId, setSessionId] = useState<string>("");
  const [messages, setMessages] = useState<ChatMessageDTO[]>([]);
  const [suggestedActions, setSuggestedActions] = useState<string[]>([]);
  const [isLoadingSession, setIsLoadingSession] = useState(false);
  const [isSending, setIsSending] = useState(false);
  const [streamingContent, setStreamingContent] = useState("");
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [lastFailedInput, setLastFailedInput] = useState<string | null>(null);
  const [consultation, setConsultation] = useState<ConsultationProgress | null>(null);
  const [showBriefReview, setShowBriefReview] = useState(false);
  const [briefReviewed, setBriefReviewed] = useState(false);
  const [showLeadForm, setShowLeadForm] = useState(false);
  const [handoffRecommended, setHandoffRecommended] = useState(false);
  const [handoffReceipt, setHandoffReceipt] = useState<{
    id: string;
    notification_dispatched: boolean;
  } | null>(null);

  const launcherRef = useRef<HTMLButtonElement>(null);
  const streamAbortRef = useRef<AbortController | null>(null);

  useEffect(() => {
    if (defaultOpen) {
      setIsOpen(true);
    }
  }, [defaultOpen]);

  useEffect(() => {
    if (defaultLanguage) {
      setLanguage(defaultLanguage);
    }
  }, [defaultLanguage]);

  useEffect(() => {
    client
      .getWidgetConfig()
      .then((cfg) => setConfig(cfg))
      .catch(() => {
        // Keep fallback config cleanly if offline before opening
      });
  }, [client]);

  useEffect(() => {
    return () => {
      streamAbortRef.current?.abort();
    };
  }, []);

  const buildWelcomeMsg = useCallback(
    (cfg: WidgetConfig, lang: SupportedLanguage, sid: string): ChatMessageDTO => ({
      id: `welcome-${lang}-${Date.now()}`,
      session_id: sid,
      role: "assistant",
      content: cfg.welcome_messages[lang] || cfg.welcome_messages.en,
      detected_language: lang,
      created_at: new Date().toISOString(),
    }),
    []
  );

  const initSession = useCallback(
    async (lang: SupportedLanguage) => {
      setIsLoadingSession(true);
      setErrorMessage(null);
      setLastFailedInput(null);
      try {
        const cfg = await client.getWidgetConfig().catch(() => FALLBACK_CONFIG);
        setConfig(cfg);
        const sess = await client.createSession(lang, isDemo);
        setSessionId(sess.id);
        setMessages([buildWelcomeMsg(cfg, lang, sess.id)]);
        setSuggestedActions([]);
      } catch (err: unknown) {
        setErrorMessage(
          err instanceof Error ? err.message : "Could not connect to GODASE AI backend."
        );
      } finally {
        setIsLoadingSession(false);
      }
    },
    [buildWelcomeMsg, client, isDemo]
  );

  useEffect(() => {
    if (isOpen && !sessionId && !isLoadingSession && !errorMessage) {
      void initSession(language);
    }
  }, [isOpen, sessionId, isLoadingSession, errorMessage, initSession, language]);

  const handleClose = useCallback(() => {
    setIsOpen(false);
    setTimeout(() => launcherRef.current?.focus(), 0);
  }, []);

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape" && isOpen) {
        handleClose();
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [isOpen, handleClose]);

  const handleLanguageChange = (newLang: SupportedLanguage) => {
    setLanguage(newLang);
    if (messages.length <= 1) {
      setMessages([buildWelcomeMsg(config, newLang, sessionId || "pending")]);
    }
  };

  const handleSendMessage = async (text: string) => {
    if (!sessionId || isSending) return;
    setErrorMessage(null);
    setLastFailedInput(null);

    const optId = `user-${Date.now()}`;
    const optimisticUserMsg: ChatMessageDTO = {
      id: optId,
      session_id: sessionId,
      role: "user",
      content: text,
      detected_language: language,
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, optimisticUserMsg]);
    setSuggestedActions([]);
    setIsSending(true);
    setStreamingContent("");

    streamAbortRef.current?.abort();
    const controller = new AbortController();
    streamAbortRef.current = controller;

    try {
      const response = await client.sendMessageStream(
        sessionId,
        text,
        language,
        (chunk) => {
          setStreamingContent((prev) => prev + chunk);
        },
        controller.signal
      );
      setStreamingContent("");
      setMessages((prev) => [...prev, response.message]);
      setSuggestedActions(response.suggested_actions || []);

      if (response.message.detected_language) {
        setLanguage(response.message.detected_language);
      }
      const hasReadyBrief = Boolean(
        response.consultation?.ready_for_brief && response.consultation.brief
      );
      if (response.consultation) {
        setConsultation(response.consultation);
        if (hasReadyBrief) {
          setShowBriefReview(true);
        }
      }
      if (response.request_lead_consent && !hasReadyBrief) {
        setShowLeadForm(true);
      }
      if (response.handoff_recommended) {
        setHandoffRecommended(true);
      }
    } catch (err: unknown) {
      setStreamingContent("");
      if (err instanceof DOMException && err.name === "AbortError") {
        setMessages((prev) => prev.filter((m) => m.id !== optId));
        return;
      }
      // Remove orphaned optimistic message cleanly so Retry does not create duplicate bubbles
      setMessages((prev) => prev.filter((m) => m.id !== optId));
      setLastFailedInput(text);
      setErrorMessage(
        err instanceof Error ? err.message : "Network error while contacting GODASE AI."
      );
    } finally {
      setIsSending(false);
    }
  };

  const handleRetryLast = () => {
    if (!sessionId) {
      void initSession(language);
      return;
    }
    if (lastFailedInput) {
      void handleSendMessage(lastFailedInput);
    }
  };

  const handleReset = async () => {
    streamAbortRef.current?.abort();
    setLastFailedInput(null);
    setBriefReviewed(false);
    if (!sessionId) {
      await initSession(language);
      return;
    }
    setIsLoadingSession(true);
    setErrorMessage(null);
    try {
      const nextSess = await client.resetSession(sessionId);
      setSessionId(nextSess.id);
      setMessages([buildWelcomeMsg(config, language, nextSess.id)]);
      setSuggestedActions([]);
      setConsultation(null);
      setShowBriefReview(false);
      setShowLeadForm(false);
      setHandoffRecommended(false);
      setHandoffReceipt(null);
    } catch {
      await initSession(language);
    } finally {
      setIsLoadingSession(false);
    }
  };

  const handleSubmitLead = async (payload: LeadCreatePayload) => {
    return await client.submitLead(payload);
  };

  const handleRequestHandoff = async () => {
    if (!sessionId) return;
    try {
      const res = await client.createHandoff(
        sessionId,
        "Visitor requested human consultant follow-up from widget.",
        "customer_request",
        undefined,
        isDemo
      );
      setHandoffReceipt(res);
    } catch (err: unknown) {
      setErrorMessage(err instanceof Error ? err.message : "Unable to record handoff request.");
    }
  };

  const handleRate = (messageId: string, rating: "up" | "down") => {
    if (!sessionId) return;
    void client.submitFeedback(sessionId, messageId, rating);
  };

  return (
    <div className="gcs-widget-root fixed right-3 bottom-3 z-[2147483000] flex flex-col items-end gap-2.5 sm:right-5 sm:bottom-5">
      {isOpen && (
        <ChatWindow
          chatbotName={config.chatbot_name}
          tagline={config.tagline}
          disclaimer={config.prototype_disclaimer}
          sessionId={sessionId}
          language={language}
          supportedLanguages={config.supported_languages}
          messages={messages}
          suggestedQuestions={
            config.suggested_questions[language] || config.suggested_questions.en || []
          }
          suggestedActions={suggestedActions}
          isLoadingSession={isLoadingSession}
          isSending={isSending}
          streamingContent={streamingContent}
          errorMessage={errorMessage}
          consultation={consultation}
          showBriefReview={showBriefReview}
          briefReviewed={briefReviewed}
          showLeadForm={showLeadForm}
          handoffRecommended={handoffRecommended}
          handoffReceipt={handoffReceipt}
          isDemo={isDemo}
          isMaximized={isMaximized}
          onLanguageChange={handleLanguageChange}
          onSendMessage={handleSendMessage}
          onRetryLast={handleRetryLast}
          onReset={handleReset}
          onToggleMaximize={() => setIsMaximized((m) => !m)}
          onClose={handleClose}
          onRate={handleRate}
          onApproveBrief={() => {
            setBriefReviewed(true);
            setShowLeadForm(true);
          }}
          onToggleLeadForm={() => setShowLeadForm((v) => !v)}
          onSubmitLead={handleSubmitLead}
          onDismissLeadForm={() => setShowLeadForm(false)}
          onRequestHandoff={handleRequestHandoff}
        />
      )}

      <ChatLauncher
        ref={launcherRef}
        isOpen={isOpen}
        onToggle={() => (isOpen ? handleClose() : setIsOpen(true))}
        unreadHint={!isOpen && messages.length === 0}
        chatbotName={config.chatbot_name}
        tagline={config.tagline}
      />
    </div>
  );
};
