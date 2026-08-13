"use client";

import type { CSSProperties } from "react";

import type { SkillPathItem } from "@/lib/types";
import { StarIcon } from "@/components/ui/icons";

interface PathNodeProps {
  skill: SkillPathItem;
  onSelect?: (skill: SkillPathItem) => void;
}

const SIZE = 72;
const ICONS: Record<string, string> = {
  wave: "👋",
  star: "⭐",
  apple: "🍎",
  plane: "✈️",
};

export function PathNode({ skill, onSelect }: PathNodeProps) {
  const { state, completed_lessons, total_lessons, crown_level } = skill;
  const ringRatio = total_lessons > 0 ? completed_lessons / total_lessons : 0;

  const background =
    state === "locked"
      ? "var(--duo-bg-muted)"
      : state === "completed"
        ? "var(--duo-green)"
        : "var(--duo-blue)";

  const interactive = state !== "locked" && Boolean(onSelect);

  const ringStyle: CSSProperties =
    state === "completed" && ringRatio > 0
      ? {
          background: `conic-gradient(var(--duo-yellow) ${ringRatio * 360}deg, transparent ${ringRatio * 360}deg)`,
        }
      : {};

  return (
    <button
      type="button"
      disabled={!interactive}
      onClick={() => interactive && onSelect?.(skill)}
      aria-label={`${skill.title} — ${state}`}
      style={{
        width: SIZE + 12,
        height: SIZE + 12,
        borderRadius: "50%",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        background: state === "completed" ? "var(--duo-yellow)" : "transparent",
        border: "none",
        padding: 6,
        position: "relative", // anchor for the crown indicator
        cursor: interactive ? "pointer" : "not-allowed",
      }}
    >
      <div
        style={{
          ...ringStyle,
          width: SIZE,
          height: SIZE,
          borderRadius: "50%",
          padding: 5,
          boxSizing: "border-box",
        }}
      >
        <div
          className={state === "available" ? "animate-bounce-in" : undefined}
          style={{
            width: "100%",
            height: "100%",
            borderRadius: "50%",
            background,
            border: state === "locked" ? "2px solid var(--duo-border)" : "none",
            color: state === "locked" ? "var(--duo-text-light)" : "#fff",
            fontSize: 30,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
          }}
        >
          {state === "locked" ? "🔒" : ICONS[skill.icon] ?? "⭐"}
        </div>
      </div>
      {crown_level > 0 && (
        <span
          aria-hidden="true"
          style={{
            position: "absolute",
            left: "50%",
            bottom: -8,
            transform: "translateX(-50%)",
            color: "var(--duo-yellow)",
          }}
        >
          <StarIcon size={22} />
        </span>
      )}
    </button>
  );
}
