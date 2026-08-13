"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { PathView } from "@/components/path/PathView";
import { lessonPathForSkill } from "@/components/path/next-lesson";
import { Button } from "@/components/ui/Button";
import { ProgressBar } from "@/components/ui/ProgressBar";
import { FlameIcon, GemIcon, HeartIcon } from "@/components/ui/icons";
import { fetchCourses, fetchCoursePath, fetchLeaderboard, fetchProfile } from "@/lib/api";
import type { CoursePath, Leaderboard, Profile, SkillPathItem } from "@/lib/types";

export default function LearnPage() {
  const router = useRouter();
  const [path, setPath] = useState<CoursePath | null>(null);
  const [profile, setProfile] = useState<Profile | null>(null);
  const [board, setBoard] = useState<Leaderboard | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    Promise.all([
      fetchCourses().then((courses) => (courses[0] ? fetchCoursePath(courses[0].id) : null)),
      fetchProfile(),
      fetchLeaderboard().catch(() => null),
    ])
      .then(([coursePath, nextProfile, nextBoard]) => {
        if (cancelled) return;
        setPath(coursePath);
        setProfile(nextProfile);
        setBoard(nextBoard);
      })
      .catch((err: Error) => {
        if (!cancelled) setError(err.message);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  if (error) {
    return (
      <div className="page" style={{ textAlign: "center" }}>
        <h2>Could not load your path</h2>
        <p>{error}</p>
      </div>
    );
  }

  if (!path) {
    return (
      <div className="page" style={{ textAlign: "center" }} aria-busy="true">
        Loading…
      </div>
    );
  }

  const openSkill = (skill: SkillPathItem) => {
    const href = lessonPathForSkill(skill);
    if (href) router.push(href);
  };

  const myRank = board?.entries.find((entry) => entry.is_me);

  return (
    <div className="learn-layout">
      {profile && (
        <div className="mobile-quest card">
          <div className="quest-row">
            <span>Daily Quests</span>
            <span style={{ color: profile.stats.daily_goal_met ? "var(--duo-green)" : "var(--duo-text-light)" }}>
              {profile.stats.daily_xp}/{profile.stats.daily_goal} XP
            </span>
          </div>
          <ProgressBar value={profile.stats.daily_goal > 0 ? profile.stats.daily_xp / profile.stats.daily_goal : 0} />
        </div>
      )}
      <PathView units={path.units} onSkillSelect={openSkill} />
      <aside className="right-rail">
        {profile && (
          <div className="rail-stats">
            <span className="stat-chip" title="Spanish">
              🇪🇸
            </span>
            <span className="stat-chip" title="Streak" style={{ color: "var(--duo-orange)" }}>
              <FlameIcon />
              <b>{profile.stats.streak}</b>
            </span>
            <span className="stat-chip" title="Gems" style={{ color: "var(--duo-blue)" }}>
              <GemIcon />
              <b>{profile.stats.gems}</b>
            </span>
            <span className="stat-chip" title="Hearts" style={{ color: "var(--duo-red)" }}>
              <HeartIcon filled={profile.stats.hearts > 0} />
              <b>{profile.stats.hearts}</b>
            </span>
          </div>
        )}
        {board && (
          <div className="rail-card">
            <h3>Ruby League</h3>
            {myRank && (
              <p className="rail-copy">
                You&apos;re <b>#{myRank.rank}</b> this week — keep it up!
              </p>
            )}
            <ol className="rail-ranks">
              {board.entries.slice(0, 3).map((entry) => (
                <li key={entry.user_id} className={entry.is_me ? "is-me" : undefined}>
                  <span className="rank-n">{entry.rank}</span>
                  <span className="rank-name">{entry.display_name}</span>
                  <span>{entry.total_xp} XP</span>
                </li>
              ))}
            </ol>
            <Link href="/leaderboard" className="rail-link">
              View league
            </Link>
          </div>
        )}
        {profile && (
          <div className="rail-card">
            <h3>Daily Quests</h3>
            <div className="quest-row">
              <span>Earn {profile.stats.daily_goal} XP</span>
              <span style={{ color: profile.stats.daily_goal_met ? "var(--duo-green)" : "var(--duo-text-light)" }}>
                {profile.stats.daily_xp}/{profile.stats.daily_goal}
              </span>
            </div>
            <ProgressBar value={profile.stats.daily_goal > 0 ? profile.stats.daily_xp / profile.stats.daily_goal : 0} />
          </div>
        )}
        <div className="rail-card super-card">
          <div className="super-owl" aria-hidden="true">
            🦉
          </div>
          <h3>Try Super</h3>
          <p className="rail-copy">No ads, unlimited hearts, and legendary practice.</p>
          <Link href="/shop">
            <Button type="button">Try 2 weeks free</Button>
          </Link>
        </div>
      </aside>
    </div>
  );
}
