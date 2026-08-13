import type { ReactNode } from "react";

export default function AuthLayout({ children }: { children: ReactNode }) {
  return (
    <div className="auth-shell">
      <div className="auth-brand">
        <div style={{ fontSize: 96 }} aria-hidden="true">
          🦉
        </div>
        <h1 style={{ color: "#fff", fontSize: 42, margin: 0 }}>duolingo</h1>
        <p style={{ fontWeight: 700, fontSize: 18, opacity: 0.95 }}>The free, fun way to learn a language.</p>
      </div>
      <div className="auth-panel">
        <div className="auth-card">{children}</div>
      </div>
    </div>
  );
}
