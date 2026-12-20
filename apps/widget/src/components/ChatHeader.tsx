import React from "react";
import { Maximize2, Minimize2, RotateCcw, Sparkles, X } from "lucide-react";
import type { SupportedLanguage } from "@godase-ai/shared-types";
import { LanguageSelector } from "./LanguageSelector";

interface ChatHeaderProps {
  chatbotName: string;
  tagline: string;
  language: SupportedLanguage;
  supportedLanguages: SupportedLanguage[];
  isMaximized: boolean;
  onLanguageChange: (lang: SupportedLanguage) => void;
  onReset: () => void;
  onToggleMaximize: () => void;
  onClose: () => void;
}

export const ChatHeader: React.FC<ChatHeaderProps> = ({
  chatbotName,
  tagline,
  language,
  supportedLanguages,
  isMaximized,
  onLanguageChange,
  onReset,
  onToggleMaximize,
  onClose,
}) => {
  return (
    <header className="gcs-header relative flex shrink-0 flex-col gap-2 px-4 py-3">
      <div className="flex items-center justify-between gap-2">
        <div className="flex min-w-0 items-center gap-2.5">
          {/* GCS Brand Emblem */}
          <div
            className="gcs-header-emblem flex h-9 w-9 shrink-0 items-center justify-center rounded-xl"
            aria-hidden="true"
          >
            <svg viewBox="0 0 36 24" className="h-5 w-7">
              <circle cx="8" cy="12" r="5.5" fill="none" stroke="#FFFFFF" strokeWidth="2.6" />
              <path
                d="M13.5 12v5a4.5 4.5 0 0 1-8 2.8"
                fill="none"
                stroke="#38DFEF"
                strokeWidth="2.6"
                strokeLinecap="round"
              />
              <path
                d="M22.5 7.5a5.5 5.5 0 1 0 0 9"
                fill="none"
                stroke="#FCC53D"
                strokeWidth="2.6"
                strokeLinecap="round"
              />
              <path
                d="M32 7.5c-3.5-1.5-6.5 1-3.5 4s4 4.5-1 5.5"
                fill="none"
                stroke="#FFFFFF"
                strokeWidth="2.6"
                strokeLinecap="round"
              />
            </svg>
          </div>

          <div className="min-w-0">
            <div className="flex items-center gap-2">
              <h2 className="truncate text-[14.5px] font-bold tracking-tight text-white">
                {chatbotName}
              </h2>
              <span className="inline-flex items-center gap-1 rounded-full bg-white/15 px-1.5 py-0.5 text-[9.5px] font-semibold text-[#D9F9E6]">
                <span className="gcs-online-dot inline-block h-1.5 w-1.5 rounded-full" />
                <span>Live</span>
              </span>
            </div>
            <p className="truncate text-[11px] font-medium text-[#D4EEF2]">{tagline}</p>
          </div>
        </div>

        <div className="flex shrink-0 items-center gap-1">
          <button
            type="button"
            onClick={onReset}
            aria-label="Reset conversation"
            title="Start new conversation"
            className="gcs-icon-btn"
          >
            <RotateCcw className="h-4 w-4" />
          </button>
          <button
            type="button"
            onClick={onToggleMaximize}
            aria-label={isMaximized ? "Minimize chat window" : "Maximize chat window"}
            title={isMaximized ? "Restore size" : "Expand window"}
            className="gcs-icon-btn hidden sm:inline-flex"
          >
            {isMaximized ? <Minimize2 className="h-4 w-4" /> : <Maximize2 className="h-4 w-4" />}
          </button>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close chat assistant"
            title="Close"
            className="gcs-icon-btn"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
      </div>

      <div className="flex items-center justify-between gap-2 border-t border-white/15 pt-2">
        <span className="inline-flex items-center gap-1 truncate text-[10px] font-bold uppercase tracking-wider text-[#FCC53D]">
          <Sparkles className="h-3 w-3 shrink-0" />
          <span className="truncate">Godase Consultancy Services</span>
        </span>
        <LanguageSelector
          value={language}
          supported={supportedLanguages}
          onChange={onLanguageChange}
        />
      </div>
    </header>
  );
};
