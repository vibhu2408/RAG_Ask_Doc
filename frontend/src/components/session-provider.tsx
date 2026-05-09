"use client";

import { SessionProvider as NextAuthSessionProvider } from "next-auth/react";
import { Session } from "next-auth";
import { PreferencesProvider } from "@/components/preferences-provider";

export function SessionProvider({
  children,
  session
}: {
  children: React.ReactNode;
  session: Session | null;
}) {
  return (
    <NextAuthSessionProvider session={session}>
      <PreferencesProvider>{children}</PreferencesProvider>
    </NextAuthSessionProvider>
  );
}
