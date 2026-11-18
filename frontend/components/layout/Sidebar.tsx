"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Package, Warehouse, Boxes, ArrowRightLeft, BarChart3, Bot, LayoutDashboard } from "lucide-react";

const menu = [
  { name: "Dashboard", href: "/dashboard", icon: LayoutDashboard },
  { name: "Products", href: "/products", icon: Package },
  { name: "Warehouses", href: "/warehouses", icon: Warehouse },
  { name: "Inventory", href: "/inventory", icon: Boxes },
  { name: "Transactions", href: "/transactions", icon: ArrowRightLeft },
  { name: "Analytics", href: "/analytics", icon: BarChart3 },
  { name: "AI Copilot", href: "/copilot", icon: Bot },
];

export default function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="w-64 bg-slate-900 text-white h-screen fixed left-0 top-0">
      <div className="p-6 text-2xl font-bold border-b border-slate-700">
        Inventory Copilot
      </div>

      <nav className="p-4 space-y-2">
        {menu.map((item) => {
          const Icon = item.icon;

          return (
            <Link
              key={item.name}
              href={item.href}
              aria-current={pathname === item.href ? "page" : undefined}
              className={`flex items-center gap-3 rounded-lg px-4 py-3 transition ${
                pathname === item.href
                  ? "bg-slate-800 text-white"
                  : "text-slate-300 hover:bg-slate-800 hover:text-white"
              }`}
            >
              <Icon size={20} />
              {item.name}
            </Link>
          );
        })}
      </nav>
    </aside>
  );
}