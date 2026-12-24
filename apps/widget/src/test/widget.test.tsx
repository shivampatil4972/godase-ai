import React from "react";
import { describe, expect, it, vi, beforeEach } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { WidgetApp } from "../WidgetApp";
import { LeadConsentForm } from "../components/LeadConsentForm";
import { ProjectBriefCard } from "../components/ProjectBriefCard";

const mockConfig = {
  chatbot_name: "GODASE AI",
  tagline: "Your Business. Understood.",
  brand_colors: {
    primary: "#00798C",
    primary_dark: "#00606F",
    accent: "#FCC53D",
    ink: "#141413",
    surface: "#F4F4F6",
  },
  welcome_messages: {
    en: "Hello! Welcome to Godase Consultancy Services.\n\nI'm GODASE AI, your intelligent business assistant.",
    mr: "नमस्कार! Godase Consultancy Services मध्ये आपले स्वागत आहे.",
    hi: "नमस्ते! Godase Consultancy Services में आपका स्वागत है।",
  },
  suggested_questions: {
    en: ["What services does Godase Consultancy offer?"],
    mr: ["Godase Consultancy Services कोणत्या सेवा देते?"],
    hi: ["Godase Consultancy Services कौन-सी सेवाएं देती है?"],
  },
  supported_languages: ["en", "mr", "hi"] as const,
  prototype_disclaimer: "GODASE AI Prototype",
};

