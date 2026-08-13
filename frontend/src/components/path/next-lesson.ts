import type { SkillPathItem } from "@/lib/types";

/** Lesson the path should open: next incomplete, or first lesson for practice. */
export function lessonPathForSkill(skill: SkillPathItem): string | null {
  if (skill.state === "locked" || skill.next_lesson_id === null) return null;
  return `/lesson/${skill.next_lesson_id}`;
}
