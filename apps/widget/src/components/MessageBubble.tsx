import React from "react";
import { BookOpen, ExternalLink } from "lucide-react";
import type { ChatMessageDTO } from "@godase-ai/shared-types";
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
  const isUser = message.role === "user";
  const formattedTime = new Date(message.created_at).toLocaleTimeString([], {
    hour: "2-digit",
    minute: "2-digit",
  });

  const sources = (message.sources || []).filter(
    (s, idx, arr) =>
      s.source_url && arr.findIndex((x) => x.source_url === s.source_url && x.title === s.title) === idx
  );

  return (
    <div
      className={`flex max-w-[88%] flex-col gap-1 ${
        isUser ? "self-end items-end" : "self-start items-start"
      }`}
    >
      <div
        className={`whitespace-pre-wrap rounded-2xl px-3.5 py-2.5 text-[13.5px] leading-relaxed shadow-xs ${
          isUser
            ? "rounded-br-xs bg-[#00798C] text-white"
            : "rounded-bl-xs border border-[#DCE5E4] bg-white text-[#141413]"
        }`}
      >
        {message.content}

        {!isUser && sources.length > 0 && (
          <div className="mt-2.5 border-t border-[#F4F4F6] pt-2">
            <div className="mb-1 flex items-center gap-1 text-[10.5px] font-semibold uppercase tracking-wide text-[#647477]">
              <BookOpen className="h-3 w-3 text-[#00798C]" />
              <span>Verified Sources</span>
            </div>
            <div className="flex flex-wrap gap-1.5">
              {sources.map((src, i) => (
                <a
                  key={`${src.document_id}-${i}`}
                  href={src.source_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1 rounded-full border border-[#DCE5E4] bg-[#F4F4F6] px-2 py-0.5 text-[11px] font-medium text-[#00606F] transition hover:bg-[#E3F6F8]"
                >
                  <span className="max-w-[160px] truncate">{src.title}</span>
                  <ExternalLink className="h-2.5 w-2.5 shrink-0" />
                </a>
              ))}
            </div>
          </div>
        )}
      </div>

      <div className="flex items-center gap-2 px-1">
        <span className="text-[10.5px] text-[#8B8F96]">{formattedTime}</span>
        {!isUser && showFeedback && onRate && !message.id.startsWith("welcome-") && (
          <ChatFeedback messageId={message.id} onRate={onRate} />
        )}
      </div>
    </div>
  );
};