describe("GODASE AI Customer Widget", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it("opens from launcher, loads welcome message, and switches EN/MR/HI", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (url: RequestInfo | URL) => {
        const u = String(url);
        if (u.endsWith("/config/widget")) {
          return new Response(JSON.stringify(mockConfig), { status: 200 });
        }
        if (u.endsWith("/chat/sessions")) {
          return new Response(
            JSON.stringify({
              id: "11111111-1111-1111-1111-111111111111",
              visitor_id: "vis-1",
              language: "en",
              preferred_language: "en",
              is_demo: false,
              created_at: new Date().toISOString(),
            }),
            { status: 201 }
          );
        }
        return new Response("{}", { status: 404 });
      })
    );

    render(<WidgetApp apiUrl="http://localhost:8000/api/v1" />);
    const launcher = screen.getByRole("button", { name: /Open GODASE AI/i });
    fireEvent.click(launcher);

    await waitFor(() => {
      expect(screen.getByText(/Hello! Welcome to Godase Consultancy Services/i)).toBeInTheDocument();
    });

    fireEvent.click(screen.getByRole("button", { name: "मराठी" }));
    expect(screen.getByText(/नमस्कार! Godase Consultancy Services/i)).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "हिंदी" }));
    expect(screen.getByText(/नमस्ते! Godase Consultancy Services/i)).toBeInTheDocument();
  });

  it("renders ProjectBriefCard and enforces explicit consent in LeadConsentForm", async () => {
    const onApprove = vi.fn();
    render(
      <ProjectBriefCard
        reviewed={false}
        onApproveForSubmission={onApprove}
        brief={{
          project_title: "Order Portal for Sangola Pomegranate Farm",
          customer_business_overview: "Sangola grower & exporter",
          problem_statement: "Manual registers cause delays",
          proposed_solution: "Custom order and grading portal",
          functional_requirements: ["Lot grading", "Buyer invoices"],
          technical_considerations: ["100% source code ownership"],
          integrations: ["WhatsApp", "UPI"],
          expected_users: "15 staff",
          pending_questions: ["Timeline?"],
          confirmation_required_items: ["Exact price requires GCS confirmation"],
          recommended_next_action: "Review and submit",
        }}
      />
    );
    fireEvent.click(screen.getByRole("button", { name: /Confirm Brief & Submit Enquiry/i }));
    expect(onApprove).toHaveBeenCalledTimes(1);

    const onSubmitLead = vi.fn(async () => ({ id: "lead-1", priority: "high" }));
    render(
      <LeadConsentForm
        sessionId="11111111-1111-1111-1111-111111111111"
        onSubmit={onSubmitLead}
        onCancel={vi.fn()}
      />
    );

    fireEvent.change(screen.getByLabelText("Full Name"), { target: { value: "Suresh Mane" } });
    fireEvent.change(screen.getByLabelText("Phone Number"), { target: { value: "+919876543210" } });
    fireEvent.change(screen.getByLabelText("Email Address"), { target: { value: "suresh@example.com" } });
    fireEvent.change(screen.getByLabelText("Business Category"), { target: { value: "Agriculture" } });
    fireEvent.change(screen.getByLabelText("Project Description"), { target: { value: "Grading portal" } });

    // Submit without consent -> blocked
    fireEvent.click(screen.getByRole("button", { name: "Submit Enquiry" }));
    expect(onSubmitLead).not.toHaveBeenCalled();
    expect(screen.getByText(/check the consent box/i)).toBeInTheDocument();

    // Check consent and submit -> allowed
    fireEvent.click(screen.getByRole("checkbox"));
    fireEvent.click(screen.getByRole("button", { name: "Submit Enquiry" }));
    await waitFor(() => expect(onSubmitLead).toHaveBeenCalledTimes(1));
    expect(screen.getByText(/Enquiry Saved Successfully/i)).toBeInTheDocument();
  });

  it("supports dynamic defaultOpen updates and retries failed messages without duplicate bubbles", async () => {
    let msgCalls = 0;
    vi.stubGlobal(
      "fetch",
      vi.fn(async (url: RequestInfo | URL) => {
        const u = String(url);
        if (u.endsWith("/config/widget")) {
          return new Response(JSON.stringify(mockConfig), { status: 200 });
        }
        if (u.endsWith("/chat/sessions")) {
          return new Response(
            JSON.stringify({
              id: "22222222-2222-2222-2222-222222222222",
              visitor_id: "vis-retry",
              language: "en",
              preferred_language: "en",
              is_demo: false,
              created_at: new Date().toISOString(),
            }),
            { status: 201 }
          );
        }
        if (u.endsWith("/chat/messages")) {
          msgCalls += 1;
          if (msgCalls === 1) {
            return new Response(JSON.stringify({ detail: "Temporary upstream failure" }), {
              status: 503,
            });
          }
          const sse =
            'event: token\ndata: {"token":"Godase builds custom software."}\n\n' +
            'event: done\ndata: ' +
            JSON.stringify({
              message: {
                id: "assistant-1",
                session_id: "22222222-2222-2222-2222-222222222222",
                role: "assistant",
                content: "Godase builds custom software.",
                detected_language: "en",
                created_at: new Date().toISOString(),
              },
              suggested_actions: [],
              request_lead_consent: false,
              handoff_recommended: false,
            }) +
            "\n\n";
          return new Response(sse, {
            status: 200,
            headers: { "Content-Type": "text/event-stream" },
          });
        }
        return new Response("{}", { status: 404 });
      })
    );

    const { rerender } = render(<WidgetApp apiUrl="http://localhost:8000/api/v1" defaultOpen={false} />);
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();

    rerender(<WidgetApp apiUrl="http://localhost:8000/api/v1" defaultOpen={true} />);
    await waitFor(() => expect(screen.getByRole("dialog")).toBeInTheDocument());
    await waitFor(() =>
      expect(screen.getByText(/Hello! Welcome to Godase Consultancy Services/i)).toBeInTheDocument()
    );

    const input = screen.getByLabelText("Message GODASE AI");
    fireEvent.change(input, { target: { value: "Tell me about custom software" } });
    fireEvent.click(screen.getByRole("button", { name: "Send message" }));

    await waitFor(() => expect(screen.getByRole("button", { name: "Retry" })).toBeInTheDocument());
    expect(screen.queryByText("Tell me about custom software")).not.toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Retry" }));
    await waitFor(() =>
      expect(screen.getByText("Godase builds custom software.")).toBeInTheDocument()
    );
    expect(screen.getAllByText("Tell me about custom software")).toHaveLength(1);
  });
});
