import { NextAuthOptions } from "next-auth";
import GoogleProvider from "next-auth/providers/google";

export const authOptions: NextAuthOptions = {
  providers: [
    GoogleProvider({
      clientId: process.env.GOOGLE_CLIENT_ID ?? "",
      clientSecret: process.env.GOOGLE_CLIENT_SECRET ?? ""
    })
  ],
  pages: {
    signIn: "/signin"
  },
  session: {
    strategy: "jwt"
  },
  callbacks: {
    async session({ session, token }) {
      if (session.user && token.sub) {
        session.user.name = session.user.name ?? token.name ?? "Ask My Doc User";
        session.user.email = session.user.email ?? token.email ?? "";
        session.user.image = session.user.image ?? (typeof token.picture === "string" ? token.picture : null);
      }

      return session;
    }
  }
};
