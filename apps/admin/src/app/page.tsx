"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { AdminShell } from "@/components/AdminShell";
import { adminApi } from "@/lib/api";

function OverviewContent({ includeDemo }: { includeDemo: boolean }) {
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    adminApi
      .getDashboard(includeDemo)
      .then(setData)
      .catch((e) => setError(e instanceof Error ? e.message : "Failed to load overview."));
  }, [includeDemo]);

  if (error) {
    return <div className="rounded-2xl bg-red-50 p-4 text-sm text-red-700">{error}</div>;
  }
  if (!data) {
    return <div className="text-sm text-[#647477]">Loading database metrics...</div>;
  }

  const cards = [
    { label: "Total Conversations", value: data.total_conversations },
    { label: "Unique Visitors", value: data.unique_visitors },
    { label: "Total Leads", value: data.total_leads },
    { label: "Qualified Leads", value: data.qualified_leads },
    { label: "Conversion Rate", value: `${data.conversion_rate_pct}%` },
    { label: "Pending Handoffs", value: data.pending_handoffs },
  ];

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">
        {cards.map((c) => (
          <div key={c.label} className="rounded-2xl border border-black/10 bg-white p-5 shadow-xs">
            <div className="text-xs font-semibold uppercase tracking-wider text-[#647477]">
              {c.label}
            </div>
            <div className="mt-2 text-3xl font-bold text-[#141413]">{c.value}</div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <section className="rounded-2xl border border-black/10 bg-white p-5 shadow-xs">
          <h2 className="mb-3 text-base font-bold text-[#141413]">Most Requested Services</h2>
          {data.most_requested_services.length === 0 ? (
            <p className="text-sm text-[#647477]">No leads recorded yet.</p>
          ) : (
            <ul className="space-y-2.5 text-sm">
              {data.most_requested_services.map((s: any) => (
                <li key={s.service} className="flex items-center justify-between">
                  <span className="font-medium text-[#141413]">{s.service}</span>
                  <span className="rounded-full bg-[#E3F6F8] px-2.5 py-0.5 text-xs font-bold text-[#00798C]">
                    {s.count}
                  </span>
                </li>
              ))}
            </ul>
          )}
        </section>

        <section className="rounded-2xl border border-black/10 bg-white p-5 shadow-xs">
          <div className="mb-3 flex items-center justify-between">
            <h2 className="text-base font-bold text-[#141413]">Recent Leads</h2>
            <Link href="/leads" className="text-xs font-semibold text-[#00798C] hover:underline">
              View all →
            </Link>
          </div>
          {data.recent_leads.length === 0 ? (
            <p className="text-sm text-[#647477]">No leads recorded yet.</p>
          ) : (
            <ul className="space-y-2.5 text-sm">
              {data.recent_leads.map((l: any) => (
                <li key={l.id} className="border-b border-black/5 pb-2 last:border-0">
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-semibold text-[#141413]">{l.full_name}</span>
                    <span className="rounded-full bg-[#FCC53D]/30 px-2 py-0.5 text-[10px] font-bold uppercase text-[#141413]">
                      {l.priority}
                    </span>
                  </div>
                  <div className="text-xs text-[#647477]">
                    {l.interested_service} • {l.status}
                  </div>
                </li>
              ))}
            </ul>
          )}
        </section>

        <section className="rounded-2xl border border-black/10 bg-white p-5 shadow-xs">
          <div className="mb-3 flex items-center justify-between">
            <h2 className="text-base font-bold text-[#141413]">Recent Conversations</h2>
            <Link
              href="/conversations"
              className="text-xs font-semibold text-[#00798C] hover:underline"
            >
              Inspect →
            </Link>
          </div>
          {data.recent_conversations.length === 0 ? (
            <p className="text-sm text-[#647477]">No conversations recorded yet.</p>
          ) : (
            <ul className="space-y-2.5 text-sm">
              {data.recent_conversations.map((c: any) => (
                <li key={c.id} className="border-b border-black/5 pb-2 last:border-0">
                  <div className="flex items-center justify-between">
                    <span className="font-mono text-xs text-[#00798C]">{c.visitor_id}</span>
                    <span className="rounded-full bg-[#F4F4F6] px-2 py-0.5 text-[10px] font-bold uppercase">
                      {c.language}
                    </span>
                  </div>
                  <p className="mt-0.5 line-clamp-2 text-xs text-[#50504C]">{c.summary}</p>
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>
    </div>
  );
}

export default function DashboardOverviewPage() {
  const [includeDemo, setIncludeDemo] = useState(false);
  return (
    <AdminShell
      title="Executive Overview"
      subtitle="Live database metrics (demo records isolated unless toggled on)"
      includeDemo={includeDemo}
      onToggleDemo={setIncludeDemo}
    >
      {() => <OverviewContent includeDemo={includeDemo} />}
    </AdminShell>
  );
}
