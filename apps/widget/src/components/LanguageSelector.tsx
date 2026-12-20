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
      className="gcs-lang-pill"
    >
      {supported.map((lang) => {
        const active = value === lang;
        return (
          <button
            key={lang}
            type="button"
            onClick={() => onChange(lang)}
            aria-pressed={active}
            className={active ? "gcs-lang-btn-active" : "gcs-lang-btn"}
          >
            {LABELS[lang]}
          </button>
        );
      })}
    </div>
  );
};
