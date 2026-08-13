import { describe, expect, it } from "vitest";

import { lessonPathForSkill } from "@/components/path/next-lesson";
import type { SkillPathItem } from "@/lib/types";

function skill(overrides: Partial<SkillPathItem>): SkillPathItem {
  return {
    id: 1,
    slug: "basics",
    title: "Basics",
    icon: "star",
    position: 1,
    state: "available",
    completed_lessons: 1,
    total_lessons: 2,
    crown_level: 1,
    lesson_ids: [10, 11],
    next_lesson_id: 11,
    legendary_completed_lessons: 0,
    legendary_total_lessons: 2,
    next_legendary_lesson_id: null,
    legendary_available: false,
    ...overrides,
  };
}

describe("lessonPathForSkill", () => {
  it("opens the next incomplete lesson", () => {
    expect(lessonPathForSkill(skill({}))).toBe("/lesson/11");
  });

  it("opens the first lesson for practice on a completed skill", () => {
    expect(
      lessonPathForSkill(
        skill({ state: "completed", completed_lessons: 2, next_lesson_id: 10 }),
      ),
    ).toBe("/lesson/10");
  });

  it("does not open locked skills", () => {
    expect(lessonPathForSkill(skill({ state: "locked", next_lesson_id: 20 }))).toBeNull();
  });

  it("opens the next legendary lesson when the skill is complete", () => {
    expect(
      lessonPathForSkill(
        skill({
          state: "completed",
          legendary_available: true,
          next_legendary_lesson_id: 10,
        }),
        "legendary",
      ),
    ).toBe("/lesson/10?mode=legendary");
  });

  it("does not open legendary on an incomplete skill", () => {
    expect(lessonPathForSkill(skill({}), "legendary")).toBeNull();
  });
});
