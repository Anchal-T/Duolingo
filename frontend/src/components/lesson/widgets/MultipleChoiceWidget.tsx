"use client";

import { useState } from "react";

import type { MultipleChoiceAnswer, MultipleChoiceExercise } from "@/lib/types";
import { Button } from "@/components/ui/Button";

interface Props {
  exercise: MultipleChoiceExercise;
  disabled: boolean;
  onSubmit: (command: MultipleChoiceAnswer) => void;
}

export function MultipleChoiceWidget({ exercise, disabled, onSubmit }: Props) {
  const [selected, setSelected] = useState<number | null>(null);

  return (
    <div>
      <h2 style={{ fontSize: 22 }}>{exercise.prompt}</h2>
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(140px, 1fr))",
          gap: "var(--space-3)",
          margin: "var(--space-5) 0",
        }}
      >
        {exercise.options.map((option) => {
          const isSelected = selected === option.id;
          return (
            <button
              key={option.id}
              type="button"
              disabled={disabled}
              onClick={() => setSelected(option.id)}
              aria-pressed={isSelected}
              style={{
                padding: "var(--space-4)",
                borderRadius: "var(--radius-md)",
                border: isSelected ? "3px solid var(--duo-blue)" : "2px solid var(--duo-border)",
                background: isSelected ? "#e7f6ff" : "var(--duo-bg)",
                fontWeight: 700,
                color: "var(--duo-text)",
                fontSize: 16,
              }}
            >
              {option.text}
            </button>
          );
        })}
      </div>
      <Button
        disabled={selected === null || disabled}
        onClick={() => selected !== null && onSubmit({ type: "multiple_choice", exercise_id: exercise.id, option_id: selected })}
      >
        Check
      </Button>
    </div>
  );
}
