"use client";

import type { CSSProperties } from "react";

import type { SkillPathItem } from "@/lib/types";
import { StarIcon } from "@/components/ui/icons";

interface PathNodeProps {
  skill: SkillPathItem;
  accent: string;
  bubbleSide?: "left" | "right";
  showStart?: boolean;
  onSelect?: (skill: SkillPathItem) => void;
}

const SIZE = 70;
const ICONS: Record<string, string> = {
  wave: "👋",
  star: "⭐",
  apple: "🍎",
  plane: "✈️",
};

export function PathNode({ skill, accent, bubbleSide = "right", showStart = false, onSelect }: PathNodeProps) {
  const { state, completed_lessons, total_lessons, crown_level } = skill;
  const ringRatio = total_lessons > 0 ? completed_lessons / total_lessons : 0;
  const interactive = state !== "locked" && Boolean(onSelect);
  const showRing = state === "available";

  const ringStyle: CSSProperties = showRing
    ? { background: `conic-gradient(#ffc800 ${ringRatio * 360}deg, #e5e5e5 ${ringRatio * 360}deg)` }
    : {};

  const nodeClass =
    state === "locked" ? "path-node-btn is-locked" : state === "completed" ? "path-node-btn is-completed" : "path-node-btn";

  return (
    <div className="path-node">
      {showStart && <div className={`start-bubble${bubbleSide === "left" ? " is-left" : ""}`}>START</div>}
      <div className={`path-node-ring${showStart ? " is-current" : ""}`} style={{ ...ringStyle, width: SIZE + 16, height: SIZE + 16 }}>
        <button
          type="button"
          className={nodeClass}
          disabled={!interactive}
          onClick={() => interactive && onSelect?.(skill)}
          aria-label={`${skill.title} — ${state}, ${completed_lessons} of ${total_lessons} lessons`}
          style={state === "locked" ? undefined : { ["--node-color" as string]: accent }}
        >
          {state === "locked" ? "🔒" : ICONS[skill.icon] ?? "⭐"}
        </button>
      </div>
      {crown_level > 0 && (
        <span className="path-crown" aria-hidden="true">
          <StarIcon size={22} />
        </span>
      )}
    </div>
  );
}
