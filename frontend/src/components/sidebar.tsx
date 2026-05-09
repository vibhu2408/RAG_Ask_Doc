"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { UserMenu } from "@/components/user-menu";

const navItems = [
  { href: "/", label: "Overview", hint: "Live" },
  { href: "/documents", label: "Documents", hint: "Upload" },
  { href: "/chat", label: "Chat", hint: "RAG" },
  { href: "/settings", label: "Settings", hint: "Profile" }
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-badge">AD</div>
        <div>
          <h1>Ask My Doc</h1>
          <p className="muted">
            Resume-ready RAG workspace for ingestion, retrieval, and grounded answers.
          </p>
        </div>
      </div>

      <nav className="sidebar-nav">
        {navItems.map((item) => {
          const isActive = pathname === item.href;

          return (
            <Link
              key={item.href}
              href={item.href}
              className={`nav-link ${isActive ? "active" : ""}`}
            >
              <span>{item.label}</span>
              <span>{item.hint}</span>
            </Link>
          );
        })}
      </nav>

      <div className="sidebar-card">
        <strong>Backend contract</strong>
        <p className="muted">
          This frontend talks to your FastAPI API using
          {" "}
          <code>/api/v1/documents</code>
          {" "}
          and
          {" "}
          <code>/api/v1/chat/ask</code>.
        </p>
      </div>

      <div className="sidebar-card">
        <strong>Production angle</strong>
        <p className="muted">
          Built to demonstrate ingestion, retrieval quality, grounded answers, and full-stack product thinking.
        </p>
      </div>

      <UserMenu />
    </aside>
  );
}
