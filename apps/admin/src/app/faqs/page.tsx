"use client";

import React, { useCallback, useEffect, useState } from "react";
import { Plus, Trash2 } from "lucide-react";
import { AdminShell } from "@/components/AdminShell";
import { adminApi, type AdminUserInfo } from "@/lib/api";

function FaqManager({ user }: { user: AdminUserInfo }) {
  const canWrite = user.role !== "support_agent";
  const [faqs, setFaqs] = useState<any[]>([]);
  const [langFilter, setLangFilter] = useState("");
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [language, setLanguage] = useState<"en" | "mr" | "hi">("en");
  const [category, setCategory] = useState("general");
  const [editingId, setEditingId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  const load = useCallback(() => {
    setError(null);
    adminApi
      .listFaqs(langFilter || undefined)
      .then(setFaqs)
      .catch((err: unknown) => {
        setError(err instanceof Error ? err.message : "Failed to load FAQs.");
      });
  }, [langFilter]);

  useEffect(() => {
    load();
  }, [load]);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!canWrite) return;
    setError(null);
    setNotice(null);
    try {
      if (editingId) {
        await adminApi.updateFaq(editingId, { question, answer, language, category });
        setNotice("FAQ updated.");
      } else {
        await adminApi.createFaq({ question, answer, language, category, is_published: true });
        setNotice("FAQ published.");
      }
      setEditingId(null);
      setQuestion("");
      setAnswer("");
      load();
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to save FAQ.");
    }
  };

  const handleToggle = async (faq: any) => {
    setError(null);
    try {
      await adminApi.updateFaq(faq.id, { is_published: !faq.is_published });
      load();
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to update FAQ status.");
    }
  };

  const handleDelete = async (id: string) => {
    if (!window.confirm("Delete this FAQ entry?")) return;
    setError(null);
    try {
      await adminApi.deleteFaq(id);
      load();
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to delete FAQ.");
    }
  };

  return (
    <div className="space-y-6">
      {error && <div className="rounded-xl border border-red-200 bg-red-50 p-3 text-sm text-red-700">{error}</div>}
      {notice && (
        <div className="rounded-xl border border-emerald-200 bg-emerald-50 p-3 text-sm text-emerald-800">
          {notice}
        </div>
      )}

      {canWrite && (
        <form onSubmit={handleSave} className="space-y-3 rounded-2xl border border-black/10 bg-white p-5">
          <h2 className="flex items-center gap-2 text-base font-bold">
            <Plus className="h-4 w-4 text-[#00798C]" />
            <span>{editingId ? "Update FAQ" : "Create Verified FAQ"}</span>
          </h2>
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            <select
              value={language}
              onChange={(e) => setLanguage(e.target.value as "en" | "mr" | "hi")}
              className="rounded-xl border border-black/15 px-3 py-2 text-sm"
            >
              <option value="en">English (EN)</option>
              <option value="mr">Marathi (मराठी)</option>
              <option value="hi">Hindi (हिंदी)</option>
            </select>
            <input
              type="text"
              value={category}
              onChange={(e) => setCategory(e.target.value)}
              placeholder="Category (e.g., services, locations)"
              className="rounded-xl border border-black/15 px-3 py-2 text-sm"
            />
          </div>
          <input
            type="text"
            required
            minLength={5}
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="FAQ Question"
            className="w-full rounded-xl border border-black/15 px-3 py-2 text-sm"
          />
          <textarea
            required
            minLength={5}
            rows={3}
            value={answer}
            onChange={(e) => setAnswer(e.target.value)}
            placeholder="Verified Answer"
            className="w-full rounded-xl border border-black/15 px-3 py-2 text-sm"
          />
          <div className="flex gap-2">
            <button
              type="submit"
              className="rounded-xl bg-[#00798C] px-4 py-2 text-xs font-bold text-white hover:bg-[#00606F]"
            >
              {editingId ? "Save Changes" : "Publish FAQ"}
            </button>
            {editingId && (
              <button
                type="button"
                onClick={() => {
                  setEditingId(null);
                  setQuestion("");
                  setAnswer("");
                }}
                className="rounded-xl border border-black/15 px-4 py-2 text-xs font-semibold"
              >
                Cancel Edit
              </button>
            )}
          </div>
        </form>
      )}

      <div className="flex items-center gap-3 rounded-2xl border border-black/10 bg-white p-4">
        <span className="text-xs font-bold uppercase text-[#647477]">Filter Language:</span>
        <select
          value={langFilter}
          onChange={(e) => setLangFilter(e.target.value)}
          className="rounded-xl border border-black/15 bg-white px-3 py-1.5 text-sm"
        >
          <option value="">All Languages</option>
          <option value="en">English</option>
          <option value="mr">Marathi (मराठी)</option>
          <option value="hi">Hindi (हिंदी)</option>
        </select>
      </div>

      <div className="space-y-3">
        {faqs.map((f) => (
          <div key={f.id} className="rounded-2xl border border-black/10 bg-white p-4">
            <div className="flex items-start justify-between gap-3">
              <div>
                <div className="mb-1 flex items-center gap-2 text-[11px] font-bold uppercase text-[#00798C]">
                  <span>{f.language}</span>
                  <span>• {f.category}</span>
                  <span
                    className={`rounded-full px-2 py-0.5 ${
                      f.is_published ? "bg-emerald-100 text-emerald-800" : "bg-slate-100 text-slate-600"
                    }`}
                  >
                    {f.is_published ? "published" : "unpublished"}
                  </span>
                </div>
                <h3 className="text-sm font-bold">{f.question}</h3>
                <p className="mt-1 text-sm text-[#50504C]">{f.answer}</p>
              </div>
              {canWrite && (
                <div className="flex shrink-0 items-center gap-1.5">
                  <button
                    type="button"
                    onClick={() => {
                      setEditingId(f.id);
                      setQuestion(f.question);
                      setAnswer(f.answer);
                      setLanguage(f.language);
                      setCategory(f.category);
                    }}
                    className="rounded-lg border border-black/15 px-2.5 py-1 text-xs font-semibold hover:bg-[#F4F4F6]"
                  >
                    Edit
                  </button>
                  <button
                    type="button"
                    onClick={() => void handleToggle(f)}
                    className="rounded-lg border border-black/15 px-2.5 py-1 text-xs font-semibold hover:bg-[#F4F4F6]"
                  >
                    {f.is_published ? "Unpublish" : "Publish"}
                  </button>
                  <button
                    type="button"
                    aria-label="Delete FAQ"
                    onClick={() => void handleDelete(f.id)}
                    className="rounded-lg border border-red-200 p-1.5 text-red-700 hover:bg-red-50"
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                </div>
              )}
            </div>
          </div>
        ))}
        {faqs.length === 0 && (
          <div className="rounded-2xl border border-black/10 bg-white p-6 text-center text-sm text-[#647477]">
            No FAQs match the selected filter.
          </div>
        )}
      </div>
    </div>
  );
}

export default function FaqsPage() {
  return (
    <AdminShell title="FAQ Management" subtitle="Multilingual verified FAQs used directly in RAG retrieval">
      {(user) => <FaqManager user={user} />}
    </AdminShell>
  );
}
