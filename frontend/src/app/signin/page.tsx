import { getServerSession } from "next-auth";
import Link from "next/link";
import { redirect } from "next/navigation";
import { AuthCta } from "@/components/auth-cta";
import { authOptions } from "@/lib/auth";

export default async function SignInPage() {
  const session = await getServerSession(authOptions);

  if (session) {
    redirect("/");
  }

  return (
    <main className="auth-page">
      <section className="auth-layout">
        <div className="auth-marketing">
          <span className="eyebrow">Google OAuth enabled</span>
          <h1>Sign in to your document intelligence workspace.</h1>
          <p>
            Authenticate with Google to open your RAG dashboard, manage document ingestion,
            and run grounded Q&amp;A flows from one secure workspace.
          </p>

          <div className="auth-benefits">
            <div className="auth-benefit-card">
              <strong>Secure access</strong>
              <p className="muted">Only authenticated users can reach the dashboard, documents, and chat flows.</p>
            </div>
            <div className="auth-benefit-card">
              <strong>Production-ready UX</strong>
              <p className="muted">This mirrors the type of sign-in experience recruiters expect in a polished product build.</p>
            </div>
          </div>
        </div>

        <div className="auth-panel">
          <div className="brand auth-brand">
            <div className="brand-badge">AD</div>
            <div>
              <h2>Welcome back</h2>
              <p className="muted">
                Use your Google account to access Ask My Doc.
              </p>
            </div>
          </div>

          <AuthCta mode="signin" />

          <div className="auth-divider">
            <span>New here?</span>
          </div>

          <Link className="button button-secondary auth-switch" href="/signup">
            Create your account
          </Link>

          <p className="helper auth-helper">
            To enable Google auth, add `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`,
            `NEXTAUTH_URL`, and `NEXTAUTH_SECRET` in `frontend/.env.local`.
          </p>
        </div>
      </section>
    </main>
  );
}
