import React from "react";
import { MessageSquare, X } from "lucide-react";

interface ChatLauncherProps {
  isOpen: boolean;
  onToggle: () => void;
  unreadHint?: boolean;
  chatbotName?: string;
  tagline?: string;
}

export const ChatLauncher = React.forwardRef<HTMLButtonElement, ChatLauncherProps>(
  (
    {
      isOpen,
      onToggle,
      unreadHint = false,
      chatbotName = "GODASE AI",
      tagline = "Your Business. Understood.",
    },
    ref
  ) => {
    return (
      <button
        ref={ref}
        type="button"
        onClick={onToggle}
        aria-label={isOpen ? `Close ${chatbotName}` : `Open ${chatbotName}`}
        aria-expanded={isOpen}
        className={`gcs-launcher relative flex items-center rounded-full focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#00A5BE] ${
          isOpen ? "h-12 w-12 justify-center p-0" : "gap-2.5 px-4 py-2.5"
        }`}
      >
        <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-[#102529] text-[#FCC53D]">
          {isOpen ? <X className="h-4 w-4" /> : <MessageSquare className="h-4 w-4" />}
        </span>
        {!isOpen && (
          <span className="pr-1 text-left leading-tight">
            <span className="flex items-center gap-1.5 text-[13px] font-bold tracking-tight text-white">
              <span>{chatbotName}</span>
              <span className="h-1.5 w-1.5 rounded-full bg-[#22c55e]" />
            </span>
            <span className="block text-[10.5px] font-medium text-[#D9F1F4]">{tagline}</span>
          </span>
        )}
        {unreadHint && !isOpen && (
          <span
            aria-hidden="true"
            className="absolute -top-0.5 -right-0.5 h-3 w-3 rounded-full border-2 border-white bg-[#FCC53D]"
          />
        )}
      </button>
    );
  }
);

ChatLauncher.displayName = "ChatLauncher";
