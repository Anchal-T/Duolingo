"use client";

import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useState } from "react";

import { ApiError, login, register } from "@/lib/api";
import { Button } from "@/components/ui/Button";

type Mode = "login" | "register";

export default function LoginPage() {
  return (
    <Suspense fallback={null}>
      <LoginForm />
    </Suspense>
  );
}

function LoginForm() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const next = searchParams.get("next") ?? "/learn";

  const [mode, setMode] = useState<Mode>("login");
  const [email, setEmail] = useState("");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const submit = async (event: React.FormEvent) => {
    event.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      if (mode === "login") {
        await login(email, password);
      } else {
        await register({ email, username, password });
      }
      router.push(next);
      router.refresh();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Something went wrong");
      setSubmitting(false);
    }
  };

  return (
    <div>
      <div style={{ textAlign: "center", marginBottom: "var(--space-5)" }}>
        <div style={{ fontSize: 48 }}>🦉</div>
        <h1 style={{ color: "var(--duo-green)", fontSize: 28 }}>Duolingo Clone</h1>
      </div>

      <div role="tablist" style={{ display: "flex", gap: "var(--space-2)", marginBottom: "var(--space-5)" }}>
        {(["login", "register"] as const).map((tab) => (
          <button
            key={tab}
            role="tab"
            aria-selected={mode === tab}
            onClick={() => setMode(tab)}
            style={{
              flex: 1,
              padding: "var(--space-3)",
              borderRadius: "var(--radius-md)",
              border: mode === tab ? "3px solid var(--duo-green)" : "2px solid var(--duo-border)",
              background: mode === tab ? "#eef9e4" : "var(--duo-bg)",
              fontWeight: 800,
              textTransform: "capitalize",
              color: "var(--duo-text)",
            }}
          >
            {tab === "login" ? "Log in" : "Create account"}
          </button>
        ))}
      </div>

      <form onSubmit={submit} style={{ display: "flex", flexDirection: "column", gap: "var(--space-3)" }}>
        <label style={labelStyle}>
          Email
          <input
            type="email"
            required
            value={email}
            onChange={(event) => setEmail(event.target.value)}
            style={inputStyle}
            autoComplete="email"
          />
        </label>

        {mode === "register" && (
          <label style={labelStyle}>
            Username
            <input
              value={username}
              required
              minLength={3}
              maxLength={50}
              onChange={(event) => setUsername(event.target.value)}
              style={inputStyle}
              autoComplete="username"
            />
          </label>
        )}

        <label style={labelStyle}>
          Password
          <input
            type="password"
            required
            minLength={mode === "register" ? 8 : undefined}
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            style={inputStyle}
            autoComplete={mode === "login" ? "current-password" : "new-password"}
          />
        </label>

        {error && (
          <p role="alert" style={{ color: "var(--duo-red)", margin: 0 }}>
            {error}
          </p>
        )}

        <Button type="submit" disabled={submitting}>
          {mode === "login" ? "Log in" : "Create account"}
        </Button>
      </form>

      <p style={{ textAlign: "center", marginTop: "var(--space-5)", color: "var(--duo-text-light)" }}>
        Demo learner: demo@duolingo.app · password123
        <br />
        <Link href="/learn" style={{ color: "var(--duo-blue)" }}>
          Or skip straight to the path
        </Link>
      </p>
    </div>
  );
}

const labelStyle: React.CSSProperties = {
  display: "flex",
  flexDirection: "column",
  gap: 6,
  fontWeight: 700,
  color: "var(--duo-text)",
};

const inputStyle: React.CSSProperties = {
  padding: "var(--space-3)",
  fontSize: 16,
  borderRadius: "var(--radius-md)",
  border: "2px solid var(--duo-border)",
  outline: "none",
  color: "var(--duo-text)",
};
