import type { AchievementBadge } from "@/lib/types";

const ICONS: Record<string, string> = {
  flag: "🚩",
  lightning: "⚡",
  flame: "🔥",
  book: "📚",
  star: "⭐",
  crown: "👑",
};

export function AchievementGrid({ badges }: { badges: AchievementBadge[] }) {
  return (
    <div className="achievement-grid">
      {badges.map((badge) => (
        <div
          key={badge.code}
          className={`card achievement-card${badge.earned ? " is-earned" : " is-locked"}`}
        >
          <span className="achievement-icon" aria-hidden="true">
            {ICONS[badge.icon] ?? "🏅"}
          </span>
          <div>
            <div className="achievement-title">{badge.title}</div>
            <div className="achievement-detail">{badge.description}</div>
            {badge.earned ? (
              <div className="achievement-earned">Unlocked</div>
            ) : (
              <div className="achievement-progress">
                {badge.progress}/{badge.target}
              </div>
            )}
          </div>
        </div>
      ))}
    </div>
  );
}
