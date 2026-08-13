"use client";

import type { ReactNode } from "react";

import { SpeakButton } from "@/components/lesson/SpeakButton";

export function LessonPrompt({
  children,
  speechText,
  speechLocale,
}: {
  children: ReactNode;
  speechText?: string | null;
  speechLocale?: string | null;
}) {
  return (
    <div className="lesson-prompt">
      <div className="lesson-owl" aria-hidden="true">
        🦉
      </div>
      <div className="lesson-bubble">
        <div className="lesson-bubble-row">
          <div>{children}</div>
          {speechText ? <SpeakButton text={speechText} locale={speechLocale} /> : null}
        </div>
      </div>
    </div>
  );
}
