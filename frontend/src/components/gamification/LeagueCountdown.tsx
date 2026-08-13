"use client";

import { useEffect, useState } from "react";

import { formatLeagueCountdown } from "@/lib/time";

export function LeagueCountdown({ periodEnd }: { periodEnd: string }) {
  const [now, setNow] = useState(() => Date.now());

  useEffect(() => {
    const id = window.setInterval(() => setNow(Date.now()), 30_000);
    return () => window.clearInterval(id);
  }, []);

  return <p className="league-countdown">{formatLeagueCountdown(periodEnd, now)}</p>;
}
