import React, { useEffect, useRef } from "react";
import { Bot } from "lucide-react";
import type { ChatMessageDTO } from "@godase-ai/shared-types";
import { formatRichText } from "../utils/formatRichText";
import { MessageBubble } from "./MessageBubble";
import { TypingIndicator } from "./TypingIndicator";

interface MessageListProps {
  messages: ChatMessageDTO[];
  isTyping: boolean;
  streamingContent: string;
  scrollTriggerKey?: string;
  onRate: (messageId: string, rating: "up" | "down") => void;
  children?: React.ReactNode;
}

export const MessageList: React.FC<MessageListProps> = ({
  messages,
  isTyping,
  streamingContent,
  scrollTriggerKey,
  onRate,
  children,
}) => {
  const listRef = useRef<HTMLDivElement>(null);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (messages.length <= 1 && !isTyping && !streamingContent) {
      if (listRef.current) listRef.current.scrollTop = 0;
      return;
    }
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages.length, isTyping, streamingContent, scrollTriggerKey]);

  return (
    <div
      ref={listRef}
      className="gcs-scroll flex flex-1 flex-col gap-3 overflow-y-auto bg-[#F5F7F8] px-3.5 py-3"
      role="log"
      aria-live="polite"
      aria-label="Conversation messages"
    >
      {messages.map((msg) => (
        <MessageBubble key={msg.id} message={msg} showFeedback onRate={onRate} />
      ))}

      {streamingContent && (
        <div className="flex max-w-[94%] flex-col items-start gap-1 self-start">
          <div className="flex items-center gap-1.5 px-0.5">
            <span
              className="flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-[#005B69] text-[#FCC53D]"
              aria-hidden="true"
            >
              <Bot className="h-3 w-3" />
            </span>
            <span className="text-[10.5px] font-bold tracking-tight text-[#005B69]">GODASE AI</span>
          </div>
          <div className="gcs-bubble-assistant w-full px-3.5 py-2.5 text-[13px]">
            {formatRichText(streamingContent)}
          </div>
        </div>
      )}

      {isTyping && !streamingContent && (
        <div className="flex flex-col items-start gap-1 self-start">
          <div className="flex items-center gap-1.5 px-0.5">
            <span
              className="flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-[#005B69] text-[#FCC53D]"
              aria-hidden="true"
            >
              <Bot className="h-3 w-3" />
            </span>
            <span className="text-[10.5px] font-bold tracking-tight text-[#005B69]">GODASE AI</span>
          </div>
          <TypingIndicator />
        </div>
      )}

      {children}

      <div ref={bottomRef} />
    </div>
  );
};
