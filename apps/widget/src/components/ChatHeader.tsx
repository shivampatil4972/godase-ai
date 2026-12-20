import React from "react";
import { Maximize2, Minimize2, RotateCcw, X } from "lucide-react";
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
    <header className="relative flex flex-col gap-2.5 bg-gradient-to-r from-[#141413] via-[#00606F] to-[#00798C] px-4 py-3 text-white">
      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center gap-2.5">
          {/* GCS Brand Emblem */}
          <div
            className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-white/10 ring-1 ring-[#FCC53D]/40"
            aria-hidden="true"
          >
            <svg viewBox="0 0 36 24" className="h-5 w-7">
              <circle cx="8" cy="12" r="5.5" fill="none" stroke="#FFFFFF" strokeWidth="2.6" />
              <path d="M13.5 12v5a4.5 4.5 0 0 1-8 2.8" fill="none" stroke="#1EC7DA" strokeWidth="2.6" strokeLinecap="round" />
              <path d="M22.5 7.5a5.5 5.5 0 1 0 0 9" fill="none" stroke="#FCC53D" strokeWidth="2.6" strokeLinecap="round" />
              <path d="M32 7.5c-3.5-1.5-6.5 1-3.5 4s4 4.5-1 5.5" fill="none" stroke="#FFFFFF" strokeWidth="2.6" strokeLinecap="round" />
            </svg>
          </div>
          <div className="min-w-0">
            <div className="flex items-center gap-1.5">
              <h2 className="truncate text-sm font-bold tracking-tight text-white">
                {chatbotName}
              </h2>
              <span className="inline-block h-2 w-2 rounded-full bg-[#22c55e]" title="Online" />
            </div>
            <p className="truncate text-[11px] font-medium text-[#E3F6F8]">{tagline}</p>
          </div>
        </div>

        <div className="flex items-center gap-1">
          <button
            type="button"
            onClick={onReset}
            aria-label="Reset conversation"
            title="Start new conversation"
            className="rounded-lg p-1.5 text-white/80 transition hover:bg-white/15 hover:text-white"
          >
            <RotateCcw className="h-4 w-4" />
          </button>
          <button
            type="button"
            onClick={onToggleMaximize}
            aria-label={isMaximized ? "Minimize chat window" : "Maximize chat window"}
            title={isMaximized ? "Minimize" : "Maximize"}
            className="hidden rounded-lg p-1.5 text-white/80 transition hover:bg-white/15 hover:text-white sm:inline-flex"
          >
            {isMaximized ? <Minimize2 className="h-4 w-4" /> : <Maximize2 className="h-4 w-4" />}
          </button>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close chat assistant"
            title="Close"
            className="rounded-lg p-1.5 text-white/80 transition hover:bg-white/15 hover:text-white"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
      </div>

      <div className="flex items-center justify-between gap-2 border-t border-white/10 pt-2">
        <span className="text-[10px] font-semibold uppercase tracking-wider text-[#FCC53D]">
          Godase Consultancy Services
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
