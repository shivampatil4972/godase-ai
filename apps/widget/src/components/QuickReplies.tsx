import React from "react";

interface QuickRepliesProps {
  questions: string[];
  onSelect: (question: string) => void;
  disabled?: boolean;
}

export const QuickReplies: React.FC<QuickRepliesProps> = ({
  questions,
  onSelect,
  disabled = false,
}) => {
  if (!questions.length) return null;

  return (
    <div className="flex flex-wrap gap-1.5" aria-label="Suggested questions">
      {questions.map((q) => (
        <button
          key={q}
          type="button"
          disabled={disabled}
          onClick={() => onSelect(q)}
          className="rounded-full border border-[#00798C]/25 bg-[#E3F6F8] px-3 py-1.5 text-left text-[12px] font-semibold text-[#00606F] transition hover:border-[#00798C] hover:bg-[#00798C] hover:text-white disabled:opacity-50"
        >
          {q}
        </button>
      ))}
    </div>
  );
};
