import { getServerSession } from "next-auth";
import Link from "next/link";
import { redirect } from "next/navigation";
import { AuthCta } from "@/components/auth-cta";
import { authOptions } from "@/lib/auth";

export default async function SignUpPage() {
  const session = await getServerSession(authOptions);

  if (session) {
    redirect("/");
  }

  return (
    <main className="auth-page">
      <section className="auth-layout">
        <div className="auth-marketing">
          <span className="eyebrow">Launch your workspace</span>
          <h1>Create your Ask My Doc account with one Google click.</h1>
          <p>
            Sign up instantly with Google and move straight into document ingestion,
            indexing, and grounded answer workflows without a separate password flow.
          </p>

          <div className="auth-benefits">
            <div className="auth-benefit-card">
              <strong>Fast onboarding</strong>
              <p className="muted">A clean OAuth flow makes the project feel like a real SaaS product instead of a local demo.</p>
            </div>
            <div className="auth-benefit-card">
              <strong>Ready for expansion</strong>
              <p className="muted">This setup can later support role-based access, user libraries, and persistent chat history.</p>
            </div>
          </div>
        </div>

        <div className="auth-panel">
          <div className="brand auth-brand">
            <div className="brand-badge">AD</div>
            <div>
              <h2>Create account</h2>
              <p className="muted">
                Continue with Google to create your workspace.
              </p>
            </div>
          </div>

          <AuthCta mode="signup" />

          <div className="auth-divider">
            <span>Already have access?</span>
          </div>

          <Link className="button button-secondary auth-switch" href="/signin">
            Go to sign in
          </Link>
        </div>
      </section>
    </main>
  );
}
