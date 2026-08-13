"use client";

import { useEffect, useState } from "react";

import { fetchLeaderboard } from "@/lib/api";
import type { Leaderboard } from "@/lib/types";
import { LeaderboardList } from "@/components/gamification/LeaderboardList";
import { LeagueHeader } from "@/components/gamification/LeagueHeader";

export default function LeaderboardPage() {
  const [data, setData] = useState<Leaderboard | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchLeaderboard()
      .then(setData)
      .catch((err: Error) => setError(err.message));
  }, []);

  return (
    <div className="page">
      {data ? (
        <LeagueHeader leagueName={data.league_name} periodEnd={data.period_end} />
      ) : (
        <div className="lb-hero">
          <div style={{ fontSize: 48 }} aria-hidden="true">
            🏆
          </div>
          <h1 style={{ margin: "8px 0 4px" }}>League</h1>
        </div>
      )}
      {error && <p style={{ textAlign: "center", color: "var(--duo-red)" }}>{error}</p>}
      {!data && !error && <p style={{ textAlign: "center" }}>Loading…</p>}
      {data && <LeaderboardList entries={data.entries} />}
    </div>
  );
}
