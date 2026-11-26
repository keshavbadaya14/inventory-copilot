import Sidebar from "./Sidebar";
import Header from "./Header";
import { RequireAuth } from "@/components/auth/RequireAuth";

interface Props {
  children: React.ReactNode;
}

export default function DashboardLayout({
  children,
}: Props) {
  return (
    <RequireAuth>
      <div className="flex">

      <Sidebar />

      <div className="ml-64 flex-1 min-h-screen bg-slate-100">

        <Header />

        <main className="p-8">
          {children}
        </main>

      </div>

      </div>
    </RequireAuth>
  );
}