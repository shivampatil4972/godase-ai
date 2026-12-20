"use client";

import React, { useCallback, useEffect, useState } from "react";
import { AdminShell } from "@/components/AdminShell";
import { adminApi } from "@/lib/api";

const HANDOFF_STATUSES = ["pending", "assigned", "in_progress", "resolved", "cancelled"];

function HandoffQueue({ includeDemo }: { includeDemo: boolean }) {
  const [items, setItems] = useState<any[]>([]);
  const [statusFilter, setStatusFilter] = useState("");
  const [notes, setNotes] = useState<Record<string, string>>({});

  const load = useCallback(() => {
    adminApi.listHandoffs(statusFilter || undefined, includeDemo).then(setItems);
  }, [statusFilter, includeDemo]);

  useEffect(() => {
    load();
  }, [load]);

  const handleUpdate = async (id: string, status: string) => {
    await adminApi.updateHandoff(id, { status, resolution_notes: notes[id] });
    load();
  };

  return (
    <div className="space-y-4">
      <div className="flex items-center gap-3 rounded-2xl border border-black/10 bg-white p-4">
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
          <div className="rounded-2xl bg-white p-6 text-center text-sm text-[#647477]">
            No handoff requests found.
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
      {() => <HandoffQueue includeDemo={includeDemo} />}
    </AdminShell>
  );
}
