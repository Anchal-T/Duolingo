"use client";

import { useMemo, useState } from "react";

import type { TranslateAnswer, TranslateExercise } from "@/lib/types";
import { LessonFooter } from "@/components/lesson/LessonFooter";
import { LessonPrompt } from "@/components/lesson/LessonPrompt";

interface Props {
  exercise: TranslateExercise;
  disabled: boolean;
  onSubmit: (command: TranslateAnswer) => void;
}

export function TranslateWidget({ exercise, disabled, onSubmit }: Props) {
  const bank = useMemo(() => shuffle(exercise.word_bank), [exercise]);
  const [selected, setSelected] = useState<number[]>([]);

  const selectedTokens = selected
    .map((id) => bank.find((token) => token.id === id))
    .filter((token) => token !== undefined);

  const toggle = (id: number) =>
    setSelected((current) =>
      current.includes(id) ? current.filter((tokenId) => tokenId !== id) : [...current, id],
    );

  return (
    <div>
      <LessonPrompt
        speechText={exercise.speech_text ?? exercise.prompt}
        speechLocale={exercise.speech_locale}
      >
        {exercise.prompt}
      </LessonPrompt>
      <div className="answer-slot">
        {selectedTokens.map((token) => (
          <button key={token.id} type="button" className="chip" disabled={disabled} onClick={() => toggle(token.id)}>
            {token.text}
          </button>
        ))}
      </div>
      <div className="chip-bank">
        {bank.map((token) => {
          const used = selected.includes(token.id);
          return (
            <button
              key={token.id}
              type="button"
              className={`chip${used ? " is-used" : ""}`}
              disabled={disabled || used}
              onClick={() => toggle(token.id)}
            >
              {token.text}
            </button>
          );
        })}
      </div>
      <LessonFooter
        disabled={selected.length === 0 || disabled}
        onCheck={() => onSubmit({ type: "translate", exercise_id: exercise.id, token_ids: selected })}
      />
    </div>
  );
}

function shuffle<T>(items: T[]): T[] {
  const copy = [...items];
  for (let index = copy.length - 1; index > 0; index -= 1) {
    const swap = Math.floor(Math.random() * (index + 1));
    [copy[index], copy[swap]] = [copy[swap], copy[index]];
  }
  return copy;
}
