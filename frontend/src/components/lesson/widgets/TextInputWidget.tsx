"use client";

import { useState } from "react";

import type { FillBlankExercise, TypeAnswerExercise } from "@/lib/types";
import { LessonFooter } from "@/components/lesson/LessonFooter";
import { LessonPrompt } from "@/components/lesson/LessonPrompt";

interface Props {
  exercise: FillBlankExercise | TypeAnswerExercise;
  disabled: boolean;
  inline?: boolean;
  onSubmit: (text: string) => void;
}

export function TextInputWidget({ exercise, disabled, inline = false, onSubmit }: Props) {
  const [text, setText] = useState("");
  const ready = Boolean(text.trim()) && !disabled;

  const input = (
    <input
      value={text}
      onChange={(event) => setText(event.target.value)}
      onKeyDown={(event) => {
        if (event.key === "Enter" && ready) onSubmit(text.trim());
      }}
      disabled={disabled}
      autoFocus
      aria-label="Your answer"
      placeholder="Type here…"
      className="answer-input"
    />
  );

  const footer = <LessonFooter disabled={!ready} onCheck={() => onSubmit(text.trim())} />;

  if (inline) {
    const [before, after] = splitOnBlank(exercise.prompt);
    return (
      <div>
        <LessonPrompt
          speechText={exercise.speech_text ?? exercise.prompt}
          speechLocale={exercise.speech_locale}
        >
          <span className="blank-prompt">
            {before}
            {input}
            {after}
          </span>
        </LessonPrompt>
        {footer}
      </div>
    );
  }

  return (
    <div>
      <LessonPrompt
        speechText={exercise.speech_text ?? exercise.prompt}
        speechLocale={exercise.speech_locale}
      >
        {exercise.prompt}
      </LessonPrompt>
      {input}
      {footer}
    </div>
  );
}

const BLANK = "___";

function splitOnBlank(prompt: string): [string, string] {
  const index = prompt.indexOf(BLANK);
  if (index === -1) return [prompt, ""];
  return [prompt.slice(0, index), prompt.slice(index + BLANK.length)];
}
