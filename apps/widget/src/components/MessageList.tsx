import React, { useEffect, useRef } from "react";
import type { ChatMessageDTO } from "@godase-ai/shared-types";
import { MessageBubble } from "./MessageBubble";
import { TypingIndicator } from "./TypingIndicator";

interface MessageListProps {
  messages: ChatMessageDTO[];
  isTyping: boolean;
  streamingContent: string;
  onRate: (messageId: string, rating: "up" | "down") => void;
  children?: React.ReactNode;
}

export const MessageList: React.FC<MessageListProps> = ({
  messages,
  isTyping,
  streamingContent,
  onRate,
  children,
}) => {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isTyping, streamingContent, children]);

  return (
    <div
      className="gcs-scroll flex flex-1 flex-col gap-3 overflow-y-auto bg-[#F4F4F6] p-3.5"
      role="log"
      aria-live="polite"
      aria-label="Conversation messages"
    >
      {messages.map((msg) => (
        <MessageBubble key={msg.id} message={msg} showFeedback onRate={onRate} />
      ))}

      {streamingContent && (
        <div className="flex max-w-[88%] flex-col self-start">
          <div className="whitespace-pre-wrap rounded-2xl rounded-bl-xs border border-[#DCE5E4] bg-white px-3.5 py-2.5 text-[13.5px] leading-relaxed text-[#141413] shadow-xs">
            {streamingContent}
          </div>
        </div>
      )}

      {isTyping && !streamingContent && <TypingIndicator />}

      {children}

      <div ref={bottomRef} />
    </div>
  );
};
