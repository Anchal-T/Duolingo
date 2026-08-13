"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { fetchProfile } from "@/lib/api";
import type { TopStats } from "@/lib/types";
import { FlameIcon, GemIcon, HeartIcon, XpIcon } from "@/components/ui/icons";

const EMPTY_STATS: TopStats = {
  streak: 0,
  total_xp: 0,
  hearts: 0,
  hearts_max: 5,
  gems: 0,
  daily_goal: 10,
  daily_xp: 0,
  daily_goal_met: false,
};

export function TopBar() {
  const [stats, setStats] = useState<TopStats>(EMPTY_STATS);

  useEffect(() => {
    fetchProfile()
      .then((profile) => setStats(profile.stats))
      .catch(() => {
        // The app shell is still usable; stats render as zeroes.
      });
  }, []);

  return (
    <header
      style={{
        position: "sticky",
        top: 0,
        zIndex: 20,
        background: "var(--duo-bg)",
        borderBottom: "2px solid var(--duo-border)",
        height: "var(--top-bar-height)",
      }}
    >
      <div
        style={{
          maxWidth: "var(--max-content-width)",
          margin: "0 auto",
          height: "100%",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          padding: "0 var(--space-4)",
          gap: "var(--space-4)",
        }}
      >
        <Link href="/learn" style={{ fontSize: 22, fontWeight: 900, color: "var(--duo-green)" }}>
          Duolingo
        </Link>

        <nav aria-label="Stats" style={{ display: "flex", alignItems: "center", gap: "var(--space-4)" }}>
          <span title="Streak" style={statStyle}>
            <FlameIcon />
            <b>{stats.streak}</b>
          </span>
          <span title="Total XP" style={statStyle}>
            <XpIcon />
            <b>{stats.total_xp}</b>
          </span>
          <span title="Hearts" style={statStyle}>
            <HeartIcon filled={stats.hearts > 0} />
            <b>{stats.hearts}</b>
          </span>
          <span title="Gems" style={statStyle}>
            <GemIcon />
            <b>{stats.gems}</b>
          </span>
        </nav>
      </div>
    </header>
  );
}

const statStyle: React.CSSProperties = {
  display: "inline-flex",
  alignItems: "center",
  gap: 4,
  color: "var(--duo-text)",
};
