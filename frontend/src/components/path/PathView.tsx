"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";

import type { SkillPathItem, UnitPathItem } from "@/lib/types";
import { PathNode } from "@/components/path/PathNode";
import { lessonPathForSkill } from "@/components/path/next-lesson";
import { Button } from "@/components/ui/Button";
import { Modal } from "@/components/ui/Modal";

interface PathViewProps {
  units: UnitPathItem[];
}

const UNIT_COLORS = ["#58cc02", "#ce82ff", "#1cb0f6", "#ff9600"];
const OFFSETS = [0, 48, 80, 48, 0, -48, -80, -48];

export function PathView({ units }: PathViewProps) {
  const router = useRouter();
  const [selected, setSelected] = useState<SkillPathItem | null>(null);
  const startSkillId = units.flatMap((unit) => unit.skills).find((skill) => skill.state === "available")?.id;
  let nodeIndex = 0;

  const open = (href: string | null) => {
    if (!href) return;
    setSelected(null);
    router.push(href);
  };

  return (
    <div className="path-wrap">
      {units.map((unit, unitIndex) => {
        const accent = UNIT_COLORS[unitIndex % UNIT_COLORS.length];
        return (
          <section key={unit.id} aria-label={unit.title}>
            <div className="unit-banner" style={{ background: accent }}>
              <div>
                <div className="unit-kicker">
                  SECTION {unit.position}, UNIT {unit.position}
                </div>
                <h2>{unit.title}</h2>
              </div>
              <span className="guidebook-btn" aria-hidden="true">
                📖
              </span>
            </div>
            <div className="path-column">
              {unit.skills.map((skill) => {
                const offset = OFFSETS[nodeIndex % OFFSETS.length];
                const showStart = skill.id === startSkillId;
                nodeIndex += 1;
                return (
                  <div
                    key={skill.id}
                    className="path-stop"
                    style={{ transform: `translateX(${offset}px)` }}
                  >
                    <PathNode
                      skill={skill}
                      accent={accent}
                      bubbleSide={offset > 0 ? "left" : "right"}
                      showStart={showStart}
                      onSelect={setSelected}
                    />
                    <div className="path-label">
                      <div className="path-title">{skill.title}</div>
                      <div className="path-meta">
                        {skill.state === "locked"
                          ? "Locked"
                          : skill.state === "completed"
                            ? `Legendary ${skill.legendary_completed_lessons}/${skill.legendary_total_lessons}`
                            : `${skill.completed_lessons}/${skill.total_lessons}`}
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </section>
        );
      })}

      <Modal open={selected !== null} onClose={() => setSelected(null)}>
        {selected && (
          <div className="skill-sheet">
            <h2>{selected.title}</h2>
            <p className="skill-sheet-copy">
              {selected.state === "completed"
                ? "Practice for review, or take the 90-second Legendary challenge."
                : `${selected.completed_lessons} of ${selected.total_lessons} lessons complete`}
            </p>
            <div className="skill-sheet-actions">
              {selected.state === "available" && (
                <Button onClick={() => open(lessonPathForSkill(selected))}>
                  {selected.completed_lessons > 0 ? "Continue" : "Start"}
                </Button>
              )}
              {selected.state === "completed" && (
                <Button variant="secondary" onClick={() => open(lessonPathForSkill(selected))}>
                  Practice
                </Button>
              )}
              {selected.legendary_available && (
                <Button variant="legendary" onClick={() => open(lessonPathForSkill(selected, "legendary"))}>
                  Legendary · 90s
                </Button>
              )}
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
}
