"use client";

import { useMemo, useState } from "react";

import type { MatchPairsAnswer, MatchPairsExercise, PairAnswer } from "@/lib/types";
import { Button } from "@/components/ui/Button";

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
      <h2 style={{ fontSize: 22 }}>{exercise.prompt}</h2>
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "1fr 1fr",
          gap: "var(--space-5)",
          margin: "var(--space-5) 0",
        }}
      >
        <div style={{ display: "flex", flexDirection: "column", gap: "var(--space-3)" }}>
          {exercise.left_items.map((item) => {
            const matched = matches[item.id] !== undefined;
            const selected = selectedLeft === item.id;
            return (
              <button
                key={item.id}
                type="button"
                disabled={disabled || matched}
                onClick={() => pickLeft(item.id)}
                style={{
                  ...pairStyle,
                  border: selected ? "3px solid var(--duo-blue)" : "2px solid var(--duo-border)",
                  opacity: matched ? 0.4 : 1,
                }}
              >
                {item.text}
              </button>
            );
          })}
        </div>
        <div style={{ display: "flex", flexDirection: "column", gap: "var(--space-3)" }}>
          {rightItems.map((item) => {
            const used = Object.values(matches).includes(item.id);
            return (
              <button
                key={item.id}
                type="button"
                disabled={disabled || used}
                onClick={() => pickRight(item.id)}
                style={{ ...pairStyle, opacity: used ? 0.4 : 1 }}
              >
                {item.text}
              </button>
            );
          })}
        </div>
      </div>
      <Button
        disabled={!allMatched || disabled}
        onClick={() =>
          onSubmit({
            type: "match_pairs",
            exercise_id: exercise.id,
            pairs: exercise.left_items.map<PairAnswer>((item) => ({
              left_id: item.id,
              right_id: matches[item.id],
            })),
          })
        }
      >
        {allMatched ? "Check" : `Match ${matchedCount}/${exercise.left_items.length}`}
      </Button>
    </div>
  );
}

const pairStyle: React.CSSProperties = {
  padding: "var(--space-3)",
  borderRadius: "var(--radius-md)",
  background: "var(--duo-bg)",
  fontWeight: 700,
  color: "var(--duo-text)",
  fontSize: 15,
};

function shuffle<T>(items: T[]): T[] {
  const copy = [...items];
  for (let index = copy.length - 1; index > 0; index -= 1) {
    const swap = Math.floor(Math.random() * (index + 1));
    [copy[index], copy[swap]] = [copy[swap], copy[index]];
  }
  return copy;
}
