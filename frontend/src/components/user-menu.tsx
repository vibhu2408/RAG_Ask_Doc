"use client";

import Link from "next/link";
import { signOut, useSession } from "next-auth/react";
import { usePreferences } from "@/components/preferences-provider";

export function UserMenu() {
  const { data: session } = useSession();
  const { avatar, theme, setTheme } = usePreferences();

  if (!session?.user) {
    return null;
  }

  const profileImage = avatar ?? session.user.image ?? null;

  return (
    <div className="sidebar-card user-card">
      <div className="user-row">
        <div className="user-avatar">
          {profileImage ? (
            // eslint-disable-next-line @next/next/no-img-element
            <img alt={session.user.name ?? "User"} src={profileImage} />
          ) : (
            <span>{(session.user.name ?? "U").charAt(0)}</span>
          )}
        </div>
        <div className="user-copy">
          <strong>{session.user.name ?? "Ask My Doc User"}</strong>
          <p className="muted user-email">{session.user.email}</p>
        </div>
      </div>
      <div className="user-actions">
        <Link className="button button-secondary user-action-link" href="/settings">
          Edit profile
        </Link>
        <button
          className="button button-secondary"
          type="button"
          onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
        >
          {theme === "dark" ? "Light mode" : "Dark mode"}
        </button>
      </div>
      <button
        className="button button-primary user-signout"
        type="button"
        onClick={() => signOut({ callbackUrl: "/signin" })}
      >
        Sign out
      </button>
    </div>
  );
}
