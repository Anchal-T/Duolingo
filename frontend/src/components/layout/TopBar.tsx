"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { fetchProfile } from "@/lib/api";
import type { TopStats } from "@/lib/types";
import { FlameIcon, GearIcon, GemIcon, HeartIcon } from "@/components/ui/icons";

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
        // Shell still works if stats fail to load.
      });
  }, []);

  return (
    <header className="top-bar">
      <div
        style={{
          maxWidth: "var(--max-content-width)",
          margin: "0 auto",
          height: "100%",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          padding: "0 20px",
          gap: 16,
        }}
      >
        <Link
          href="/learn"
          className="hide-desktop-logo"
          style={{ fontSize: 22, fontWeight: 900, color: "var(--duo-green)" }}
        >
          duolingo
        </Link>
        <nav aria-label="Stats" className="top-bar-stats" style={{ display: "flex", alignItems: "center", gap: 20, marginLeft: "auto" }}>
          <span className="stat-chip" title="Spanish">
            <span aria-hidden="true">🇪🇸</span>
            <span className="hide-sm">ES</span>
          </span>
          <span className="stat-chip" title="Streak" style={{ color: "var(--duo-orange)" }}>
            <FlameIcon />
            <b>{stats.streak}</b>
          </span>
          <span className="stat-chip" title="Gems" style={{ color: "var(--duo-blue)" }}>
            <GemIcon />
            <b>{stats.gems}</b>
          </span>
          <span className="stat-chip" title="Hearts" style={{ color: "var(--duo-red)" }}>
            <HeartIcon filled={stats.hearts > 0} />
            <b>{stats.hearts}</b>
          </span>
          <Link href="/settings" aria-label="Settings" style={{ display: "flex" }}>
            <GearIcon />
          </Link>
        </nav>
      </div>
    </header>
  );
}
