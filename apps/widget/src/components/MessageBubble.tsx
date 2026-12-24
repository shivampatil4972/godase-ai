import React, { useState } from "react";
import { Bot, Check, Copy, ExternalLink, ShieldCheck } from "lucide-react";
import type { ChatMessageDTO } from "@godase-ai/shared-types";
import { formatRichText } from "../utils/formatRichText";
import { ChatFeedback } from "./ChatFeedback";

interface MessageBubbleProps {
  message: ChatMessageDTO;
  showFeedback?: boolean;
  onRate?: (messageId: string, rating: "up" | "down") => void;
}

export const MessageBubble: React.FC<MessageBubbleProps> = ({
  message,
  showFeedback = false,
  onRate,
}) => {
  const [copied, setCopied] = useState(false);
  const isUser = message.role === "user";
  const formattedTime = new Date(message.created_at).toLocaleTimeString([], {
    hour: "2-digit",
    minute: "2-digit",
  });

  const sources = (message.sources || []).filter(
    (s, idx, arr) =>
      s.source_url && arr.findIndex((x) => x.source_url === s.source_url && x.title === s.title) === idx
  );

  const handleCopy = async () => {
    try {
      await navigator.clipboard?.writeText(message.content);
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    } catch {
      // Clipboard may be unavailable in restricted contexts
    }
  };

  if (isUser) {
    return (
      <div className="flex max-w-[84%] flex-col items-end gap-1 self-end">
        <div className="gcs-bubble-user px-3.5 py-2.5 text-[13px] leading-relaxed">
          <div className="whitespace-pre-wrap">{message.content}</div>
        </div>
        <span className="px-1 text-[10px] font-medium text-[#526065]">{formattedTime}</span>
      </div>
    );
  }

  return (
    <div className="flex max-w-[94%] flex-col items-start gap-1 self-start">
      <div className="flex items-center gap-1.5 px-0.5">
        <span
          className="flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-[#005B69] text-[#FCC53D]"
          style={{ boxShadow: "0 1px 4px rgba(0, 91, 105, 0.25)" }}
          aria-hidden="true"
        >
          <Bot className="h-3 w-3" />
        </span>
        <span className="text-[10.5px] font-bold tracking-tight text-[#005B69]">GODASE AI</span>
        {message.provider_used && !message.id.startsWith("welcome-") && (
          <span className="rounded bg-[#E6F5F7] px-1.5 py-0.2 text-[9px] font-semibold text-[#006677]">
            {message.provider_used.startsWith("gemini") ? "Gemini Grounded" : "Verified KB"}
          </span>
        )}
      </div>

      <div className="gcs-bubble-assistant w-full px-3.5 py-2.5 text-[13px]">
        {formatRichText(message.content)}

        {sources.length > 0 && (
          <div className="mt-2.5 border-t border-[#E8F0F2] pt-2">
            <div className="mb-1.5 flex items-center gap-1 text-[10px] font-bold uppercase tracking-wider text-[#5A6B6F]">
              <ShieldCheck className="h-3 w-3 text-[#00798C]" />
              <span>Verified GCS Sources</span>
            </div>
            <div className="flex flex-wrap gap-1.5">
              {sources.map((src, i) => (
                <a
                  key={`${src.document_id}-${i}`}
                  href={src.source_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  title={src.title}
                  className="inline-flex items-center gap-1 rounded-full border border-[#D4E3E6] bg-[#F5F8F9] px-2.5 py-0.5 text-[10.5px] font-semibold text-[#005B69] transition hover:border-[#00798C] hover:bg-[#E6F5F7]"
                >
                  <span className="max-w-[175px] truncate">{src.title}</span>
                  <ExternalLink className="h-2.5 w-2.5 shrink-0 opacity-75" />
                </a>
              ))}
            </div>
          </div>
        )}
      </div>

      <div className="flex w-full items-center justify-between gap-2 px-1">
        <span className="text-[10px] font-medium text-[#526065]">{formattedTime}</span>

        <div className="flex items-center gap-1" aria-live="polite">
          {!message.id.startsWith("welcome-") && (
            <button
              type="button"
              onClick={() => void handleCopy()}
              aria-label={copied ? "Copied assistant response" : "Copy assistant response"}
              title={copied ? "Copied" : "Copy response"}
              className="inline-flex cursor-pointer items-center gap-1 rounded px-1.5 py-0.5 text-[10.5px] font-medium text-[#526065] transition hover:bg-[#E6F5F7] hover:text-[#005B69]"
            >
              {copied ? (
                <>
                  <Check className="h-3 w-3 text-emerald-600" />
                  <span className="text-emerald-700">Copied</span>
                </>
              ) : (
                <Copy className="h-3 w-3" />
              )}
            </button>
          )}
          {showFeedback && onRate && !message.id.startsWith("welcome-") && (
            <ChatFeedback messageId={message.id} onRate={onRate} />
          )}
        </div>
      </div>
    </div>
  );
};
