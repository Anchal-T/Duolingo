"use client";

import type { UnitPathItem, SkillPathItem } from "@/lib/types";
import { PathNode } from "@/components/path/PathNode";

interface PathViewProps {
  units: UnitPathItem[];
  onSkillSelect?: (skill: SkillPathItem) => void;
}

/** Vertical path with alternating left/right nodes, Duolingo-style. */
export function PathView({ units, onSkillSelect }: PathViewProps) {
  let nodeIndex = 0;
  return (
    <div style={{ maxWidth: 320, margin: "0 auto", padding: "var(--space-5) 0" }}>
      {units.map((unit) => (
        <section key={unit.id} aria-label={unit.title}>
          <h2 style={{ textAlign: "center", margin: "var(--space-6) 0 var(--space-3)" }}>
            {unit.title}
          </h2>
          {unit.description && (
            <p style={{ textAlign: "center", color: "var(--duo-text-light)", marginTop: -8 }}>
              {unit.description}
            </p>
          )}
          <div
            style={{
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              gap: "var(--space-5)",
              marginTop: "var(--space-5)",
            }}
          >
            {unit.skills.map((skill) => {
              const offset = nodeIndex % 2 === 0 ? "translateX(-70px)" : "translateX(70px)";
              nodeIndex += 1;
              return (
                <div
                  key={skill.id}
                  style={{ transform: offset, position: "relative" }}
                >
                  <PathNode skill={skill} onSelect={onSkillSelect} />
                </div>
              );
            })}
          </div>
        </section>
      ))}
    </div>
  );
}
