"use client";

import React, { useEffect, useState } from "react";
import { AdminShell } from "@/components/AdminShell";
import { adminApi } from "@/lib/api";

function AnalyticsView({ includeDemo }: { includeDemo: boolean }) {
  const [days, setDays] = useState(30);
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    setError(null);
    adminApi
      .getAnalytics(days, includeDemo)
      .then((res) => {
        if (active) setData(res);
      })
      .catch((err) => {
        if (active) setError(err instanceof Error ? err.message : "Failed to load analytics.");
      });
    return () => {
      active = false;
    };
  }, [days, includeDemo]);

  if (error) {
    return (
      <div className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
        {error}
      </div>
    );
  }
  if (!data) return <div className="text-sm text-[#647477]">Loading database analytics...</div>;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between rounded-2xl border border-black/10 bg-white px-5 py-3">
        <span className="text-xs font-bold uppercase text-[#647477]">Analytics Window</span>
        <select
          aria-label="Analytics Time Window"
          value={days}
          onChange={(e) => setDays(Number(e.target.value))}
          className="rounded-xl border border-black/15 bg-white px-3 py-1.5 text-sm"
        >
          <option value={7}>Last 7 days</option>
          <option value={30}>Last 30 days</option>
          <option value={90}>Last 90 days</option>
          <option value={180}>Last 180 days</option>
        </select>
      </div>
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <div className="rounded-2xl border border-black/10 bg-white p-5">
          <div className="text-xs font-bold uppercase text-[#647477]">Avg Response Latency</div>
          <div className="mt-2 text-2xl font-bold">{data.avg_response_latency_ms} ms</div>
        </div>
        <div className="rounded-2xl border border-black/10 bg-white p-5">
          <div className="text-xs font-bold uppercase text-[#647477]">Handoffs ({days}d)</div>
          <div className="mt-2 text-2xl font-bold">{data.handoff_count}</div>
        </div>
        <div className="rounded-2xl border border-black/10 bg-white p-5">
          <div className="text-xs font-bold uppercase text-[#647477]">Handoff Frequency</div>
          <div className="mt-2 text-2xl font-bold">{data.handoff_frequency_pct}%</div>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div className="rounded-2xl border border-black/10 bg-white p-5">
          <h2 className="mb-3 text-base font-bold">Language Distribution</h2>
          <div className="space-y-2 text-sm">
            {data.language_distribution.map((row: any) => (
              <div key={row.language} className="flex items-center justify-between">
                <span className="uppercase font-semibold">{row.language}</span>
                <span className="rounded-full bg-[#E3F6F8] px-3 py-0.5 text-xs font-bold text-[#00798C]">
                  {row.count}
                </span>
              </div>
            ))}
            {data.language_distribution.length === 0 && (
              <p className="text-sm text-[#647477]">No sessions in selected window.</p>
            )}
          </div>
        </div>

        <div className="rounded-2xl border border-black/10 bg-white p-5">
          <h2 className="mb-3 text-base font-bold">Service Interest Breakdown</h2>
          <div className="space-y-2 text-sm">
            {data.service_interest.map((row: any) => (
              <div key={row.service} className="flex items-center justify-between">
                <span>{row.service}</span>
                <span className="rounded-full bg-[#FCC53D]/30 px-3 py-0.5 text-xs font-bold">
                  {row.count}
                </span>
              </div>
            ))}
            {data.service_interest.length === 0 && (
              <p className="text-sm text-[#647477]">No lead service data yet.</p>
            )}
          </div>
        </div>

        <div className="rounded-2xl border border-black/10 bg-white p-5">
          <h2 className="mb-3 text-base font-bold">Intent Distribution</h2>
          <div className="space-y-2 text-sm">
            {data.intent_distribution.map((row: any) => (
              <div key={row.intent} className="flex items-center justify-between">
                <span className="font-mono text-xs">{row.intent}</span>
                <span className="font-bold">{row.count}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="rounded-2xl border border-black/10 bg-white p-5">
          <h2 className="mb-3 text-base font-bold">Conversation &amp; Lead Daily Trends</h2>
          <div className="space-y-1 text-xs text-[#50504C]">
            {data.conversation_trends.map((d: any) => (
              <div key={d.date} className="flex justify-between">
                <span>{d.date}</span>
                <span>{d.count} conversations</span>
              </div>
            ))}
            {data.lead_trends.map((d: any) => (
              <div key={`l-${d.date}`} className="flex justify-between font-semibold text-[#00798C]">
                <span>{d.date}</span>
                <span>{d.count} leads</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="rounded-2xl border border-black/10 bg-white p-5">
        <h2 className="mb-3 text-base font-bold">Unanswered / Low-Confidence Questions</h2>
        {data.unanswered_questions.length === 0 ? (
          <p className="text-sm text-[#647477]">No unanswered questions logged in the last {days} days.</p>
        ) : (
          <ul className="space-y-2 text-sm">
            {data.unanswered_questions.map((u: any, idx: number) => (
              <li key={idx} className="rounded-xl bg-[#F4F4F6] p-3">
                <div className="font-medium">{u.question}</div>
                <div className="text-xs text-[#647477]">
                  lang: {u.language} • confidence: {u.confidence}
                </div>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}

export default function AnalyticsPage() {
  const [includeDemo, setIncludeDemo] = useState(false);
  return (
    <AdminShell
      title="Operational Analytics"
      subtitle="100% database-backed telemetry across languages, services, intents, and latency"
      includeDemo={includeDemo}
      onToggleDemo={setIncludeDemo}
    >
      {() => <AnalyticsView includeDemo={includeDemo} />}
    </AdminShell>
  );
}
