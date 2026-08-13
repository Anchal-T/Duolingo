import { formatClock } from "@/lib/time";

export function ChallengeTimer({ remaining }: { remaining: number | null }) {
  if (remaining === null) return null;
  const low = remaining <= 10;
  return (
    <span className={`challenge-timer${low ? " is-low" : ""}`} aria-label={`${remaining} seconds remaining`}>
      {formatClock(remaining)}
    </span>
  );
}
