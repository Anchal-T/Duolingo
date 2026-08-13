"use client";

import type { UnitPathItem, SkillPathItem } from "@/lib/types";
import { PathNode } from "@/components/path/PathNode";

interface PathViewProps {
  units: UnitPathItem[];
  onSkillSelect?: (skill: SkillPathItem) => void;
}

const UNIT_COLORS = ["#58cc02", "#ce82ff", "#1cb0f6", "#ff9600"];
const OFFSETS = [0, 48, 80, 48, 0, -48, -80, -48];

export function PathView({ units, onSkillSelect }: PathViewProps) {
  const startSkillId = units.flatMap((unit) => unit.skills).find((skill) => skill.state === "available")?.id;
  let nodeIndex = 0;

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
                      onSelect={onSkillSelect}
                    />
                    <div className="path-label">
                      <div className="path-title">{skill.title}</div>
                      <div className="path-meta">
                        {skill.state === "locked" ? "Locked" : `${skill.completed_lessons}/${skill.total_lessons}`}
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </section>
        );
      })}
    </div>
  );
}
