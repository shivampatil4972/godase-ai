"use client";

import React, { useCallback, useEffect, useState } from "react";
import { RefreshCw } from "lucide-react";
import { AdminShell } from "@/components/AdminShell";
import { adminApi } from "@/lib/api";

const HANDOFF_STATUSES = ["pending", "assigned", "in_progress", "resolved", "cancelled"];

function HandoffQueue({
  includeDemo,
  onShowDemo,
}: {
  includeDemo: boolean;
  onShowDemo: () => void;
}) {
  const [items, setItems] = useState<any[]>([]);
  const [statusFilter, setStatusFilter] = useState("");
  const [notes, setNotes] = useState<Record<string, string>>({});
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(() => {
    setError(null);
    adminApi
      .listHandoffs(statusFilter || undefined, includeDemo)
      .then(setItems)
      .catch((err: unknown) => {
        setError(err instanceof Error ? err.message : "Failed to load handoff requests.");
      });
  }, [statusFilter, includeDemo]);

  useEffect(() => {
    load();
  }, [load]);

  const handleUpdate = async (id: string, status: string) => {
    setError(null);
    try {
      await adminApi.updateHandoff(id, { status, resolution_notes: notes[id] });
      load();
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to update handoff status.");
    }
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-black/10 bg-white p-4">
        <div className="flex items-center gap-3">
          <span className="text-xs font-bold uppercase text-[#647477]">Status:</span>
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="rounded-xl border border-black/15 px-3 py-1.5 text-sm"
          >
            <option value="">All</option>
            {HANDOFF_STATUSES.map((s) => (
              <option key={s} value={s}>
                {s}
              </option>
            ))}
          </select>
        </div>
        <button
          type="button"
          onClick={load}
          className="inline-flex items-center gap-1.5 rounded-xl border border-black/15 px-3 py-1.5 text-xs font-semibold text-[#141413] hover:bg-[#F4F4F6]"
        >
          <RefreshCw className="h-3.5 w-3.5" />
          <span>Refresh</span>
        </button>
      </div>

      {error && (
        <div className="rounded-xl border border-red-200 bg-red-50 p-3 text-sm text-red-700">
          {error}
        </div>
      )}

      <div className="space-y-3">
        {items.map((h) => (
          <div key={h.id} className="rounded-2xl border border-black/10 bg-white p-5 shadow-xs">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <span className="rounded-full bg-[#00798C] px-2.5 py-0.5 text-xs font-bold uppercase text-white">
                  {h.trigger_type}
                </span>
                <span className="rounded-full bg-[#FCC53D]/35 px-2.5 py-0.5 text-xs font-bold uppercase">
                  {h.status}
                </span>
                {h.is_demo && (
                  <span className="rounded bg-amber-100 px-2 py-0.5 text-xs font-bold text-amber-800">
                    DEMO
                  </span>
                )}
              </div>
              <span className="text-xs text-[#647477]">
                Outbound Notification:{" "}
                <strong>{h.notification_dispatched ? "Dispatched" : "Not configured (Dashboard Queue Only)"}</strong>
              </span>
            </div>

            <p className="mt-2 text-sm font-semibold text-[#141413]">{h.reason}</p>
            <p className="mt-1 whitespace-pre-wrap rounded-xl bg-[#F4F4F6] p-3 text-xs text-[#50504C]">
              {h.conversation_summary}
            </p>

            <div className="mt-3 flex flex-wrap items-center gap-2">
              <input
                type="text"
                placeholder="Resolution note..."
                value={notes[h.id] ?? h.resolution_notes ?? ""}
                onChange={(e) => setNotes({ ...notes, [h.id]: e.target.value })}
                className="flex-1 rounded-xl border border-black/15 px-3 py-1.5 text-xs"
              />
              {HANDOFF_STATUSES.map((st) => (
                <button
                  key={st}
                  type="button"
                  onClick={() => void handleUpdate(h.id, st)}
                  className={`rounded-lg px-2.5 py-1.5 text-xs font-semibold capitalize ${
                    h.status === st
                      ? "bg-[#141413] text-white"
                      : "border border-black/15 hover:bg-[#F4F4F6]"
                  }`}
                >
                  {st.replace("_", " ")}
                </button>
              ))}
            </div>
          </div>
        ))}
        {items.length === 0 && (
          <div className="space-y-2 rounded-2xl border border-black/10 bg-white p-6 text-center text-sm text-[#647477]">
            <p>
              {includeDemo
                ? "No handoff requests found matching this status filter."
                : "No production handoff requests found. Escalations created on the Demo site are isolated under Synthetic Demo Records."}
            </p>
            {!includeDemo && (
              <button
                type="button"
                onClick={onShowDemo}
                className="inline-flex items-center rounded-xl bg-[#00798C] px-4 py-2 text-xs font-bold text-white hover:bg-[#00606F]"
              >
                Show Synthetic Demo Handoffs
              </button>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default function HandoffsPage() {
  const [includeDemo, setIncludeDemo] = useState(false);
  return (
    <AdminShell
      title="Human Escalation Queue"
      subtitle="Manage handoff requests triggered by visitors, pricing quotes, or low-confidence responses"
      includeDemo={includeDemo}
      onToggleDemo={setIncludeDemo}
    >
      {() => <HandoffQueue includeDemo={includeDemo} onShowDemo={() => setIncludeDemo(true)} />}
    </AdminShell>
  );
}
