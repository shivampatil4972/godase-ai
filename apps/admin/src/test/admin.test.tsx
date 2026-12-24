import React from "react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";

const mockReplace = vi.fn();
const mockRouter = { replace: mockReplace, push: vi.fn() };
let mockPathname = "/";

vi.mock("next/navigation", () => ({
  useRouter: () => mockRouter,
  usePathname: () => mockPathname,
}));

vi.mock("next/link", () => ({
  default: ({ href, children, ...rest }: any) =>
    React.createElement("a", { href, ...rest }, children),
}));

import { AdminShell } from "../components/AdminShell";
import AuditLogsPage from "../app/audit-logs/page";
import UsersPage from "../app/users/page";
import AnalyticsPage from "../app/analytics/page";

function seedSession(role: string, id = "u-1") {
  window.localStorage.setItem("godase_ai_admin_token", "fake-jwt-token");
  window.localStorage.setItem(
    "godase_ai_admin_user",
    JSON.stringify({
      id,
      email: `${role}@godaseconsultancy.dev`,
      full_name: `Test ${role}`,
      role,
      is_active: true,
      last_login_at: null,
      created_at: new Date().toISOString(),
    })
  );
}

describe("GODASE AI Admin Dashboard", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
    window.localStorage.clear();
    mockReplace.mockReset();
    mockPathname = "/";
  });

  it("blocks unauthorized role access to restricted admin routes via AdminShell RBAC guard", async () => {
    mockPathname = "/settings";
    seedSession("support_agent", "sup-1");
    vi.stubGlobal(
      "fetch",
      vi.fn(async () =>
        new Response(
          JSON.stringify({
            id: "sup-1",
            email: "support_agent@godaseconsultancy.dev",
            full_name: "Test support_agent",
            role: "support_agent",
            is_active: true,
            last_login_at: null,
            created_at: new Date().toISOString(),
          }),
          { status: 200 }
        )
      )
    );

    render(
      <AdminShell title="Settings" subtitle="Platform settings">
        {() => <div>Secret Settings Content</div>}
      </AdminShell>
    );

    await waitFor(() => {
      expect(screen.getByText(/Access restricted/i)).toBeInTheDocument();
    });
    expect(screen.queryByText("Secret Settings Content")).not.toBeInTheDocument();
    expect(screen.queryByRole("link", { name: "Admin Users" })).not.toBeInTheDocument();
  });

  it("renders Security Audit Logs table rows and supports limit changes", async () => {
    mockPathname = "/audit-logs";
    seedSession("super_admin", "sa-1");
    const fetchMock = vi.fn(async (url: RequestInfo | URL) => {
      const u = String(url);
      if (u.endsWith("/admin/auth/me")) {
        return new Response(
          JSON.stringify({
            id: "sa-1",
            email: "super_admin@godaseconsultancy.dev",
            full_name: "Super Admin",
            role: "super_admin",
            is_active: true,
            last_login_at: null,
            created_at: new Date().toISOString(),
          }),
          { status: 200 }
        );
      }
      if (u.includes("/admin/audit-logs")) {
        return new Response(
          JSON.stringify([
            {
              id: "log-1",
              actor_email: "super_admin@godaseconsultancy.dev",
              actor_role: "super_admin",
              action: "lead_updated",
              resource_type: "lead",
              resource_id: "lead-123",
              details: { status: "qualified" },
              ip_masked: "127.0.0.0",
              created_at: new Date().toISOString(),
            },
          ]),
          { status: 200 }
        );
      }
      return new Response("{}", { status: 404 });
    });
    vi.stubGlobal("fetch", fetchMock);

    render(<AuditLogsPage />);

    await waitFor(() => {
      expect(screen.getByText("lead_updated")).toBeInTheDocument();
      expect(screen.getByText("127.0.0.0")).toBeInTheDocument();
    });

    fireEvent.change(screen.getByLabelText("Audit Log Limit"), { target: { value: "100" } });
    await waitFor(() => {
      expect(fetchMock.mock.calls.some((c) => String(c[0]).includes("limit=100"))).toBe(true);
    });
  });

  it("prevents super admin from toggling their own account in UsersPage", async () => {
    mockPathname = "/users";
    seedSession("super_admin", "sa-1");
    vi.stubGlobal(
      "fetch",
      vi.fn(async (url: RequestInfo | URL) => {
        const u = String(url);
        if (u.endsWith("/admin/auth/me")) {
          return new Response(
            JSON.stringify({
              id: "sa-1",
              email: "super_admin@godaseconsultancy.dev",
              full_name: "Primary Admin",
              role: "super_admin",
              is_active: true,
              last_login_at: null,
              created_at: new Date().toISOString(),
            }),
            { status: 200 }
          );
        }
        if (u.endsWith("/admin/users")) {
          return new Response(
            JSON.stringify([
              {
                id: "sa-1",
                email: "super_admin@godaseconsultancy.dev",
                full_name: "Primary Admin",
                role: "super_admin",
                is_active: true,
                last_login_at: null,
                created_at: new Date().toISOString(),
              },
              {
                id: "mgr-2",
                email: "mgr@godaseconsultancy.dev",
                full_name: "Team Manager",
                role: "manager",
                is_active: true,
                last_login_at: null,
                created_at: new Date().toISOString(),
              },
            ]),
            { status: 200 }
          );
        }
        return new Response("{}", { status: 404 });
      })
    );

    render(<UsersPage />);

    await waitFor(() => {
      expect(screen.getByText("Current Session")).toBeInTheDocument();
      expect(screen.getByRole("button", { name: "Disable" })).toBeInTheDocument();
    });
  });

  it("updates analytics time window cleanly and shows error message on API failure", async () => {
    mockPathname = "/analytics";
    seedSession("manager", "mgr-1");
    const fetchMock = vi.fn(async (url: RequestInfo | URL) => {
      const u = String(url);
      if (u.endsWith("/admin/auth/me")) {
        return new Response(
          JSON.stringify({
            id: "mgr-1",
            email: "mgr@godaseconsultancy.dev",
            full_name: "Manager",
            role: "manager",
            is_active: true,
            last_login_at: null,
            created_at: new Date().toISOString(),
          }),
          { status: 200 }
        );
      }
      if (u.includes("days=90")) {
        return new Response(JSON.stringify({ detail: "Database temporarily busy" }), { status: 503 });
      }
      if (u.includes("/admin/analytics")) {
        return new Response(
          JSON.stringify({
            avg_response_latency_ms: 82,
            handoff_count: 1,
            handoff_frequency_pct: 12.5,
            language_distribution: [{ language: "mr", count: 5 }],
            service_interest: [{ service: "Custom Business Software", count: 3 }],
            intent_distribution: [{ intent: "service_inquiry", count: 4 }],
            conversation_trends: [],
            lead_trends: [],
            unanswered_questions: [],
          }),
          { status: 200 }
        );
      }
      return new Response("{}", { status: 404 });
    });
    vi.stubGlobal("fetch", fetchMock);

    render(<AnalyticsPage />);

    await waitFor(() => {
      expect(screen.getByText("82 ms")).toBeInTheDocument();
      expect(screen.getByText("Handoffs (30d)")).toBeInTheDocument();
    });

    fireEvent.change(screen.getByLabelText("Analytics Time Window"), { target: { value: "90" } });
    await waitFor(() => {
      expect(screen.getByText(/Database temporarily busy/i)).toBeInTheDocument();
    });
  });
});
