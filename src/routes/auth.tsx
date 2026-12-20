import { createFileRoute, redirect, useNavigate, useRouter } from "@tanstack/react-router";
import { ArrowRight, LockKeyhole, ShieldCheck } from "lucide-react";
import { useState, type FormEvent } from "react";

export const Route = createFileRoute("/auth")({
  beforeLoad: async ({ context }) => {
    const user = await context.auth.restoreSession();
    if (user !== null) throw redirect({ to: "/dashboard" });
  },
  head: () => ({
    meta: [
      { title: "Sign in | CyberPatrol AI" },
      { name: "description", content: "Sign in to your local CyberPatrol AI analyst workspace." },
      { property: "og:title", content: "Sign in | CyberPatrol AI" },
      { property: "og:description", content: "Access the protected local analyst workspace." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: SignInPage,
});

function SignInPage() {
  const { auth } = Route.useRouteContext();
  const navigate = useNavigate({ from: "/auth" });
  const router = useRouter();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [errorMessage, setErrorMessage] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setErrorMessage("");
    setIsSubmitting(true);
    try {
      await auth.login(username.trim(), password);
      await router.invalidate();
      await navigate({ to: "/dashboard" });
    } catch (error) {
      setErrorMessage(error instanceof Error ? error.message : "Unable to sign in to the local workspace.");
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <main className="auth-page">
      <div className="auth-backdrop-grid" aria-hidden="true" />
      <section className="auth-layout">
        <div className="auth-story">
          <div className="auth-brand"><span className="auth-brand-symbol"><ShieldCheck size={23} /></span><span><strong>CyberPatrol<span> AI</span></strong><small>CYBER CRIME WING</small></span></div>
          <p className="auth-eyebrow"><span /> SECURE LOCAL OPERATIONS</p>
          <h1>Digital vigilance,<br /><span>under your control.</span></h1>
          <p className="auth-story-copy">A private intelligence workspace for authorised officers. Evidence, configuration, and access records remain within the local installation.</p>
          <div className="auth-feature-list">
            <div><LockKeyhole size={15} /><span>Local data storage</span></div>
            <div><ShieldCheck size={15} /><span>Analyst and administrator roles</span></div>
            <div><FileProtectionIcon /><span>Configurable review criteria</span></div>
          </div>
          <div className="auth-story-note"><span className="auth-story-note-rule" /><span>ASSISTED ANALYSIS. ACCOUNTABLE DECISIONS.</span></div>
        </div>

        <div className="auth-panel-wrap">
          <div className="auth-panel-kicker"><span className="auth-panel-pulse" /> PRIVATE ACCESS <span>·</span> LOCAL INSTALLATION</div>
          <div className="auth-panel">
            <div className="auth-panel-heading"><span className="auth-panel-icon"><LockKeyhole size={18} /></span><span className="auth-shield-micro"><ShieldCheck size={18} /></span></div>
            <p className="auth-panel-label">OFFICER SIGN-IN</p>
            <h2>Welcome back</h2>
            <p className="auth-panel-description">Use your locally configured analyst or administrator account.</p>
            <form className="auth-form" onSubmit={handleSubmit}>
              <label htmlFor="officer-username">Username</label>
              <input id="officer-username" name="username" type="text" autoComplete="username" value={username} onChange={(event) => setUsername(event.target.value)} placeholder="Enter your username" required />
              <div className="auth-password-row"><label htmlFor="officer-password">Password</label><span><LockKeyhole size={11} /> PROTECTED</span></div>
              <input id="officer-password" name="password" type="password" autoComplete="current-password" value={password} onChange={(event) => setPassword(event.target.value)} placeholder="Enter your password" required />
              {errorMessage ? <p className="auth-error" role="alert">{errorMessage}</p> : null}
              <button className="auth-submit" type="submit" disabled={isSubmitting || !username.trim() || !password}>
                <span>{isSubmitting ? "Verifying local account…" : "Sign in securely"}</span><ArrowRight size={17} />
              </button>
            </form>
            <div className="auth-session-note"><span><LockKeyhole size={13} /></span><p>Your session stays in this browser tab and can be ended at any time.</p></div>
          </div>
          <div className="auth-panel-footer"><span><LockKeyhole size={12} /> PRIVATE LOCAL SESSION</span><span>BEARER SESSION · AUTO EXPIRES</span></div>
        </div>
      </section>
      <footer className="auth-footer"><span>CYBERPATROL AI · PHASE 1</span><span>HUMAN VERIFICATION REMAINS CENTRAL</span></footer>
    </main>
  );
}

function FileProtectionIcon() {
  return <ShieldCheck size={15} aria-hidden="true" />;
}
