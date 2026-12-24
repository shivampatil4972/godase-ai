"use client";

import React, { useCallback, useEffect, useState } from "react";
import { AdminShell } from "@/components/AdminShell";
import { adminApi, type AdminUserInfo } from "@/lib/api";

function UsersManager({ currentUser }: { currentUser: AdminUserInfo }) {
  const [users, setUsers] = useState<AdminUserInfo[]>([]);
  const [email, setEmail] = useState("");
  const [fullName, setFullName] = useState("");
  const [password, setPassword] = useState("");
  const [role, setRole] = useState<AdminUserInfo["role"]>("support_agent");
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(() => {
    adminApi
      .listUsers()
      .then(setUsers)
      .catch((e) => setError(e instanceof Error ? e.message : "Failed to load users."));
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    try {
      await adminApi.createUser({ email, full_name: fullName, password, role });
      setEmail("");
      setFullName("");
      setPassword("");
      load();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to create admin user.");
    }
  };

  return (
    <div className="space-y-6">
      {error && <div className="rounded-xl bg-red-50 p-3 text-sm text-red-700">{error}</div>}

      <form
        onSubmit={handleCreate}
        className="grid grid-cols-1 gap-3 rounded-2xl border border-black/10 bg-white p-5 sm:grid-cols-5"
      >
        <input
          type="text"
          required
          placeholder="Full Name"
          value={fullName}
          onChange={(e) => setFullName(e.target.value)}
          className="rounded-xl border border-black/15 px-3 py-2 text-sm"
        />
        <input
          type="email"
          required
          placeholder="Email Address"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          className="rounded-xl border border-black/15 px-3 py-2 text-sm"
        />
        <input
          type="password"
          required
          minLength={8}
          placeholder="Password (min 8 chars)"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          className="rounded-xl border border-black/15 px-3 py-2 text-sm"
        />
        <select
          value={role}
          onChange={(e) => setRole(e.target.value as AdminUserInfo["role"])}
          className="rounded-xl border border-black/15 px-3 py-2 text-sm"
        >
          <option value="super_admin">super_admin</option>
          <option value="manager">manager</option>
          <option value="support_agent">support_agent</option>
          <option value="knowledge_manager">knowledge_manager</option>
        </select>
        <button
          type="submit"
          className="rounded-xl bg-[#00798C] px-4 py-2 text-xs font-bold text-white hover:bg-[#00606F]"
        >
          Create Admin User
        </button>
      </form>

      <div className="overflow-hidden rounded-2xl border border-black/10 bg-white">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-black/10 bg-[#F4F4F6] text-xs uppercase text-[#647477]">
            <tr>
              <th className="px-4 py-3">Name</th>
              <th className="px-4 py-3">Email</th>
              <th className="px-4 py-3">Role</th>
              <th className="px-4 py-3">Status</th>
              <th className="px-4 py-3">Toggle</th>
            </tr>
          </thead>
          <tbody>
            {users.map((u) => (
              <tr key={u.id} className="border-b border-black/5">
                <td className="px-4 py-3 font-semibold">{u.full_name}</td>
                <td className="px-4 py-3 text-xs">{u.email}</td>
                <td className="px-4 py-3 text-xs font-bold uppercase text-[#00798C]">{u.role}</td>
                <td className="px-4 py-3 text-xs">{u.is_active ? "Active" : "Disabled"}</td>
                <td className="px-4 py-3">
                  {u.id === currentUser.id ? (
                    <span className="text-xs font-medium text-[#647477]">Current Session</span>
                  ) : (
                    <button
                      type="button"
                      onClick={() =>
                        void adminApi
                          .updateUser(u.id, { is_active: !u.is_active })
                          .then(load)
                          .catch((e) =>
                            setError(e instanceof Error ? e.message : "Failed to update user.")
                          )
                      }
                      className="rounded-lg border border-black/15 px-2.5 py-1 text-xs font-semibold hover:bg-[#F4F4F6]"
                    >
                      {u.is_active ? "Disable" : "Enable"}
                    </button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default function UsersPage() {
  return (
    <AdminShell
      title="Admin Users & RBAC"
      subtitle="Manage Super Admin, Manager, Support Agent, and Knowledge Manager access"
    >
      {(user) => <UsersManager currentUser={user} />}
    </AdminShell>
  );
}
