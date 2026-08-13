import type { AttemptMode, SkillPathItem } from "@/lib/types";

/** Lesson the path should open: next incomplete, or first lesson for practice. */
export function lessonPathForSkill(skill: SkillPathItem, mode: AttemptMode = "standard"): string | null {
  if (skill.state === "locked") return null;
  if (mode === "legendary") {
    if (!skill.legendary_available || skill.next_legendary_lesson_id === null) return null;
    return `/lesson/${skill.next_legendary_lesson_id}?mode=legendary`;
  }
  if (skill.next_lesson_id === null) return null;
  return `/lesson/${skill.next_lesson_id}`;
}
