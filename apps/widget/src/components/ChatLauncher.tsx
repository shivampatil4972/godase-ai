import React from "react";
import { MessageSquare, X } from "lucide-react";

interface ChatLauncherProps {
  isOpen: boolean;
  onToggle: () => void;
  unreadHint?: boolean;
  chatbotName?: string;
}

export const ChatLauncher: React.FC<ChatLauncherProps> = ({
  isOpen,
  onToggle,
  unreadHint = false,
  chatbotName = "GODASE AI",
}) => {
  return (
    <button
      type="button"
      onClick={onToggle}
      aria-label={isOpen ? `Close ${chatbotName}` : `Open ${chatbotName}`}
      aria-expanded={isOpen}
      className="group relative flex items-center gap-2.5 rounded-full bg-[#00798C] px-4 py-3 text-white shadow-[0_12px_32px_rgba(0,96,111,0.35)] ring-2 ring-[#FCC53D]/40 transition-all duration-200 hover:scale-[1.03] hover:bg-[#00606F] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#00A5BE]"
    >
      <span className="flex h-8 w-8 items-center justify-center rounded-full bg-[#141413] text-[#FCC53D] shadow-inner">
        {isOpen ? <X className="h-4 w-4" /> : <MessageSquare className="h-4 w-4" />}
      </span>
      {!isOpen && (
        <span className="pr-1 text-left leading-tight">
          <span className="block text-[13px] font-bold tracking-tight">{chatbotName}</span>
          <span className="block text-[10px] font-medium text-[#E3F6F8]">
            Your Business. Understood.
          </span>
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
};
