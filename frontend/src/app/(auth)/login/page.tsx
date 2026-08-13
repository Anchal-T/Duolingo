"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useState, type FormEvent } from "react";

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

  const submit = async (event: FormEvent) => {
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
      <div style={{ textAlign: "center", marginBottom: 24 }}>
        <div className="auth-mobile-owl" style={{ fontSize: 48 }} aria-hidden="true">
          🦉
        </div>
        <h1 style={{ color: "var(--duo-green)", fontSize: 32, margin: "8px 0 0" }}>
          {mode === "login" ? "Log in" : "Create a profile"}
        </h1>
      </div>

      <div role="tablist" style={{ display: "flex", gap: 8, marginBottom: 24 }}>
        {(["login", "register"] as const).map((tab) => (
          <button
            key={tab}
            type="button"
            className="tab"
            role="tab"
            aria-selected={mode === tab}
            onClick={() => setMode(tab)}
          >
            {tab === "login" ? "Log in" : "Sign up"}
          </button>
        ))}
      </div>

      <form onSubmit={submit} style={{ display: "flex", flexDirection: "column", gap: 14 }}>
        <label className="field">
          Email
          <input
            type="email"
            required
            value={email}
            onChange={(event) => setEmail(event.target.value)}
            autoComplete="email"
          />
        </label>
        {mode === "register" && (
          <label className="field">
            Username
            <input
              value={username}
              required
              minLength={3}
              maxLength={50}
              onChange={(event) => setUsername(event.target.value)}
              autoComplete="username"
            />
          </label>
        )}
        <label className="field">
          Password
          <input
            type="password"
            required
            minLength={mode === "register" ? 8 : undefined}
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            autoComplete={mode === "login" ? "current-password" : "new-password"}
          />
        </label>
        {error && (
          <p role="alert" style={{ color: "var(--duo-red)", margin: 0, fontWeight: 700 }}>
            {error}
          </p>
        )}
        <Button type="submit" disabled={submitting} style={{ width: "100%" }}>
          {mode === "login" ? "Log in" : "Create account"}
        </Button>
      </form>

      <p style={{ textAlign: "center", marginTop: 24, color: "var(--duo-text-light)", fontWeight: 700 }}>
        Demo: demo@duolingo.app · password123
      </p>
    </div>
  );
}
