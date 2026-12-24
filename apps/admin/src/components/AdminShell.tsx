"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  BarChart3,
  BookOpen,
  Briefcase,
  ClipboardList,
  FileQuestion,
  LayoutDashboard,
  LogOut,
  MessageSquare,
  PhoneForwarded,
  Settings,
  Shield,
  Users,
} from "lucide-react";
import {
  adminApi,
  clearAuthSession,
  getStoredToken,
  getStoredUser,
  saveAuthSession,
  type AdminUserInfo,
} from "@/lib/api";

interface NavItem {
  href: string;
  label: string;
  icon: React.ComponentType<{ className?: string }>;
  roles: Array<AdminUserInfo["role"]>;
}

const NAV_ITEMS: NavItem[] = [
  {
    href: "/",
    label: "Overview",
    icon: LayoutDashboard,
    roles: ["super_admin", "manager", "support_agent", "knowledge_manager"],
  },
  {
    href: "/leads",
    label: "Leads",
    icon: Briefcase,
    roles: ["super_admin", "manager", "support_agent"],
  },
  {
    href: "/conversations",
    label: "Conversations",
    icon: MessageSquare,
    roles: ["super_admin", "manager", "support_agent", "knowledge_manager"],
  },
  {
    href: "/handoffs",
    label: "Handoffs",
    icon: PhoneForwarded,
    roles: ["super_admin", "manager", "support_agent"],
  },
  {
    href: "/knowledge",
    label: "Knowledge Base",
    icon: BookOpen,
    roles: ["super_admin", "manager", "knowledge_manager"],
  },
  {
    href: "/faqs",
    label: "FAQs",
    icon: FileQuestion,
    roles: ["super_admin", "manager", "support_agent", "knowledge_manager"],
  },
  {
    href: "/analytics",
    label: "Analytics",
    icon: BarChart3,
    roles: ["super_admin", "manager", "knowledge_manager"],
  },
  {
    href: "/settings",
    label: "Settings",
    icon: Settings,
    roles: ["super_admin", "manager"],
  },
  {
    href: "/audit-logs",
    label: "Audit Logs",
    icon: ClipboardList,
    roles: ["super_admin", "manager"],
  },
  {
    href: "/users",
    label: "Admin Users",
    icon: Users,
    roles: ["super_admin"],
  },
];

