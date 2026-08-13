"use client";

import { useEffect, useState } from "react";

import type { MultipleChoiceAnswer, MultipleChoiceExercise } from "@/lib/types";
import { LessonFooter } from "@/components/lesson/LessonFooter";
import { LessonPrompt } from "@/components/lesson/LessonPrompt";

interface Props {
  exercise: MultipleChoiceExercise;
  disabled: boolean;
  onSubmit: (command: MultipleChoiceAnswer) => void;
}

export function MultipleChoiceWidget({ exercise, disabled, onSubmit }: Props) {
  const [selected, setSelected] = useState<number | null>(null);

  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      if (disabled) return;
      const index = Number(event.key) - 1;
      const option = exercise.options[index];
      if (option) setSelected(option.id);
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [disabled, exercise.options]);

  return (
    <div>
      <LessonPrompt
        speechText={exercise.speech_text ?? exercise.prompt}
        speechLocale={exercise.speech_locale}
      >
        {exercise.prompt}
      </LessonPrompt>
      <div className="choice-grid">
        {exercise.options.map((option, index) => {
          const isSelected = selected === option.id;
          return (
            <button
              key={option.id}
              type="button"
              className={`tile${isSelected ? " tile-selected" : ""}`}
              disabled={disabled}
              onClick={() => setSelected(option.id)}
              aria-pressed={isSelected}
            >
              <span className="option-key">{index + 1}</span>
              <span>{option.text}</span>
            </button>
          );
        })}
      </div>
      <LessonFooter
        disabled={selected === null || disabled}
        onCheck={() =>
          selected !== null &&
          onSubmit({ type: "multiple_choice", exercise_id: exercise.id, option_id: selected })
        }
      />
    </div>
  );
}
