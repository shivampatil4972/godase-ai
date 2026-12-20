import React from "react";
import { ArrowUpRight } from "lucide-react";

interface QuickRepliesProps {
  questions: string[];
  onSelect: (question: string) => void;
  disabled?: boolean;
  label?: string;
  compact?: boolean;
}

export const QuickReplies: React.FC<QuickRepliesProps> = ({
  questions,
  onSelect,
  disabled = false,
  label,
  compact = false,
}) => {
  if (!questions.length) return null;

  return (
    <div className="space-y-1.5" aria-label="Suggested questions">
      {label && (
        <div className="px-0.5 text-[10.5px] font-bold uppercase tracking-wider text-[#5A6B6F]">
          {label}
        </div>
      )}
      <div className="flex flex-wrap gap-1.5">
        {questions.map((q) => (
          <button
            key={q}
            type="button"
            disabled={disabled}
            onClick={() => onSelect(q)}
            className={`group inline-flex cursor-pointer items-center gap-1 rounded-full border border-[#00798C]/25 bg-white text-left font-semibold text-[#005B69] transition-all hover:border-[#00798C] hover:bg-[#00798C] hover:text-white disabled:cursor-not-allowed disabled:opacity-50 ${
              compact ? "px-2.5 py-1 text-[11px]" : "px-2.5 py-1 text-[11.5px]"
            }`}
            style={{ boxShadow: "0 1px 3px rgba(15, 35, 39, 0.05)" }}
          >
            <span>{q}</span>
            <ArrowUpRight className="h-3 w-3 shrink-0 opacity-60 transition-transform group-hover:translate-x-0.5 group-hover:-translate-y-0.5 group-hover:opacity-100" />
          </button>
        ))}
      </div>
    </div>
  );
};
