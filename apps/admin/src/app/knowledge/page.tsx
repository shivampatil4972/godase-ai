"use client";

import React, { useCallback, useEffect, useRef, useState } from "react";
import { Globe, RefreshCw, Trash2, Upload } from "lucide-react";
import { AdminShell } from "@/components/AdminShell";
import { adminApi, type AdminUserInfo } from "@/lib/api";

function KnowledgeManager({ user }: { user: AdminUserInfo }) {
  const canWrite = user.role === "super_admin" || user.role === "knowledge_manager";
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [docs, setDocs] = useState<any[]>([]);
  const [file, setFile] = useState<File | null>(null);
  const [title, setTitle] = useState("");
  const [category, setCategory] = useState("company");
  const [verification, setVerification] = useState("verified");
  const [webUrl, setWebUrl] = useState("");
  const [webTitle, setWebTitle] = useState("");
  const [webCategory, setWebCategory] = useState("company");
  const [webVerification, setWebVerification] = useState("verified");
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(() => {
    setError(null);
    adminApi
      .listDocuments()
      .then(setDocs)
      .catch((err: unknown) => {
        setError(err instanceof Error ? err.message : "Failed to load knowledge documents.");
      });
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file || !canWrite) return;
    setBusy(true);
    setMsg(null);
    setError(null);
    try {
      const fd = new FormData();
      fd.append("file", file);
      if (title.trim()) fd.append("title", title.trim());
      fd.append("category", category);
      fd.append("verification_status", verification);
      await adminApi.uploadDocument(fd);
      setFile(null);
      setTitle("");
      if (fileInputRef.current) fileInputRef.current.value = "";
      setMsg("Document uploaded and indexed.");
      load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed.");
    } finally {
      setBusy(false);
    }
  };

  const handleAddWebsite = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!canWrite) return;
    setBusy(true);
    setMsg(null);
    setError(null);
    try {
      await adminApi.addWebsiteDocument({
        title: webTitle.trim() || webUrl.trim(),
        url: webUrl.trim(),
        category: webCategory,
        verification_status: webVerification,
      });
      setWebUrl("");
      setWebTitle("");
      setMsg("Website source fetched and indexed.");
      load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Website ingestion failed.");
    } finally {
      setBusy(false);
    }
  };

  const handleReindex = async (id: string) => {
    setError(null);
    setMsg(null);
    try {
      await adminApi.reindexDocument(id);
      setMsg("Document reindexed.");
      load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Reindex failed.");
    }
  };

  const handleToggle = async (doc: any) => {
    setError(null);
    setMsg(null);
    try {
      await adminApi.toggleDocument(doc.id, !doc.is_active);
      load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to toggle document status.");
    }
  };

  const handleDelete = async (doc: any) => {
    if (!window.confirm(`Remove knowledge document "${doc.title}"?`)) return;
    setError(null);
    setMsg(null);
    try {
      await adminApi.deleteDocument(doc.id);
      setMsg("Document removed.");
      load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Delete failed.");
    }
  };

  return (
    <div className="space-y-6">
      {msg && (
        <div className="rounded-xl border border-[#00798C]/30 bg-[#E3F6F8] px-4 py-2.5 text-sm text-[#00606F]">
          {msg}
        </div>
      )}
      {error && (
        <div className="rounded-xl border border-red-200 bg-red-50 px-4 py-2.5 text-sm text-red-700">
          {error}
        </div>
      )}

      {canWrite && (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <form
            onSubmit={handleUpload}
            className="space-y-3 rounded-2xl border border-black/10 bg-white p-5"
          >
            <h2 className="flex items-center gap-2 text-base font-bold">
              <Upload className="h-4 w-4 text-[#00798C]" />
              <span>Upload Document (PDF, DOCX, Markdown)</span>
            </h2>
            <input
              type="text"
              placeholder="Optional document title"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="w-full rounded-xl border border-black/15 px-3 py-2 text-sm"
            />
            <div className="grid grid-cols-2 gap-2">
              <select
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                className="rounded-xl border border-black/15 px-3 py-2 text-sm"
              >
                <option value="company">company</option>
                <option value="services">services</option>
                <option value="locations">locations</option>
                <option value="industries">industries</option>
                <option value="faqs">faqs</option>
                <option value="policies">policies</option>
              </select>
              <select
                value={verification}
                onChange={(e) => setVerification(e.target.value)}
                className="rounded-xl border border-black/15 px-3 py-2 text-sm"
              >
                <option value="verified">verified</option>
                <option value="company_submitted">company_submitted</option>
                <option value="confirmation_required">confirmation_required</option>
              </select>
            </div>
            <input
              ref={fileInputRef}
              type="file"
              accept=".pdf,.docx,.md,.txt"
              onChange={(e) => setFile(e.target.files?.[0] || null)}
              className="w-full text-xs"
            />
            <button
              type="submit"
              disabled={busy || !file}
              className="rounded-xl bg-[#00798C] px-4 py-2 text-xs font-bold text-white hover:bg-[#00606F] disabled:opacity-50"
            >
              Upload &amp; Index
            </button>
          </form>

          <form
            onSubmit={handleAddWebsite}
            className="space-y-3 rounded-2xl border border-black/10 bg-white p-5"
          >
            <h2 className="flex items-center gap-2 text-base font-bold">
              <Globe className="h-4 w-4 text-[#00798C]" />
              <span>Add Website Knowledge Source</span>
            </h2>
            <input
              type="text"
              required
              placeholder="Source Title"
              value={webTitle}
              onChange={(e) => setWebTitle(e.target.value)}
              className="w-full rounded-xl border border-black/15 px-3 py-2 text-sm"
            />
            <div className="grid grid-cols-2 gap-2">
              <select
                value={webCategory}
                onChange={(e) => setWebCategory(e.target.value)}
                className="rounded-xl border border-black/15 px-3 py-2 text-sm"
              >
                <option value="company">company</option>
                <option value="services">services</option>
                <option value="locations">locations</option>
                <option value="industries">industries</option>
                <option value="faqs">faqs</option>
                <option value="policies">policies</option>
              </select>
              <select
                value={webVerification}
                onChange={(e) => setWebVerification(e.target.value)}
                className="rounded-xl border border-black/15 px-3 py-2 text-sm"
              >
                <option value="verified">verified</option>
                <option value="company_submitted">company_submitted</option>
                <option value="confirmation_required">confirmation_required</option>
              </select>
            </div>
            <input
              type="url"
              required
              placeholder="https://www.godaseconsultancy.com/..."
              value={webUrl}
              onChange={(e) => setWebUrl(e.target.value)}
              className="w-full rounded-xl border border-black/15 px-3 py-2 text-sm"
            />
            <button
              type="submit"
              disabled={busy || !webUrl}
              className="rounded-xl bg-[#141413] px-4 py-2 text-xs font-bold text-white hover:bg-black disabled:opacity-50"
            >
              Fetch &amp; Index URL
            </button>
          </form>
        </div>
      )}

      <div className="overflow-x-auto rounded-2xl border border-black/10 bg-white">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-black/10 bg-[#F4F4F6] text-xs uppercase text-[#647477]">
            <tr>
              <th className="px-4 py-3">Document</th>
              <th className="px-4 py-3">Type / Category</th>
              <th className="px-4 py-3">Verification</th>
              <th className="px-4 py-3">Version / Chunks</th>
              <th className="px-4 py-3">Status</th>
              {canWrite && <th className="px-4 py-3">Actions</th>}
            </tr>
          </thead>
          <tbody>
            {docs.map((d) => (
              <tr key={d.id} className="border-b border-black/5">
                <td className="px-4 py-3">
                  <div className="font-semibold">{d.title}</div>
                  <div className="text-xs text-[#647477]">{d.filename}</div>
                </td>
                <td className="px-4 py-3 text-xs">
                  {d.source_type} • {d.category}
                </td>
                <td className="px-4 py-3 text-xs font-semibold">{d.verification_status}</td>
                <td className="px-4 py-3 text-xs">
                  v{d.version} ({d.chunk_count} chunks)
                </td>
                <td className="px-4 py-3">
                  <span
                    className={`rounded-full px-2 py-0.5 text-xs font-bold ${
                      d.is_active && d.status === "indexed"
                        ? "bg-emerald-100 text-emerald-800"
                        : "bg-slate-100 text-slate-700"
                    }`}
                  >
                    {d.status}
                  </span>
                </td>
                {canWrite && (
                  <td className="px-4 py-3">
                    <div className="flex items-center gap-2">
                      <button
                        type="button"
                        onClick={() => void handleReindex(d.id)}
                        title="Reindex document"
                        aria-label="Reindex document"
                        className="rounded-lg border border-black/15 p-1.5 hover:bg-[#F4F4F6]"
                      >
                        <RefreshCw className="h-3.5 w-3.5" />
                      </button>
                      <button
                        type="button"
                        onClick={() => void handleToggle(d)}
                        className="rounded-lg border border-black/15 px-2 py-1 text-xs font-semibold hover:bg-[#F4F4F6]"
                      >
                        {d.is_active ? "Deactivate" : "Activate"}
                      </button>
                      <button
                        type="button"
                        onClick={() => void handleDelete(d)}
                        title="Remove document"
                        aria-label="Remove document"
                        className="rounded-lg border border-red-200 p-1.5 text-red-700 hover:bg-red-50"
                      >
                        <Trash2 className="h-3.5 w-3.5" />
                      </button>
                    </div>
                  </td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default function KnowledgePage() {
  return (
    <AdminShell
      title="Knowledge Management Pipeline"
      subtitle="Upload PDF/DOCX/Markdown documents, index website sources, manage versions and reindexing"
    >
      {(user) => <KnowledgeManager user={user} />}
    </AdminShell>
  );
}
