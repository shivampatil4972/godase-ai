import React from "react";
import { CheckCircle2, FileText } from "lucide-react";
import type { ProjectBrief } from "@godase-ai/shared-types";

interface ProjectBriefCardProps {
  brief: ProjectBrief;
  reviewed: boolean;
  onApproveForSubmission: () => void;
}

export const ProjectBriefCard: React.FC<ProjectBriefCardProps> = ({
  brief,
  reviewed,
  onApproveForSubmission,
}) => {
  return (
    <div className="rounded-2xl border border-[#00798C]/30 bg-white p-3.5 text-xs text-[#141413] shadow-sm">
      <div className="mb-2 flex items-center justify-between gap-2 border-b border-[#F4F4F6] pb-2">
        <div className="flex items-center gap-1.5 font-bold text-[#00606F]">
          <FileText className="h-4 w-4 text-[#00798C]" />
          <span>Structured Project Brief</span>
        </div>
        <span className="rounded-full bg-[#E3F6F8] px-2 py-0.5 text-[10px] font-bold text-[#00798C]">
          Review Before Submit
        </span>
      </div>

      <h3 className="text-[13px] font-bold text-[#141413]">{brief.project_title}</h3>
      <p className="mt-1 text-[#50504C]">{brief.customer_business_overview}</p>

      <div className="mt-2 space-y-1.5">
        <div>
          <span className="font-semibold text-[#141413]">Problem: </span>
          <span className="text-[#50504C]">{brief.problem_statement}</span>
        </div>
        <div>
          <span className="font-semibold text-[#141413]">Proposed Solution: </span>
          <span className="text-[#50504C]">{brief.proposed_solution}</span>
        </div>
        <div>
          <span className="font-semibold text-[#141413]">Functional Requirements:</span>
          <ul className="mt-0.5 list-disc pl-4 text-[#50504C]">
            {brief.functional_requirements.map((item, idx) => (
              <li key={idx}>{item}</li>
            ))}
          </ul>
        </div>
        <div>
          <span className="font-semibold text-[#141413]">Technical Considerations:</span>
          <ul className="mt-0.5 list-disc pl-4 text-[#50504C]">
            {brief.technical_considerations.map((item, idx) => (
              <li key={idx}>{item}</li>
            ))}
          </ul>
        </div>
        <div>
          <span className="font-semibold text-[#141413]">Integrations: </span>
          <span className="text-[#50504C]">{brief.integrations.join(", ")}</span>
        </div>
        <div>
          <span className="font-semibold text-[#141413]">Expected Users: </span>
          <span className="text-[#50504C]">{brief.expected_users}</span>
        </div>
        {brief.pending_questions.length > 0 && (
          <div>
            <span className="font-semibold text-[#141413]">Pending Discovery Questions:</span>
            <ul className="mt-0.5 list-disc pl-4 text-[#50504C]">
              {brief.pending_questions.map((q, idx) => (
                <li key={idx}>{q}</li>
              ))}
            </ul>
          </div>
        )}
        <div className="rounded-xl bg-amber-50 p-2 text-[11px] text-amber-900">
          <span className="font-semibold">Requires GCS Confirmation: </span>
          {brief.confirmation_required_items.join(" • ")}
        </div>
        <p className="text-[11px] font-medium text-[#00606F]">{brief.recommended_next_action}</p>
      </div>

      {!reviewed && (
        <button
          type="button"
          onClick={onApproveForSubmission}
          className="mt-3 flex w-full items-center justify-center gap-1.5 rounded-xl bg-[#00798C] px-3 py-2 text-xs font-bold text-white transition hover:bg-[#00606F]"
        >
          <CheckCircle2 className="h-3.5 w-3.5" />
          <span>Confirm Brief & Submit Enquiry</span>
        </button>
      )}
    </div>
  );
};
