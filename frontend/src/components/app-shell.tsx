import { Sidebar } from "@/components/sidebar";

export function AppShell({
  children
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="shell">
      <div className="shell-grid">
        <Sidebar />
        <main className="main">{children}</main>
      </div>
    </div>
  );
}
