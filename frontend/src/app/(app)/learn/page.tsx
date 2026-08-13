"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { PathView } from "@/components/path/PathView";
import { fetchCourses, fetchCoursePath } from "@/lib/api";
import type { CoursePath, SkillPathItem } from "@/lib/types";

export default function LearnPage() {
  const router = useRouter();
  const [path, setPath] = useState<CoursePath | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    fetchCourses()
      .then((courses) => (courses[0] ? fetchCoursePath(courses[0].id) : null))
      .then((result) => {
        if (!cancelled) setPath(result);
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
      <main style={{ padding: "var(--space-7)", textAlign: "center" }}>
        <h2>Could not load your path</h2>
        <p>{error}</p>
      </main>
    );
  }

  if (!path) {
    return (
      <main style={{ padding: "var(--space-7)", textAlign: "center" }} aria-busy="true">
        Loading…
      </main>
    );
  }

  const openSkill = (skill: SkillPathItem) => {
    const firstLesson = skill.lesson_ids[0];
    if (firstLesson !== undefined) router.push(`/lesson/${firstLesson}`);
  };

  return (
    <main>
      <PathView units={path.units} onSkillSelect={openSkill} />
    </main>
  );
}
