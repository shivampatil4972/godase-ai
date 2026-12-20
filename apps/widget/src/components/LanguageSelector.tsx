import React from "react";
import type { SupportedLanguage } from "@godase-ai/shared-types";

interface LanguageSelectorProps {
  value: SupportedLanguage;
  supported: SupportedLanguage[];
  onChange: (lang: SupportedLanguage) => void;
}

const LABELS: Record<SupportedLanguage, string> = {
  en: "EN",
  mr: "मराठी",
  hi: "हिंदी",
};

export const LanguageSelector: React.FC<LanguageSelectorProps> = ({
  value,
  supported,
  onChange,
}) => {
  return (
    <div
      role="group"
      aria-label="Select conversation language"
      className="inline-flex items-center rounded-full bg-white/15 p-0.5 backdrop-blur-xs"
    >
      {supported.map((lang) => {
        const active = value === lang;
        return (
          <button
            key={lang}
            type="button"
            onClick={() => onChange(lang)}
            aria-pressed={active}
            className={`rounded-full px-2 py-0.5 text-[11px] font-semibold transition-colors ${
              active
                ? "bg-[#FCC53D] text-[#141413] shadow-xs"
                : "text-white/90 hover:bg-white/15"
            }`}
          >
            {LABELS[lang]}
          </button>
        );
      })}
    </div>
  );
};
