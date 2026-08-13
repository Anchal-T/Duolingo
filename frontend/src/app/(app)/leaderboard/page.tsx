"use client";

import { useEffect, useState } from "react";

import { fetchLeaderboard } from "@/lib/api";
import type { Leaderboard } from "@/lib/types";

export default function LeaderboardPage() {
  const [data, setData] = useState<Leaderboard | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchLeaderboard()
      .then(setData)
      .catch((err: Error) => setError(err.message));
  }, []);

  return (
    <main style={{ maxWidth: 640, margin: "0 auto", padding: "var(--space-5)" }}>
      <h1 style={{ textAlign: "center" }}>Leaderboard</h1>
      {error && <p style={{ textAlign: "center", color: "var(--duo-red)" }}>{error}</p>}
      {!data && !error && <p style={{ textAlign: "center" }}>Loading…</p>}
      {data && (
        <ol style={{ listStyle: "none", padding: 0, display: "flex", flexDirection: "column", gap: "var(--space-2)" }}>
          {data.entries.map((entry) => (
            <li
              key={entry.user_id}
              style={{
                display: "flex",
                alignItems: "center",
                gap: "var(--space-3)",
                padding: "var(--space-3) var(--space-4)",
                borderRadius: "var(--radius-md)",
                background: entry.is_me ? "#e7f6ff" : "var(--duo-bg-muted)",
                border: entry.is_me ? "2px solid var(--duo-blue)" : "none",
              }}
            >
              <b style={{ width: 32 }}>{entry.rank}</b>
              <span style={{ flex: 1, fontWeight: 700 }}>
                {entry.display_name}
                {entry.is_me && <small style={{ color: "var(--duo-blue)", marginLeft: 8 }}>(you)</small>}
              </span>
              <span title="Streak">🔥 {entry.current_streak}</span>
              <b>{entry.total_xp} XP</b>
            </li>
          ))}
        </ol>
      )}
    </main>
  );
}
