"use client";

import type { ReactNode } from "react";

export function LessonPrompt({ children }: { children: ReactNode }) {
  return (
    <div className="lesson-prompt">
      <div className="lesson-owl" aria-hidden="true">
        🦉
      </div>
      <div className="lesson-bubble">{children}</div>
    </div>
  );
}
