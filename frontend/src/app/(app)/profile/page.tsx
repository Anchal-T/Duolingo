"use client";

import { useEffect, useState } from "react";
import type { ReactNode } from "react";
import Link from "next/link";

import { fetchProfile } from "@/lib/api";
import type { Profile } from "@/lib/types";
import { FlameIcon, GemIcon, HeartIcon, StarIcon, XpIcon } from "@/components/ui/icons";

const ACHIEVEMENTS: Record<string, { title: string; detail: string }> = {
  first_steps: { title: "First Steps", detail: "Earn 10 XP" },
  xp_hundred: { title: "Century Club", detail: "Earn 100 XP" },
  streak_three: { title: "On a Roll", detail: "3-day streak" },
  streak_seven: { title: "Week Warrior", detail: "7-day streak" },
};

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
      <div className="page" style={{ textAlign: "center" }}>
        <h2>Could not load profile</h2>
        <p>{error}</p>
      </div>
    );
  }

  if (!profile) {
    return (
      <div className="page" style={{ textAlign: "center" }} aria-busy="true">
        Loading…
      </div>
    );
  }

  const { user, stats } = profile;

  return (
    <div className="page">
      <div className="profile-hero">
        <div className="profile-avatar" aria-hidden="true">
          🦉
        </div>
        <h1 style={{ marginBottom: 4 }}>{user.display_name}</h1>
        <p style={{ color: "var(--duo-text-light)", fontWeight: 700, margin: 0 }}>@{user.username}</p>
        <p style={{ marginTop: 12 }}>
          <Link href="/settings" className="rail-link">
            Settings
          </Link>
        </p>
      </div>

      <h2 style={{ fontSize: 22 }}>Overview</h2>
      <div className="stat-grid">
        <StatCard icon={<FlameIcon />} label="Day streak" value={`${stats.streak}`} accent="var(--duo-orange)" />
        <StatCard icon={<XpIcon />} label="Total XP" value={`${stats.total_xp}`} accent="var(--duo-green)" />
        <StatCard icon={<HeartIcon />} label="Hearts" value={`${stats.hearts}/${stats.hearts_max}`} accent="var(--duo-red)" />
        <StatCard icon={<GemIcon />} label="Gems" value={`${stats.gems}`} accent="var(--duo-blue)" />
        <StatCard icon={<StarIcon />} label="Lessons" value={`${profile.total_lessons_completed}`} accent="var(--duo-yellow)" />
        <StatCard
          icon={<FlameIcon />}
          label="Daily goal"
          value={`${stats.daily_xp}/${stats.daily_goal}`}
          accent="var(--duo-purple)"
        />
      </div>

      <h2 style={{ marginTop: 32, fontSize: 22 }}>Achievements</h2>
      <div style={{ display: "grid", gap: 10 }}>
        {profile.achievements.length === 0 && (
          <p style={{ color: "var(--duo-text-light)" }}>Complete lessons to earn achievements.</p>
        )}
        {profile.achievements.map((id) => {
          const item = ACHIEVEMENTS[id] ?? { title: id, detail: "" };
          return (
            <div key={id} className="card shop-item">
              <span style={{ fontSize: 28 }} aria-hidden="true">
                🏅
              </span>
              <div>
                <div style={{ fontWeight: 800 }}>{item.title}</div>
                <div style={{ color: "var(--duo-text-light)", fontSize: 14 }}>{item.detail}</div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

function StatCard({
  icon,
  label,
  value,
  accent,
}: {
  icon: ReactNode;
  label: string;
  value: string;
  accent: string;
}) {
  return (
    <div className="card stat-card" style={{ borderColor: accent }}>
      {icon}
      <div>
        <div
          style={{
            fontSize: 12,
            color: "var(--duo-text-light)",
            textTransform: "uppercase",
            letterSpacing: 0.5,
            fontWeight: 800,
          }}
        >
          {label}
        </div>
        <b style={{ fontSize: 20 }}>{value}</b>
      </div>
    </div>
  );
}
