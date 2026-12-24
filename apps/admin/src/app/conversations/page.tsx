"use client";

import React, { useEffect, useState } from "react";
import { AdminShell } from "@/components/AdminShell";
import { adminApi } from "@/lib/api";

function ConversationsInspector({
  includeDemo,
  onShowDemo,
}: {
  includeDemo: boolean;
  onShowDemo: () => void;
}) {
  const [sessions, setSessions] = useState<any[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(20);
  const [selected, setSelected] = useState<any>(null);
  const [langFilter, setLangFilter] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError(null);
    adminApi
      .listConversations({ language: langFilter || undefined, includeDemo, page })
      .then((res) => {
        if (!active) return;
        setSessions(res.items);
        setTotal(res.total);
        setPageSize(res.page_size || 20);
      })
      .catch((err) => {
        if (!active) return;
        setError(err instanceof Error ? err.message : "Failed to load conversations.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [langFilter, includeDemo, page]);

  const loadDetail = async (id: string) => {
    setError(null);
    try {
      const detail = await adminApi.getConversationDetail(id);
      setSelected(detail);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load conversation transcript.");
    }
  };

  return (
    <div className="space-y-4">
      {error && (
        <div className="rounded-xl border border-red-200 bg-red-50 px-4 py-2.5 text-sm text-red-700">
          {error}
        </div>
      )}
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-black/10 bg-white p-4">
        <div className="flex items-center gap-3">
          <span className="text-xs font-bold uppercase text-[#647477]">Filter Language:</span>
          <select
            value={langFilter}
            onChange={(e) => {
              setLangFilter(e.target.value);
              setPage(1);
            }}
            className="rounded-xl border border-black/15 bg-white px-3 py-1.5 text-sm"
          >
            <option value="">All Languages</option>
            <option value="en">English</option>
            <option value="mr">Marathi (मराठी)</option>
            <option value="hi">Hindi (हिंदी)</option>
          </select>
        </div>
        <div className="flex items-center gap-2 text-xs text-[#647477]">
          <span>{total} total</span>
          <button
            type="button"
            disabled={page <= 1}
            onClick={() => setPage((p) => Math.max(1, p - 1))}
            className="rounded-lg border border-black/15 px-2.5 py-1 font-semibold disabled:opacity-40"
          >
            Prev
          </button>
          <span className="font-semibold text-[#141413]">Page {page}</span>
          <button
            type="button"
            disabled={page * pageSize >= total}
            onClick={() => setPage((p) => p + 1)}
            className="rounded-lg border border-black/15 px-2.5 py-1 font-semibold disabled:opacity-40"
          >
            Next
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="space-y-2 lg:col-span-5">
          {loading && sessions.length === 0 && (
            <div className="rounded-2xl border border-black/10 bg-white p-6 text-center text-sm text-[#647477]">
              Loading conversations...
            </div>
          )}
          {sessions.map((s) => (
            <button
              key={s.id}
              type="button"
              onClick={() => void loadDetail(s.id)}
              className="w-full rounded-2xl border border-black/10 bg-white p-4 text-left transition hover:border-[#00798C]"
            >
              <div className="flex items-center justify-between gap-2">
                <span className="font-mono text-xs font-bold text-[#00798C]">{s.visitor_id}</span>
                <div className="flex items-center gap-1.5">
                  {s.is_demo && (
                    <span className="rounded bg-amber-100 px-1.5 py-0.5 text-[10px] font-bold text-amber-800">
                      DEMO
                    </span>
                  )}
                  <span className="rounded-full bg-[#F4F4F6] px-2 py-0.5 text-[10px] font-bold uppercase">
                    {s.language}
                  </span>
                  {s.handoff_status && (
                    <span className="rounded-full bg-[#FCC53D]/40 px-2 py-0.5 text-[10px] font-bold uppercase">
                      handoff: {s.handoff_status}
                    </span>
                  )}
                </div>
              </div>
              <p className="mt-1.5 line-clamp-2 text-xs text-[#50504C]">{s.summary}</p>
              <div className="mt-2 text-[11px] text-[#8B8F96]">{s.message_count} messages</div>
            </button>
          ))}
          {sessions.length === 0 && (
            <div className="space-y-2 rounded-2xl border border-black/10 bg-white p-6 text-center text-sm text-[#647477]">
              <p>
                {includeDemo
                  ? "No conversations recorded matching this filter."
                  : "No production conversations recorded yet. Chats started on the Demo site require 'Include Synthetic Demo Records'."}
              </p>
              {!includeDemo && (
                <button
                  type="button"
                  onClick={onShowDemo}
                  className="inline-flex items-center rounded-xl bg-[#00798C] px-3.5 py-1.5 text-xs font-bold text-white hover:bg-[#00606F]"
                >
                  Show Synthetic Demo Conversations
                </button>
              )}
            </div>
          )}
        </div>

        <div className="rounded-2xl border border-black/10 bg-white p-5 lg:col-span-7">
          {!selected ? (
            <p className="text-sm text-[#647477]">
              Select a conversation to view messages, detected intents, languages, and knowledge source citations.
            </p>
          ) : (
            <div className="space-y-4">
              <div className="border-b border-black/10 pb-3">
                <h2 className="text-base font-bold">Session {selected.session.id.slice(0, 8)}</h2>
                <p className="text-xs text-[#647477]">
                  Visitor: {selected.session.visitor_id} • Language: {selected.session.language}
                </p>
              </div>
              <div className="max-h-[540px] space-y-3 overflow-y-auto pr-1">
                {selected.messages.map((m: any) => (
                  <div
                    key={m.id}
                    className={`rounded-2xl p-3 text-sm ${
                      m.role === "user" ? "bg-[#E3F6F8]" : "border border-black/10 bg-[#F4F4F6]"
                    }`}
                  >
                    <div className="mb-1 flex flex-wrap items-center gap-2 text-[11px] font-bold uppercase text-[#647477]">
                      <span>{m.role}</span>
                      {m.detected_language && <span>• lang: {m.detected_language}</span>}
                      {m.intent && <span>• intent: {m.intent}</span>}
                      {m.provider_used && <span>• {m.provider_used}</span>}
                      {m.latency_ms > 0 && <span>• {m.latency_ms}ms</span>}
                    </div>
                    <p className="whitespace-pre-wrap text-[#141413]">{m.content}</p>
                    {m.sources?.length > 0 && (
                      <div className="mt-2 flex flex-wrap gap-1">
                        {m.sources.map((src: any, idx: number) => (
                          <span
                            key={idx}
                            className="rounded-full bg-white px-2 py-0.5 text-[10px] font-medium text-[#00798C]"
                          >
                            Source: {src.title}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default function ConversationsPage() {
  const [includeDemo, setIncludeDemo] = useState(false);
  return (
    <AdminShell
      title="Conversation Inspector"
      subtitle="Full session transcripts, intent classifications, and RAG provenance"
      includeDemo={includeDemo}
      onToggleDemo={setIncludeDemo}
    >
      {() => <ConversationsInspector includeDemo={includeDemo} onShowDemo={() => setIncludeDemo(true)} />}
    </AdminShell>
  );
}
