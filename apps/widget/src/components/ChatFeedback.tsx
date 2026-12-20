import React, { useState } from "react";
import { ThumbsDown, ThumbsUp } from "lucide-react";

interface ChatFeedbackProps {
  messageId: string;
  onRate: (messageId: string, rating: "up" | "down") => void;
}

export const ChatFeedback: React.FC<ChatFeedbackProps> = ({ messageId, onRate }) => {
  const [selected, setSelected] = useState<"up" | "down" | null>(null);

  const handleSelect = (rating: "up" | "down") => {
    if (selected === rating) return;
    setSelected(rating);
    onRate(messageId, rating);
  };

  return (
    <div className="flex items-center gap-1" aria-label="Message helpfulness feedback">
      <button
        type="button"
        onClick={() => handleSelect("up")}
        aria-label="Helpful response"
        aria-pressed={selected === "up"}
        className={`rounded p-1 transition ${
          selected === "up"
            ? "bg-[#E3F6F8] text-[#00798C]"
            : "text-[#8B8F96] hover:bg-[#F4F4F6] hover:text-[#141413]"
        }`}
      >
        <ThumbsUp className="h-3 w-3" />
      </button>
      <button
        type="button"
        onClick={() => handleSelect("down")}
        aria-label="Unhelpful response"
        aria-pressed={selected === "down"}
        className={`rounded p-1 transition ${
          selected === "down"
            ? "bg-amber-50 text-amber-700"
            : "text-[#8B8F96] hover:bg-[#F4F4F6] hover:text-[#141413]"
        }`}
      >
        <ThumbsDown className="h-3 w-3" />
      </button>
    </div>
  );
};
