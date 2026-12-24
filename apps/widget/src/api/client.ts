import type {
  ChatMessageDTO,
  ChatResponseDTO,
  LeadCreatePayload,
  SupportedLanguage,
  WidgetConfig,
} from "@godase-ai/shared-types";

export interface CreateSessionResponse {
  id: string;
  visitor_id: string;
  language: SupportedLanguage;
  preferred_language: SupportedLanguage;
  is_demo: boolean;
  created_at: string;
}

export class WidgetApiClient {
  private readonly baseUrl: string;

  constructor(apiBaseUrl: string) {
    this.baseUrl = apiBaseUrl.replace(/\/+$/, "");
  }

  private endpoint(path: string): string {
    return `${this.baseUrl}${path.startsWith("/") ? path : `/${path}`}`;
  }

  async getWidgetConfig(): Promise<WidgetConfig> {
    const res = await fetch(this.endpoint("/config/widget"));
    if (!res.ok) {
      throw new Error(`Failed to load widget configuration (${res.status})`);
    }
    return (await res.json()) as WidgetConfig;
  }

  async createSession(
    preferredLanguage: SupportedLanguage,
    isDemo: boolean
  ): Promise<CreateSessionResponse> {
    const res = await fetch(this.endpoint("/chat/sessions"), {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        preferred_language: preferredLanguage,
        origin: typeof window !== "undefined" ? window.location.origin : "widget",
        is_demo: isDemo,
      }),
    });
    if (!res.ok) {
      throw new Error(`Unable to start chat session (${res.status})`);
    }
    return (await res.json()) as CreateSessionResponse;
  }

  async getMessages(sessionId: string): Promise<ChatMessageDTO[]> {
    const res = await fetch(this.endpoint(`/chat/sessions/${sessionId}/messages`));
    if (!res.ok) {
      throw new Error(`Failed to load session history (${res.status})`);
    }
    return (await res.json()) as ChatMessageDTO[];
  }

  async resetSession(sessionId: string): Promise<CreateSessionResponse> {
    const res = await fetch(this.endpoint(`/chat/sessions/${sessionId}/reset`), {
      method: "POST",
    });
    if (!res.ok) {
      throw new Error(`Failed to reset session (${res.status})`);
    }
    return (await res.json()) as CreateSessionResponse;
  }

  async sendMessageStream(
    sessionId: string,
    content: string,
    language: SupportedLanguage,
    onToken: (chunk: string) => void,
    signal?: AbortSignal
  ): Promise<ChatResponseDTO> {
    const res = await fetch(this.endpoint("/chat/messages"), {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      signal,
      body: JSON.stringify({
        session_id: sessionId,
        content,
        language,
        stream: true,
      }),
    });

    if (!res.ok) {
      const errBody = await res.json().catch(() => ({}));
      throw new Error(errBody.detail || `Chat error (${res.status})`);
    }

    const contentType = res.headers.get("content-type") || "";
    if (!contentType.includes("text/event-stream") || !res.body) {
      return (await res.json()) as ChatResponseDTO;
    }

    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    let finalPayload: ChatResponseDTO | null = null;

    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });

      const events = buffer.split(/\r?\n\r?\n/);
      buffer = events.pop() || "";

      for (const rawEvent of events) {
        const lines = rawEvent.split(/\r?\n/);
        let eventName = "message";
        let dataLine = "";
        for (const line of lines) {
          if (line.startsWith("event:")) eventName = line.slice(6).trim();
          if (line.startsWith("data:")) dataLine += line.slice(5).trim();
        }
        if (!dataLine) continue;
        try {
          if (eventName === "token") {
            const parsed = JSON.parse(dataLine) as { text: string };
            onToken(parsed.text);
          } else if (eventName === "done") {
            finalPayload = JSON.parse(dataLine) as ChatResponseDTO;
          }
        } catch {
          // Ignore malformed partial SSE frames
        }
      }
    }

    if (!finalPayload) {
      throw new Error("Stream ended without final response payload.");
    }
    return finalPayload;
  }

  async submitLead(payload: LeadCreatePayload): Promise<{ id: string; priority: string; status: string }> {
    const res = await fetch(this.endpoint("/leads"), {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!res.ok) {
      const errBody = await res.json().catch(() => ({}));
      throw new Error(errBody.detail || `Lead submission failed (${res.status})`);
    }
    return (await res.json()) as { id: string; priority: string; status: string };
  }

  async createHandoff(
    sessionId: string,
    reason: string,
    triggerType = "customer_request",
    customerContact?: Record<string, string>,
    isDemo = false
  ): Promise<{ id: string; status: string; notification_dispatched: boolean }> {
    const res = await fetch(this.endpoint("/handoff"), {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        session_id: sessionId,
        trigger_type: triggerType,
        reason,
        customer_contact: customerContact || null,
        is_demo: isDemo,
      }),
    });
    if (!res.ok) {
      const errBody = await res.json().catch(() => ({}));
      throw new Error(errBody.detail || `Escalation failed (${res.status})`);
    }
    return (await res.json()) as { id: string; status: string; notification_dispatched: boolean };
  }

  async submitFeedback(sessionId: string, messageId: string, rating: "up" | "down"): Promise<void> {
    await fetch(this.endpoint("/feedback"), {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        session_id: sessionId,
        message_id: messageId,
        rating,
      }),
    });
  }
}
