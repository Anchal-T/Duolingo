"use client";

import { useMemo, useState } from "react";

import type { MatchPairsAnswer, MatchPairsExercise, PairAnswer } from "@/lib/types";
import { LessonFooter } from "@/components/lesson/LessonFooter";
import { LessonPrompt } from "@/components/lesson/LessonPrompt";

interface Props {
  exercise: MatchPairsExercise;
  disabled: boolean;
  onSubmit: (command: MatchPairsAnswer) => void;
}

export function MatchPairsWidget({ exercise, disabled, onSubmit }: Props) {
  const rightItems = useMemo(() => shuffle(exercise.right_items), [exercise]);
  const [matches, setMatches] = useState<Record<number, number>>({});
  const [selectedLeft, setSelectedLeft] = useState<number | null>(null);

  const matchedCount = Object.keys(matches).length;
  const allMatched = matchedCount === exercise.left_items.length;

  const pickLeft = (leftId: number) => {
    if (matches[leftId] !== undefined) return;
    setSelectedLeft((current) => (current === leftId ? null : leftId));
  };

  const pickRight = (rightId: number) => {
    if (selectedLeft === null) return;
    if (Object.values(matches).includes(rightId)) return;
    setMatches((current) => ({ ...current, [selectedLeft]: rightId }));
    setSelectedLeft(null);
  };

  return (
    <div>
      <LessonPrompt
        speechText={exercise.speech_text ?? exercise.prompt}
        speechLocale={exercise.speech_locale}
      >
        {exercise.prompt}
      </LessonPrompt>
      <div className="match-grid">
        <div className="match-col">
          {exercise.left_items.map((item) => {
            const matched = matches[item.id] !== undefined;
            const selected = selectedLeft === item.id;
            return (
              <button
                key={item.id}
                type="button"
                className={`tile${selected ? " tile-selected" : ""}${matched ? " is-used" : ""}`}
                disabled={disabled || matched}
                onClick={() => pickLeft(item.id)}
              >
                {item.text}
              </button>
            );
          })}
        </div>
        <div className="match-col">
          {rightItems.map((item) => {
            const used = Object.values(matches).includes(item.id);
            return (
              <button
                key={item.id}
                type="button"
                className={`tile${used ? " is-used" : ""}`}
                disabled={disabled || used}
                onClick={() => pickRight(item.id)}
              >
                {item.text}
              </button>
            );
          })}
        </div>
      </div>
      <LessonFooter
        disabled={!allMatched || disabled}
        label={allMatched ? "Check" : `Match ${matchedCount}/${exercise.left_items.length}`}
        onCheck={() =>
          onSubmit({
            type: "match_pairs",
            exercise_id: exercise.id,
            pairs: exercise.left_items.map<PairAnswer>((item) => ({
              left_id: item.id,
              right_id: matches[item.id],
            })),
          })
        }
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
