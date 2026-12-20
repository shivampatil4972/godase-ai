import React, { useState } from "react";
import { SendHorizontal } from "lucide-react";

interface ChatInputProps {
  onSend: (text: string) => void;
  disabled?: boolean;
  placeholder?: string;
}

export const ChatInput: React.FC<ChatInputProps> = ({
  onSend,
  disabled = false,
  placeholder = "Ask about services, Sangola solutions, or your project...",
}) => {
  const [value, setValue] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = value.trim();
    if (!trimmed || disabled) return;
    onSend(trimmed);
    setValue("");
  };

  return (
    <form
      onSubmit={handleSubmit}
      className="flex items-end gap-2 border-t border-[#DCE5E4] bg-white px-3 py-2.5"
    >
      <textarea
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
        placeholder={placeholder}
        aria-label="Message GODASE AI"
        className="max-h-24 min-h-[38px] flex-1 resize-none rounded-xl border border-[#DCE5E4] bg-[#F4F4F6] px-3 py-2 text-[13.5px] text-[#141413] placeholder:text-[#8B8F96] focus:border-[#00798C] focus:bg-white focus:outline-none disabled:opacity-60"
      />
      <button
        type="submit"
        disabled={disabled || !value.trim()}
        aria-label="Send message"
        className="flex h-[38px] w-[38px] shrink-0 items-center justify-center rounded-xl bg-[#00798C] text-white transition hover:bg-[#00606F] disabled:cursor-not-allowed disabled:bg-[#DCE5E4] disabled:text-[#8B8F96]"
      >
        <SendHorizontal className="h-4 w-4" />
      </button>
    </form>
  );
};
