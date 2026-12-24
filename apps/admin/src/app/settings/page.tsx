"use client";

import React, { useEffect, useState } from "react";
import { AdminShell } from "@/components/AdminShell";
import { adminApi, type AdminUserInfo } from "@/lib/api";

function SettingsForm({ user }: { user: AdminUserInfo }) {
  const [settings, setSettings] = useState<any>(null);
  const [chatbotName, setChatbotName] = useState("");
  const [tagline, setTagline] = useState("");
  const [provider, setProvider] = useState("auto");
  const [welcomeEn, setWelcomeEn] = useState("");
  const [welcomeMr, setWelcomeMr] = useState("");
  const [welcomeHi, setWelcomeHi] = useState("");
  const [suggestedEn, setSuggestedEn] = useState("");
  const [suggestedMr, setSuggestedMr] = useState("");
  const [suggestedHi, setSuggestedHi] = useState("");
  const [allowedOrigins, setAllowedOrigins] = useState("*");
  const [retentionAnalytics, setRetentionAnalytics] = useState(90);
  const [retentionLeads, setRetentionLeads] = useState(540);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  const applySettings = (s: any) => {
    setSettings(s);
    setChatbotName(s.widget_config.chatbot_name);
    setTagline(s.widget_config.tagline);
    setWelcomeEn(s.widget_config.welcome_messages.en || "");
    setWelcomeMr(s.widget_config.welcome_messages.mr || "");
    setWelcomeHi(s.widget_config.welcome_messages.hi || "");
    setSuggestedEn((s.widget_config.suggested_questions.en || []).join("\n"));
    setSuggestedMr((s.widget_config.suggested_questions.mr || []).join("\n"));
    setSuggestedHi((s.widget_config.suggested_questions.hi || []).join("\n"));
    setProvider(s.ai_provider.provider || "auto");
    setAllowedOrigins(s.widget_security?.allowed_origins || "*");
    setRetentionAnalytics(s.retention_policy?.retention_days_analytics ?? 90);
    setRetentionLeads(s.retention_policy?.retention_days_leads_chats ?? 540);
  };

  useEffect(() => {
    adminApi
      .getSettings()
      .then(applySettings)
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load settings."));
  }, []);

  if (error && !settings) {
    return (
      <div className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
        {error}
      </div>
    );
  }
  if (!settings) return <div className="text-sm text-[#647477]">Loading configuration...</div>;

  const diag = settings.ai_provider?.diagnostics;

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setStatusMsg(null);
    setError(null);
    setSaving(true);
    try {
      const updated = await adminApi.updateSettings({
        chatbot_name: chatbotName,
        tagline,
        ai_provider: provider,
        widget_allowed_origins: allowedOrigins,
        retention_days_analytics: retentionAnalytics,
        retention_days_leads_chats: retentionLeads,
        welcome_messages: {
          ...settings.widget_config.welcome_messages,
          en: welcomeEn,
          mr: welcomeMr,
          hi: welcomeHi,
        },
        suggested_questions: {
          ...settings.widget_config.suggested_questions,
          en: suggestedEn
            .split("\n")
            .map((x) => x.trim())
            .filter(Boolean),
          mr: suggestedMr
            .split("\n")
            .map((x) => x.trim())
            .filter(Boolean),
          hi: suggestedHi
            .split("\n")
            .map((x) => x.trim())
            .filter(Boolean),
        },
      });
      applySettings(updated);
      setStatusMsg("Settings saved to database.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to update settings.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-6">
      {error && (
        <div className="rounded-xl border border-red-200 bg-red-50 px-4 py-2.5 text-sm font-medium text-red-700">
          {error}
        </div>
      )}
      {statusMsg && (
        <div className="rounded-xl bg-emerald-50 px-4 py-2.5 text-sm font-medium text-emerald-800">
          {statusMsg}
        </div>
      )}

      <div className="rounded-2xl border border-black/10 bg-white p-5 text-sm">
        <h2 className="text-base font-bold">AI Provider Connection Diagnostics</h2>
        <div className="mt-2 grid grid-cols-1 gap-2 sm:grid-cols-3 text-xs">
          <div className="rounded-xl bg-[#F4F4F6] p-3">
            Active Runtime Mode: <strong>{diag?.active_provider}</strong>
          </div>
          <div className="rounded-xl bg-[#F4F4F6] p-3">
            Gemini API Key:{" "}
            <strong>{diag?.gemini_configured ? "Configured" : "Not configured in .env"}</strong>
          </div>
          <div className="rounded-xl bg-[#F4F4F6] p-3">
            OpenAI API Key:{" "}
            <strong>{diag?.openai_configured ? "Configured" : "Not configured in .env"}</strong>
          </div>
        </div>
      </div>

      <form onSubmit={handleSave} className="space-y-4 rounded-2xl border border-black/10 bg-white p-5">
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div>
            <label className="mb-1 block text-xs font-bold uppercase text-[#647477]">
              Chatbot Name
            </label>
            <input
              type="text"
              value={chatbotName}
              onChange={(e) => setChatbotName(e.target.value)}
              className="w-full rounded-xl border border-black/15 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="mb-1 block text-xs font-bold uppercase text-[#647477]">
              Tagline
            </label>
            <input
              type="text"
              value={tagline}
              onChange={(e) => setTagline(e.target.value)}
              className="w-full rounded-xl border border-black/15 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="mb-1 block text-xs font-bold uppercase text-[#647477]">
              AI Provider Policy
            </label>
            <select
              value={provider}
              onChange={(e) => setProvider(e.target.value)}
              className="w-full rounded-xl border border-black/15 px-3 py-2 text-sm"
            >
              <option value="auto">auto (Use configured API key or local_grounded)</option>
              <option value="gemini">gemini</option>
              <option value="openai">openai</option>
              <option value="local_grounded">local_grounded (Offline RAG)</option>
            </select>
          </div>
          <div>
            <label className="mb-1 block text-xs font-bold uppercase text-[#647477]">
              Allowed Widget Origins
            </label>
            <input
              type="text"
              value={allowedOrigins}
              onChange={(e) => setAllowedOrigins(e.target.value)}
              className="w-full rounded-xl border border-black/15 px-3 py-2 text-sm"
            />
          </div>
        </div>

        <div>
          <label className="mb-1 block text-xs font-bold uppercase text-[#647477]">
            English Welcome Message
          </label>
          <textarea
            rows={3}
            value={welcomeEn}
            onChange={(e) => setWelcomeEn(e.target.value)}
            className="w-full rounded-xl border border-black/15 px-3 py-2 text-sm"
          />
        </div>
        <div>
          <label className="mb-1 block text-xs font-bold uppercase text-[#647477]">
            Marathi Welcome Message (मराठी)
          </label>
          <textarea
            rows={3}
            value={welcomeMr}
            onChange={(e) => setWelcomeMr(e.target.value)}
            className="w-full rounded-xl border border-black/15 px-3 py-2 text-sm"
          />
        </div>
        <div>
          <label className="mb-1 block text-xs font-bold uppercase text-[#647477]">
            Hindi Welcome Message (हिंदी)
          </label>
          <textarea
            rows={3}
            value={welcomeHi}
            onChange={(e) => setWelcomeHi(e.target.value)}
            className="w-full rounded-xl border border-black/15 px-3 py-2 text-sm"
          />
        </div>
        <div>
          <label className="mb-1 block text-xs font-bold uppercase text-[#647477]">
            Suggested Starter Questions (English — One Per Line)
          </label>
          <textarea
            rows={4}
            value={suggestedEn}
            onChange={(e) => setSuggestedEn(e.target.value)}
            className="w-full rounded-xl border border-black/15 px-3 py-2 text-sm"
          />
        </div>
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div>
            <label className="mb-1 block text-xs font-bold uppercase text-[#647477]">
              Suggested Starter Questions (Marathi — One Per Line)
            </label>
            <textarea
              rows={3}
              value={suggestedMr}
              onChange={(e) => setSuggestedMr(e.target.value)}
              className="w-full rounded-xl border border-black/15 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="mb-1 block text-xs font-bold uppercase text-[#647477]">
              Suggested Starter Questions (Hindi — One Per Line)
            </label>
            <textarea
              rows={3}
              value={suggestedHi}
              onChange={(e) => setSuggestedHi(e.target.value)}
              className="w-full rounded-xl border border-black/15 px-3 py-2 text-sm"
            />
          </div>
        </div>

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div>
            <label className="mb-1 block text-xs font-bold uppercase text-[#647477]">
              Analytics Retention (Days)
            </label>
            <input
              type="number"
              min={7}
              max={3650}
              value={retentionAnalytics}
              onChange={(e) => setRetentionAnalytics(Number(e.target.value))}
              className="w-full rounded-xl border border-black/15 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="mb-1 block text-xs font-bold uppercase text-[#647477]">
              Leads &amp; Chats Retention (Days)
            </label>
            <input
              type="number"
              min={30}
              max={3650}
              value={retentionLeads}
              onChange={(e) => setRetentionLeads(Number(e.target.value))}
              className="w-full rounded-xl border border-black/15 px-3 py-2 text-sm"
            />
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <button
            type="submit"
            disabled={saving}
            className="rounded-xl bg-[#00798C] px-5 py-2.5 text-xs font-bold text-white hover:bg-[#00606F] disabled:opacity-50"
          >
            {saving ? "Saving..." : "Save Configuration"}
          </button>
          {user.role === "super_admin" && (
            <button
              type="button"
              onClick={() => {
                setError(null);
                setStatusMsg(null);
                void adminApi
                  .runRetentionPurge()
                  .then((r) => setStatusMsg(`Retention purge completed: ${JSON.stringify(r)}`))
                  .catch((err) =>
                    setError(err instanceof Error ? err.message : "Failed to run retention purge.")
                  );
              }}
              className="rounded-xl border border-red-200 px-4 py-2.5 text-xs font-bold text-red-700 hover:bg-red-50"
            >
              Run Data Retention Purge
            </button>
          )}
        </div>
      </form>
    </div>
  );
}

export default function SettingsPage() {
  return (
    <AdminShell
      title="Assistant & Platform Settings"
      subtitle="Configure widget welcome copy, starter questions, AI provider, origins, and data retention"
    >
      {(user) => <SettingsForm user={user} />}
    </AdminShell>
  );
}
