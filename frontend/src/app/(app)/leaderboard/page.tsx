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

  const demoteFrom = data && data.entries.length > 5 ? data.entries.length - 2 : null;

  return (
    <div className="page">
      <div className="lb-hero">
        <div style={{ fontSize: 48 }} aria-hidden="true">
          🏆
        </div>
        <h1 style={{ margin: "8px 0 4px" }}>Ruby League</h1>
        <p style={{ color: "var(--duo-text-light)", fontWeight: 700, margin: 0 }}>This week’s top learners</p>
      </div>
      {error && <p style={{ textAlign: "center", color: "var(--duo-red)" }}>{error}</p>}
      {!data && !error && <p style={{ textAlign: "center" }}>Loading…</p>}
      {data && (
        <ol className="lb-list">
          {data.entries.map((entry) => {
            const zone =
              entry.rank <= 3 ? " is-top" : demoteFrom !== null && entry.rank >= demoteFrom ? " is-demote" : "";
            return (
              <li key={entry.user_id} className={`card lb-row${entry.is_me ? " is-me" : ""}${zone}`}>
                <b style={{ width: 28, color: entry.rank <= 3 ? "var(--duo-orange)" : "var(--duo-text-light)" }}>
                  {entry.rank}
                </b>
                <span className="lb-avatar" aria-hidden="true">
                  🦉
                </span>
                <span style={{ flex: 1, fontWeight: 800 }}>
                  {entry.display_name}
                  {entry.is_me && <small style={{ color: "var(--duo-blue)", marginLeft: 8 }}>you</small>}
                </span>
                <span style={{ color: "var(--duo-orange)", fontWeight: 800 }}>{entry.current_streak} 🔥</span>
                <b>{entry.total_xp} XP</b>
              </li>
            );
          })}
        </ol>
      )}
    </div>
  );
}
