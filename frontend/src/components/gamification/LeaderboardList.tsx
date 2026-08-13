import type { LeaderboardEntry } from "@/lib/types";

export function LeaderboardList({
  entries,
  compact = false,
}: {
  entries: LeaderboardEntry[];
  compact?: boolean;
}) {
  if (compact) {
    return (
      <ol className="rail-ranks">
        {entries.map((entry) => (
          <li key={entry.user_id} className={entry.is_me ? "is-me" : undefined}>
            <span className="rank-n">{entry.rank}</span>
            <span className="rank-name">{entry.display_name}</span>
            <span>{entry.weekly_xp} XP</span>
          </li>
        ))}
      </ol>
    );
  }

  return (
    <ol className="lb-list">
      {entries.map((entry) => (
        <li
          key={entry.user_id}
          className={`card lb-row is-${entry.zone}${entry.is_me ? " is-me" : ""}`}
        >
          <b style={{ width: 28, color: entry.rank <= 3 ? "var(--duo-orange)" : "var(--duo-text-light)" }}>
            {entry.rank}
          </b>
          <span className="lb-avatar" aria-hidden="true">
            🦉
          </span>
          <span style={{ flex: 1, fontWeight: 800 }}>
            {entry.display_name}
            {entry.is_me && (
              <small style={{ color: "var(--duo-blue)", marginLeft: 8 }}>you</small>
            )}
          </span>
          <b>{entry.weekly_xp} XP</b>
        </li>
      ))}
    </ol>
  );
}
