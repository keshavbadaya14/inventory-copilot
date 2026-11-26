"use client";

import { Bell, UserCircle } from "lucide-react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/components/providers/auth-provider";

export default function Header() {
  const { user, signOut } = useAuth();
  const router = useRouter();

  return (
    <header className="flex h-16 items-center justify-end border-b bg-white px-8">
      <div className="flex items-center gap-6">

        <Bell
          size={22}
          className="cursor-pointer text-gray-600"
        />

        <div className="flex items-center gap-3">
          <UserCircle size={30} aria-hidden="true" className="text-gray-700" />
          <span className="hidden text-sm text-slate-600 sm:inline">
            {user?.email}
          </span>
          <button
            type="button"
            onClick={() => {
              signOut();
              router.replace("/login");
            }}
            className="rounded-lg border border-slate-300 px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-50"
          >
            Sign out
          </button>
        </div>
      </div>

    </header>
  );
}