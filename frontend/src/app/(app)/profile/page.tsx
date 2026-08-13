"use client";

import { useEffect, useState } from "react";

import { fetchProfile } from "@/lib/api";
import type { Profile } from "@/lib/types";
import { FlameIcon, GemIcon, HeartIcon, StarIcon, XpIcon } from "@/components/ui/icons";

export default function ProfilePage() {
  const [profile, setProfile] = useState<Profile | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchProfile()
      .then(setProfile)
      .catch((err: Error) => setError(err.message));
  }, []);

  if (error) {
    return (
      <main style={{ padding: "var(--space-7)", textAlign: "center" }}>
        <h2>Could not load profile</h2>
        <p>{error}</p>
      </main>
    );
  }

  if (!profile) {
    return (
      <main style={{ padding: "var(--space-7)", textAlign: "center" }} aria-busy="true">
        Loading…
      </main>
    );
  }

  const { user, stats } = profile;

  return (
    <main style={{ maxWidth: 640, margin: "0 auto", padding: "var(--space-5)" }}>
      <div style={{ textAlign: "center", marginBottom: "var(--space-6)" }}>
        <div
          style={{
            width: 96,
            height: 96,
            margin: "0 auto",
            borderRadius: "50%",
            background: "var(--duo-yellow)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontSize: 44,
          }}
        >
          🦉
        </div>
        <h1>{user.display_name}</h1>
        <p style={{ color: "var(--duo-text-light)" }}>@{user.username}</p>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "repeat(2, 1fr)", gap: "var(--space-3)" }}>
        <StatCard icon={<FlameIcon />} label="Streak" value={`${stats.streak} days`} />
        <StatCard icon={<XpIcon />} label="Total XP" value={`${stats.total_xp}`} />
        <StatCard icon={<HeartIcon />} label="Hearts" value={`${stats.hearts}/${stats.hearts_max}`} />
        <StatCard icon={<GemIcon />} label="Gems" value={`${stats.gems}`} />
        <StatCard icon={<StarIcon />} label="Lessons" value={`${profile.total_lessons_completed}`} />
        <StatCard
          icon={<FlameIcon />}
          label="Daily goal"
          value={`${stats.daily_xp}/${stats.daily_goal} XP${stats.daily_goal_met ? " ✓" : ""}`}
        />
      </div>

      <h2 style={{ marginTop: "var(--space-6)" }}>Achievements</h2>
      <div style={{ display: "flex", gap: "var(--space-2)", flexWrap: "wrap" }}>
        {profile.achievements.length === 0 && (
          <p style={{ color: "var(--duo-text-light)" }}>Complete lessons to earn achievements.</p>
        )}
        {profile.achievements.map((achievement) => (
          <span
            key={achievement}
            style={{
              padding: "var(--space-2) var(--space-3)",
              borderRadius: "var(--radius-md)",
              background: "var(--duo-bg-muted)",
              border: "2px solid var(--duo-border)",
              fontWeight: 700,
            }}
          >
            {achievement}
          </span>
        ))}
      </div>
    </main>
  );
}

function StatCard({ icon, label, value }: { icon: React.ReactNode; label: string; value: string }) {
  return (
    <div
      style={{
        padding: "var(--space-4)",
        borderRadius: "var(--radius-md)",
        background: "var(--duo-bg-muted)",
        display: "flex",
        alignItems: "center",
        gap: "var(--space-3)",
      }}
    >
      {icon}
      <div>
        <div style={{ fontSize: 12, color: "var(--duo-text-light)", textTransform: "uppercase", letterSpacing: 0.5 }}>
          {label}
        </div>
        <b style={{ fontSize: 16 }}>{value}</b>
      </div>
    </div>
  );
}
