"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import { Lock } from "lucide-react";
import { adminApi, saveAuthSession } from "@/lib/api";

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const res = await adminApi.login(email.trim(), password);
      saveAuthSession(res.access_token, res.user);
      router.replace("/");
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Authentication failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-gradient-to-br from-[#141413] via-[#00606F] to-[#00798C] p-4">
      <div className="w-full max-w-md rounded-3xl bg-white p-8 shadow-2xl">
        <div className="mb-6 flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-[#00798C] text-lg font-extrabold text-[#FCC53D]">
            G
          </div>
          <div>
            <h1 className="text-xl font-bold text-[#141413]">GODASE AI Admin</h1>
            <p className="text-xs text-[#647477]">Godase Consultancy Services — Prototype Desk</p>
          </div>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="mb-1 block text-xs font-semibold text-[#141413]" htmlFor="email">
              Admin Email
            </label>
            <input
              id="email"
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="admin@godaseconsultancy.dev"
              className="w-full rounded-xl border border-black/15 px-3.5 py-2.5 text-sm focus:border-[#00798C] focus:outline-none"
            />
          </div>

          <div>
            <label className="mb-1 block text-xs font-semibold text-[#141413]" htmlFor="password">
              Password
            </label>
            <input
              id="password"
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••••••"
              className="w-full rounded-xl border border-black/15 px-3.5 py-2.5 text-sm focus:border-[#00798C] focus:outline-none"
            />
          </div>

          {error && (
            <div className="rounded-xl bg-red-50 px-3 py-2 text-xs font-medium text-red-700">
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="flex w-full items-center justify-center gap-2 rounded-xl bg-[#00798C] px-4 py-3 text-sm font-bold text-white transition hover:bg-[#00606F] disabled:opacity-60"
          >
            <Lock className="h-4 w-4" />
            <span>{loading ? "Signing in..." : "Sign In to Admin Dashboard"}</span>
          </button>
        </form>
      </div>
    </div>
  );
}
