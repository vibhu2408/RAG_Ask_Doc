import type { Metadata } from "next";
import { getServerSession } from "next-auth";
import { IBM_Plex_Sans, Space_Grotesk } from "next/font/google";
import { SessionProvider } from "@/components/session-provider";
import { authOptions } from "@/lib/auth";
import "./globals.css";

const bodyFont = IBM_Plex_Sans({
  subsets: ["latin"],
  variable: "--font-body",
  weight: ["400", "500", "600", "700"]
});

const displayFont = Space_Grotesk({
  subsets: ["latin"],
  variable: "--font-display",
  weight: ["500", "700"]
});

export const metadata: Metadata = {
  title: "Ask My Doc",
  description:
    "Production-style RAG frontend for uploading documents, indexing knowledge, and asking grounded questions."
};

export default async function RootLayout({
  children
}: Readonly<{
  children: React.ReactNode;
}>) {
  const session = await getServerSession(authOptions);

  return (
    <html lang="en">
      <body className={`${bodyFont.variable} ${displayFont.variable}`}>
        <SessionProvider session={session}>{children}</SessionProvider>
      </body>
    </html>
  );
}