export const AdminShell: React.FC<{
  title: string;
  subtitle?: string;
  includeDemo?: boolean;
  onToggleDemo?: (val: boolean) => void;
  children: (user: AdminUserInfo) => React.ReactNode;
}> = ({ title, subtitle, includeDemo, onToggleDemo, children }) => {
  const router = useRouter();
  const pathname = usePathname();
  const [user, setUser] = useState<AdminUserInfo | null>(null);
  const [checking, setChecking] = useState(true);

  useEffect(() => {
    const token = getStoredToken();
    if (!token) {
      router.replace("/login");
      return;
    }
    const cached = getStoredUser();
    if (cached) setUser(cached);

    adminApi
      .me()
      .then((fresh) => {
        saveAuthSession(token, fresh);
        setUser(fresh);
      })
      .catch(() => {
        clearAuthSession();
        router.replace("/login");
      })
      .finally(() => setChecking(false));
  }, [router]);

  const handleLogout = async () => {
    try {
      await adminApi.logout();
    } catch {
      // ignore logout transport error
    }
    clearAuthSession();
    router.replace("/login");
  };

  if (checking && !user) {
    return (
      <div className="flex min-h-screen items-center justify-center text-sm font-medium text-[#647477]">
        Verifying GODASE AI admin session...
      </div>
    );
  }

  if (!user) return null;

  const visibleItems = NAV_ITEMS.filter((i) => i.roles.includes(user.role));
  const matchedNav = NAV_ITEMS.find((i) =>
    i.href === "/" ? pathname === "/" || pathname === "/admin" : pathname?.endsWith(i.href)
  );
  const isRouteAllowed = !matchedNav || matchedNav.roles.includes(user.role);

  return (
    <div className="flex min-h-screen flex-col bg-[#F4F4F6] lg:flex-row">
      <aside className="flex w-full shrink-0 flex-col justify-between bg-[#141413] text-white lg:w-64">
        <div>
          <div className="border-b border-white/10 px-5 py-5">
            <div className="flex items-center gap-2.5">
              <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-[#00798C] font-extrabold text-[#FCC53D]">
                G
              </div>
              <div>
                <div className="text-sm font-bold tracking-tight">GODASE AI</div>
                <div className="text-[11px] text-[#E3F6F8]/70">GCS Admin Console</div>
              </div>
            </div>
          </div>

          <nav className="space-y-1 px-3 py-4" aria-label="Admin navigation">
            {visibleItems.map((item) => {
              const Icon = item.icon;
              const active =
                item.href === "/"
                  ? pathname === "/" || pathname === "/admin"
                  : pathname?.endsWith(item.href);
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={`flex items-center gap-2.5 rounded-xl px-3 py-2.5 text-sm font-medium transition ${
                    active
                      ? "bg-[#00798C] text-white shadow-sm"
                      : "text-white/75 hover:bg-white/10 hover:text-white"
                  }`}
                >
                  <Icon className="h-4 w-4 shrink-0" />
                  <span>{item.label}</span>
                </Link>
              );
            })}
          </nav>
        </div>

        <div className="border-t border-white/10 p-4 text-xs">
          <div className="mb-3 flex items-center gap-2 rounded-xl bg-white/5 p-2.5">
            <Shield className="h-4 w-4 shrink-0 text-[#FCC53D]" />
            <div className="min-w-0">
              <div className="truncate font-semibold text-white">{user.full_name}</div>
              <div className="truncate text-[11px] uppercase tracking-wider text-[#FCC53D]">
                {user.role.replace("_", " ")}
              </div>
            </div>
          </div>
          <button
            type="button"
            onClick={handleLogout}
            className="flex w-full items-center justify-center gap-2 rounded-xl border border-white/15 px-3 py-2 font-semibold text-white/90 transition hover:bg-white/10"
          >
            <LogOut className="h-4 w-4" />
            <span>Sign Out</span>
          </button>
        </div>
      </aside>

      <main className="flex-1 p-5 sm:p-8">
        <header className="mb-6 flex flex-wrap items-center justify-between gap-4 border-b border-black/10 pb-4">
          <div>
            <h1 className="text-2xl font-bold tracking-tight text-[#141413]">{title}</h1>
            {subtitle && <p className="mt-0.5 text-sm text-[#50504C]">{subtitle}</p>}
          </div>

          {typeof includeDemo === "boolean" && onToggleDemo && (
            <label className="inline-flex cursor-pointer items-center gap-2 rounded-full border border-[#00798C]/30 bg-white px-3.5 py-1.5 text-xs font-semibold text-[#141413] shadow-xs">
              <input
                type="checkbox"
                checked={includeDemo}
                onChange={(e) => onToggleDemo(e.target.checked)}
                className="accent-[#00798C]"
              />
              <span>Include Synthetic Demo Records</span>
            </label>
          )}
        </header>

        {isRouteAllowed ? (
          children(user)
        ) : (
          <div className="rounded-2xl border border-amber-200 bg-amber-50 p-6 text-sm text-amber-950">
            <h2 className="font-bold">Access Restricted</h2>
            <p className="mt-1">
              Your role (<span className="font-mono">{user.role}</span>) does not have permission to view this page.
            </p>
            <Link
              href="/"
              className="mt-3 inline-block rounded-xl bg-[#00798C] px-4 py-2 text-xs font-bold text-white"
            >
              Return to Overview
            </Link>
          </div>
        )}
      </main>
    </div>
  );
};
