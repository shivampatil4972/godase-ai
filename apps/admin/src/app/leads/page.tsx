"use client";

import React, { useCallback, useEffect, useState } from "react";
import { Download, Search } from "lucide-react";
import { AdminShell } from "@/components/AdminShell";
import { adminApi, type AdminUserInfo } from "@/lib/api";

const STATUS_OPTIONS = [
  "new",
  "contacted",
  "qualified",
  "in_discussion",
  "converted",
  "closed",
  "not_interested",
];

const PRIORITY_OPTIONS = ["high", "medium", "low"];

function LeadsManager({
  user,
  includeDemo,
  onShowDemo,
}: {
  user: AdminUserInfo;
  includeDemo: boolean;
  onShowDemo: () => void;
}) {
  const [leads, setLeads] = useState<any[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const pageSize = 20;
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [priorityFilter, setPriorityFilter] = useState("");
  const [selected, setSelected] = useState<any>(null);
  const [notesDraft, setNotesDraft] = useState("");
  const [statusDraft, setStatusDraft] = useState("");
  const [priorityDraft, setPriorityDraft] = useState("medium");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  const canExport = user.role === "super_admin" || user.role === "manager";

  useEffect(() => {
    setPage(1);
    setSelected(null);
  }, [search, statusFilter, priorityFilter, includeDemo]);

  const loadLeads = useCallback(async () => {
    setError(null);
    try {
      const res = await adminApi.listLeads({
        search: search || undefined,
        status: statusFilter || undefined,
        priority: priorityFilter || undefined,
        includeDemo,
        page,
      });
      setLeads(res.items);
      setTotal(res.total);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to load leads.");
    }
  }, [search, statusFilter, priorityFilter, includeDemo, page]);

  useEffect(() => {
    const t = setTimeout(() => {
      void loadLeads();
    }, 150);
    return () => clearTimeout(t);
  }, [loadLeads]);

  const openDetail = async (id: string) => {
    setError(null);
    setNotice(null);
    try {
      const detail = await adminApi.getLeadDetail(id);
      setSelected(detail);
      setNotesDraft(detail.lead.internal_notes || "");
      setStatusDraft(detail.lead.status);
      setPriorityDraft(detail.lead.priority);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to load lead details.");
    }
  };

  const handleSave = async () => {
    if (!selected) return;
    setSaving(true);
    setError(null);
    setNotice(null);
    try {
      await adminApi.updateLead(selected.lead.id, {
        status: statusDraft,
        priority: priorityDraft,
        internal_notes: notesDraft,
      });
      await openDetail(selected.lead.id);
      await loadLeads();
      setNotice("Lead changes saved.");
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to update lead.");
    } finally {
      setSaving(false);
    }
  };

  const handleExport = async () => {
    setError(null);
    try {
      const csvText = await adminApi.exportLeadsCsv(includeDemo);
      const blob = new Blob([csvText], { type: "text/csv;charset=utf-8;" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "godase_ai_leads.csv";
      a.click();
      URL.revokeObjectURL(url);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to export leads.");
    }
  };

  const totalPages = Math.max(1, Math.ceil(total / pageSize));

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-black/10 bg-white p-4">
        <div className="flex flex-1 flex-wrap items-center gap-2">
          <div className="relative min-w-[220px] flex-1">
            <Search className="absolute top-2.5 left-3 h-4 w-4 text-[#8B8F96]" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search name, email, service..."
              className="w-full rounded-xl border border-black/15 py-2 pr-3 pl-9 text-sm focus:border-[#00798C] focus:outline-none"
            />
          </div>
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="rounded-xl border border-black/15 bg-white px-3 py-2 text-sm"
          >
            <option value="">All Statuses</option>
            {STATUS_OPTIONS.map((s) => (
              <option key={s} value={s}>
                {s}
              </option>
            ))}
          </select>
          <select
            value={priorityFilter}
            onChange={(e) => setPriorityFilter(e.target.value)}
            className="rounded-xl border border-black/15 bg-white px-3 py-2 text-sm"
          >
            <option value="">All Priorities</option>
            <option value="high">high</option>
            <option value="medium">medium</option>
            <option value="low">low</option>
          </select>
        </div>

        {canExport && (
          <button
            type="button"
            onClick={() => void handleExport()}
            className="inline-flex items-center gap-1.5 rounded-xl bg-[#00798C] px-4 py-2 text-sm font-semibold text-white hover:bg-[#00606F]"
          >
            <Download className="h-4 w-4" />
            <span>Export CSV ({total})</span>
          </button>
        )}
      </div>

      {error && <div className="rounded-xl bg-red-50 p-3 text-sm text-red-700">{error}</div>}
      {notice && <div className="rounded-xl bg-emerald-50 p-3 text-sm text-emerald-800">{notice}</div>}

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-12">
        <div className="space-y-3 xl:col-span-7">
          <div className="overflow-x-auto rounded-2xl border border-black/10 bg-white">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-black/10 bg-[#F4F4F6] text-xs uppercase text-[#647477]">
                <tr>
                  <th className="px-4 py-3">Customer</th>
                  <th className="px-4 py-3">Service</th>
                  <th className="px-4 py-3">Priority</th>
                  <th className="px-4 py-3">Status</th>
                </tr>
              </thead>
              <tbody>
                {leads.map((l) => (
                  <tr
                    key={l.id}
                    onClick={() => void openDetail(l.id)}
                    className={`cursor-pointer border-b border-black/5 hover:bg-[#E3F6F8]/50 ${
                      selected?.lead?.id === l.id ? "bg-[#E3F6F8]/70" : ""
                    }`}
                  >
                    <td className="px-4 py-3">
                      <div className="font-semibold text-[#141413]">
                        {l.full_name}{" "}
                        {l.is_demo && (
                          <span className="ml-1 rounded bg-amber-100 px-1.5 py-0.5 text-[10px] font-bold text-amber-800">
                            DEMO
                          </span>
                        )}
                      </div>
                      <div className="text-xs text-[#647477]">{l.email}</div>
                    </td>
                    <td className="px-4 py-3 text-xs font-medium">{l.interested_service}</td>
                    <td className="px-4 py-3">
                      <span className="rounded-full bg-[#FCC53D]/30 px-2.5 py-0.5 text-xs font-bold uppercase">
                        {l.priority}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-xs font-semibold capitalize">{l.status}</td>
                  </tr>
                ))}
                {leads.length === 0 && (
                  <tr>
                    <td colSpan={4} className="px-4 py-8 text-center text-sm text-[#647477]">
                      <div className="space-y-2">
                        <p>
                          {includeDemo
                            ? "No leads match your current filter."
                            : "No production leads found. Leads submitted from the Demo page require 'Include Synthetic Demo Records'."}
                        </p>
                        {!includeDemo && (
                          <button
                            type="button"
                            onClick={onShowDemo}
                            className="inline-flex items-center rounded-xl bg-[#00798C] px-3.5 py-1.5 text-xs font-bold text-white hover:bg-[#00606F]"
                          >
                            Show Synthetic Demo Leads
                          </button>
                        )}
                      </div>
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>

          {total > pageSize && (
            <div className="flex items-center justify-between rounded-2xl border border-black/10 bg-white px-4 py-2.5 text-xs text-[#647477]">
              <span>
                Page <strong>{page}</strong> of <strong>{totalPages}</strong> ({total} total)
              </span>
              <div className="flex gap-2">
                <button
                  type="button"
                  disabled={page <= 1}
                  onClick={() => setPage((p) => Math.max(1, p - 1))}
                  className="rounded-lg border border-black/15 px-3 py-1 font-semibold disabled:opacity-40"
                >
                  Previous
                </button>
                <button
                  type="button"
                  disabled={page >= totalPages}
                  onClick={() => setPage((p) => p + 1)}
                  className="rounded-lg border border-black/15 px-3 py-1 font-semibold disabled:opacity-40"
                >
                  Next
                </button>
              </div>
            </div>
          )}
        </div>

        <div className="rounded-2xl border border-black/10 bg-white p-5 xl:col-span-5">
          {!selected ? (
            <p className="text-sm text-[#647477]">
              Select a lead row to inspect full details and conversation history.
            </p>
          ) : (
            <div className="space-y-4 text-sm">
              <div className="border-b border-black/10 pb-3">
                <h2 className="text-lg font-bold">{selected.lead.full_name}</h2>
                <p className="text-xs text-[#647477]">
                  {selected.lead.email} • {selected.lead.phone} • Consent Verified:{" "}
                  {selected.lead.consent_given ? "Yes" : "No"}
                </p>
                <p className="mt-1 rounded-lg bg-[#E3F6F8] px-2.5 py-1.5 text-xs text-[#00606F]">
                  {selected.lead.priority_reason}
                </p>
              </div>

              <div>
                <h3 className="text-xs font-bold uppercase text-[#647477]">Requirement Summary</h3>
                <p className="mt-1 text-[#141413]">{selected.lead.project_description}</p>
              </div>

              {selected.lead.project_brief && (
                <div className="rounded-xl bg-[#F4F4F6] p-3 text-xs">
                  <div className="font-bold text-[#00606F]">
                    {selected.lead.project_brief.project_title}
                  </div>
                  <p className="mt-1 text-[#50504C]">
                    {selected.lead.project_brief.proposed_solution}
                  </p>
                </div>
              )}

              <div className="space-y-2 border-t border-black/10 pt-3">
                <div className="grid grid-cols-2 gap-2">
                  <div>
                    <label className="mb-1 block text-xs font-bold uppercase text-[#647477]">
                      Status Workflow
                    </label>
                    <select
                      value={statusDraft}
                      onChange={(e) => setStatusDraft(e.target.value)}
                      className="w-full rounded-xl border border-black/15 px-3 py-2 text-sm"
                    >
                      {STATUS_OPTIONS.map((s) => (
                        <option key={s} value={s}>
                          {s}
                        </option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="mb-1 block text-xs font-bold uppercase text-[#647477]">
                      Priority
                    </label>
                    <select
                      value={priorityDraft}
                      onChange={(e) => setPriorityDraft(e.target.value)}
                      className="w-full rounded-xl border border-black/15 px-3 py-2 text-sm"
                    >
                      {PRIORITY_OPTIONS.map((p) => (
                        <option key={p} value={p}>
                          {p}
                        </option>
                      ))}
                    </select>
                  </div>
                </div>
                <label className="block text-xs font-bold uppercase text-[#647477]">
                  Internal Notes
                </label>
                <textarea
                  rows={3}
                  value={notesDraft}
                  onChange={(e) => setNotesDraft(e.target.value)}
                  className="w-full rounded-xl border border-black/15 px-3 py-2 text-sm"
                />
                <button
                  type="button"
                  disabled={saving}
                  onClick={() => void handleSave()}
                  className="rounded-xl bg-[#00798C] px-4 py-2 text-xs font-bold text-white hover:bg-[#00606F]"
                >
                  {saving ? "Saving..." : "Save Lead Updates"}
                </button>
              </div>

              {selected.conversation_history?.length > 0 && (
                <div className="border-t border-black/10 pt-3">
                  <h3 className="mb-2 text-xs font-bold uppercase text-[#647477]">
                    Linked Conversation Transcript
                  </h3>
                  <div className="max-h-56 space-y-2 overflow-y-auto pr-1 text-xs">
                    {selected.conversation_history.map((m: any) => (
                      <div
                        key={m.id}
                        className={`rounded-xl p-2 ${
                          m.role === "user" ? "bg-[#E3F6F8]" : "bg-[#F4F4F6]"
                        }`}
                      >
                        <span className="font-bold uppercase">{m.role}: </span>
                        <span>{m.content}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default function LeadsPage() {
  const [includeDemo, setIncludeDemo] = useState(false);
  return (
    <AdminShell
      title="Lead Management"
      subtitle="Consent-verified business enquiries, transparent priorities, and project briefs"
      includeDemo={includeDemo}
      onToggleDemo={setIncludeDemo}
    >
      {(user) => (
        <LeadsManager user={user} includeDemo={includeDemo} onShowDemo={() => setIncludeDemo(true)} />
      )}
    </AdminShell>
  );
}
