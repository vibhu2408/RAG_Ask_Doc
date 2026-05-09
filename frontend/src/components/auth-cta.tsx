"use client";

import { signIn } from "next-auth/react";

export function AuthCta({
  mode
}: {
  mode: "signin" | "signup";
}) {
  const isSignup = mode === "signup";

  return (
    <button
      className="button auth-google-button"
      type="button"
      onClick={() => signIn("google", { callbackUrl: "/" })}
    >
      <span className="auth-google-icon">G</span>
      {isSignup ? "Continue with Google" : "Sign in with Google"}
    </button>
  );
}
