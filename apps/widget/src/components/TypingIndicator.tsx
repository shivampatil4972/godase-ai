import React from "react";

export const TypingIndicator: React.FC<{ label?: string }> = ({
  label = "GODASE AI is thinking...",
}) => {
  return (
    <div className="gcs-bubble-assistant inline-flex items-center gap-2.5 px-3.5 py-2.5">
      <div className="flex items-center gap-1" aria-label={label}>
        <span className="gcs-dot-1 h-2 w-2 rounded-full bg-[#00798C]" />
        <span className="gcs-dot-2 h-2 w-2 rounded-full bg-[#00A5BE]" />
        <span className="gcs-dot-3 h-2 w-2 rounded-full bg-[#FCC53D]" />
      </div>
      <span className="text-xs font-medium text-[#5A6B6F]">{label}</span>
    </div>
  );
};
