export function remainingSeconds(deadlineAt: string | null, nowMs: number): number | null {
  if (!deadlineAt) return null;
  const end = Date.parse(deadlineAt);
  if (Number.isNaN(end)) return null;
  return Math.max(0, Math.ceil((end - nowMs) / 1000));
}

export function formatClock(totalSeconds: number): string {
  const safe = Math.max(0, totalSeconds);
  const minutes = Math.floor(safe / 60);
  const seconds = safe % 60;
  return `${minutes}:${seconds.toString().padStart(2, "0")}`;
}

export function formatLeagueCountdown(periodEnd: string, nowMs: number): string {
  const ms = Date.parse(periodEnd) - nowMs;
  if (Number.isNaN(ms) || ms <= 0) return "Resets soon";
  const hours = Math.floor(ms / 3_600_000);
  const days = Math.floor(hours / 24);
  if (days >= 1) return `${days}d ${hours % 24}h left`;
  const minutes = Math.floor((ms % 3_600_000) / 60_000);
  return `${hours}h ${minutes}m left`;
}
