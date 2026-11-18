"use client";

import { Bell, UserCircle } from "lucide-react";

export default function Header() {
  return (
    <header className="flex h-16 items-center justify-end border-b bg-white px-8">
      <div className="flex items-center gap-6">

        <Bell
          size={22}
          className="cursor-pointer text-gray-600"
        />

        <UserCircle
          size={34}
          className="cursor-pointer text-gray-700"
        />

      </div>

    </header>
  );
}