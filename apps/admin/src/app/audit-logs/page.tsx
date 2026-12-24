"use client";

import React, { useCallback, useEffect, useState } from "react";
import { AdminShell } from "@/components/AdminShell";
import { adminApi } from "@/lib/api";

function AuditLogsViewer() {
  const [logs, setLogs] = useState<any[]>([]);
  const [limit, setLimit] = useState(50);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(() => {
    setLoading(true);
    setError(null);
    adminApi
      .listAuditLogs(limit)
      .then(setLogs)
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load audit logs."))
      .finally(() => setLoading(false));
  }, [limit]);

  useEffect(() => {
    load();
  }, [load]);

  return (
    <div className="space-y-4">
      {error && (
        <div className="rounded-xl border border-red-200 bg-red-50 px-4 py-2.5 text-sm text-red-700">
          {error}
        </div>
      )}

      <div className="flex items-center justify-between rounded-2xl border border-black/10 bg-white px-5 py-3">
        <div className="flex items-center gap-3">
          <span className="text-xs font-bold uppercase text-[#647477]">Show Recent:</span>
          <select
            aria-label="Audit Log Limit"
            value={limit}
            onChange={(e) => setLimit(Number(e.target.value))}
            className="rounded-xl border border-black/15 bg-white px-3 py-1.5 text-sm"
          >
            <option value={25}>25 events</option>
            <option value={50}>50 events</option>
            <option value={100}>100 events</option>
            <option value={200}>200 events</option>
          </select>
        </div>
        <button
          type="button"
          onClick={load}
          className="rounded-xl border border-black/15 px-3 py-1.5 text-xs font-semibold hover:bg-[#F4F4F6]"
        >
          Refresh
        </button>
      </div>

      <div className="overflow-x-auto rounded-2xl border border-black/10 bg-white">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-black/10 bg-[#F4F4F6] text-xs uppercase text-[#647477]">
            <tr>
              <th className="px-4 py-3">Timestamp</th>
              <th className="px-4 py-3">Actor</th>
              <th className="px-4 py-3">Action</th>
              <th className="px-4 py-3">Resource</th>
              <th className="px-4 py-3">IP (Masked)</th>
              <th className="px-4 py-3">Details</th>
            </tr>
          </thead>
          <tbody>
            {logs.map((row) => (
              <tr key={row.id} className="border-b border-black/5 align-top text-xs">
                <td className="px-4 py-3 whitespace-nowrap text-[#50504C]">
                  {new Date(row.created_at).toLocaleString()}
                </td>
                <td className="px-4 py-3">
                  <div className="font-semibold text-[#141413]">{row.actor_email || "system"}</div>
                  {row.actor_role && (
                    <div className="text-[10px] font-bold uppercase text-[#00798C]">
                      {row.actor_role}
                    </div>
                  )}
                </td>
                <td className="px-4 py-3 font-mono font-semibold text-[#141413]">{row.action}</td>
                <td className="px-4 py-3 text-[#50504C]">
                  <span>{row.resource_type}</span>
                  {row.resource_id && (
                    <span className="block font-mono text-[10px] text-[#647477]">
                      {row.resource_id}
                    </span>
                  )}
                </td>
                <td className="px-4 py-3 font-mono text-[#647477]">{row.ip_masked || "-"}</td>
                <td className="max-w-xs px-4 py-3 font-mono text-[11px] text-[#50504C] break-words">
                  {row.details ? JSON.stringify(row.details) : "-"}
                </td>
              </tr>
            ))}
            {!loading && logs.length === 0 && (
              <tr>
                <td colSpan={6} className="px-4 py-8 text-center text-sm text-[#647477]">
                  No audit log events recorded yet.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default function AuditLogsPage() {
  return (
    <AdminShell
      title="Security Audit Logs"
      subtitle="Immutable administrative activity trail with masked IPs and actor roles"
    >
      {() => <AuditLogsViewer />}
    </AdminShell>
  );
}
