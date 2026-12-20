import React, { useEffect, useRef, useState } from "react";
import { SendHorizontal } from "lucide-react";
import type { SupportedLanguage } from "@godase-ai/shared-types";

interface ChatInputProps {
  onSend: (text: string) => void;
  disabled?: boolean;
  language?: SupportedLanguage;
  placeholder?: string;
}

const PLACEHOLDERS: Record<SupportedLanguage, string> = {
  en: "Ask about GCS services, Sangola, or your project...",
  mr: "GCS सेवा, सांगोला किंवा प्रोजेक्टबद्दल विचारा...",
  hi: "GCS सेवाओं, सांगोला या प्रोजेक्ट के बारे में पूछें...",
};

export const ChatInput: React.FC<ChatInputProps> = ({
  onSend,
  disabled = false,
  language = "en",
  placeholder,
}) => {
  const [value, setValue] = useState("");
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = "auto";
    const nextHeight = Math.min(el.scrollHeight, 96);
    el.style.height = `${Math.max(22, nextHeight)}px`;
    el.style.overflowY = el.scrollHeight > 96 ? "auto" : "hidden";
  }, [value]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = value.trim();
    if (!trimmed || disabled) return;
    onSend(trimmed);
    setValue("");
  };

  const resolvedPlaceholder = placeholder || PLACEHOLDERS[language] || PLACEHOLDERS.en;

  return (
    <form onSubmit={handleSubmit} className="bg-white px-3 pt-1.5 pb-1">
      <div className="gcs-input-shell">
        <textarea
          ref={textareaRef}
          rows={1}
          value={value}
          disabled={disabled}
          onChange={(e) => setValue(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              handleSubmit(e);
            }
          }}
          placeholder={resolvedPlaceholder}
          aria-label="Message GODASE AI"
          className="w-full flex-1 resize-none border-none bg-transparent py-1 text-[13px] leading-[1.4] text-[#141413] placeholder:text-[#7A878B] focus:outline-none disabled:opacity-60"
          style={{ minHeight: "22px", maxHeight: "96px", overflowY: "hidden" }}
        />
        <button
          type="submit"
          disabled={disabled || !value.trim()}
          aria-label="Send message"
          className="gcs-send-btn"
        >
          <SendHorizontal className="h-4 w-4" />
        </button>
      </div>
    </form>
  );
};
