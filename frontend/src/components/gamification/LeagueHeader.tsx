import { LeagueCountdown } from "@/components/gamification/LeagueCountdown";

export function LeagueHeader({ leagueName, periodEnd }: { leagueName: string; periodEnd: string }) {
  return (
    <div className="lb-hero">
      <div style={{ fontSize: 48 }} aria-hidden="true">
        🏆
      </div>
      <h1 style={{ margin: "8px 0 4px" }}>{leagueName}</h1>
      <LeagueCountdown periodEnd={periodEnd} />
    </div>
  );
}
