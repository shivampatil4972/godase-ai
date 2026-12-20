"use client";

import React, { useCallback, useEffect, useState } from "react";
import { Plus, Trash2 } from "lucide-react";
import { AdminShell } from "@/components/AdminShell";
import { adminApi } from "@/lib/api";

function FaqManager() {
  const [faqs, setFaqs] = useState<any[]>([]);
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [language, setLanguage] = useState<"en" | "mr" | "hi">("en");
  const [category, setCategory] = useState("general");
  const [editingId, setEditingId] = useState<string | null>(null);

  const load = useCallback(() => {
    adminApi.listFaqs().then(setFaqs);
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    if (editingId) {
      await adminApi.updateFaq(editingId, { question, answer, language, category });
    } else {
      await adminApi.createFaq({ question, answer, language, category, is_published: true });
    }
    setEditingId(null);
    setQuestion("");
    setAnswer("");
    load();
  };

  return (
    <div className="space-y-6">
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
                  onClick={() =>
                    void adminApi.updateFaq(f.id, { is_published: !f.is_published }).then(load)
                  }
                  className="rounded-lg border border-black/15 px-2.5 py-1 text-xs font-semibold hover:bg-[#F4F4F6]"
                >
                  {f.is_published ? "Unpublish" : "Publish"}
                </button>
                <button
                  type="button"
                  onClick={() => void adminApi.deleteFaq(f.id).then(load)}
                  className="rounded-lg border border-red-200 p-1.5 text-red-700 hover:bg-red-50"
                >
                  <Trash2 className="h-3.5 w-3.5" />
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export default function FaqsPage() {
  return (
    <AdminShell title="FAQ Management" subtitle="Multilingual verified FAQs used directly in RAG retrieval">
      {() => <FaqManager />}
    </AdminShell>
  );
}
