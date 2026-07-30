"use client";

import { Bell, Search, UserCircle } from "lucide-react";

export default function Header() {
  return (
    <header className="h-16 bg-white border-b flex items-center justify-between px-8">

      {/* Left */}
      <div className="flex items-center gap-3">
        <Search className="text-gray-400" size={20} />
        <input
          type="text"
          placeholder="Search products, warehouses..."
          className="outline-none w-80"
        />
      </div>

      {/* Right */}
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