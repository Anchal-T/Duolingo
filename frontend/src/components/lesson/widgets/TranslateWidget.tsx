"use client";

import { useMemo, useState } from "react";

import type { TranslateAnswer, TranslateExercise } from "@/lib/types";
import { Button } from "@/components/ui/Button";

interface Props {
  exercise: TranslateExercise;
  disabled: boolean;
  onSubmit: (command: TranslateAnswer) => void;
}

export function TranslateWidget({ exercise, disabled, onSubmit }: Props) {
  // Shuffle once per exercise mount so ordering is stable between re-renders.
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
      <h2 style={{ fontSize: 22 }}>{exercise.prompt}</h2>

      <div
        style={{
          minHeight: 56,
          borderBottom: "2px solid var(--duo-border)",
          display: "flex",
          flexWrap: "wrap",
          gap: "var(--space-2)",
          padding: "var(--space-2) 0",
          margin: "var(--space-5) 0",
        }}
      >
        {selectedTokens.map((token) => (
          <button
            key={token.id}
            type="button"
            disabled={disabled}
            onClick={() => toggle(token.id)}
            style={tokenChipStyle}
          >
            {token.text}
          </button>
        ))}
      </div>

      <div style={{ display: "flex", flexWrap: "wrap", gap: "var(--space-2)", marginBottom: "var(--space-5)" }}>
        {bank.map((token) => {
          const used = selected.includes(token.id);
          return (
            <button
              key={token.id}
              type="button"
              disabled={disabled || used}
              onClick={() => toggle(token.id)}
              style={{ ...tokenChipStyle, opacity: used ? 0.3 : 1 }}
            >
              {token.text}
            </button>
          );
        })}
      </div>

      <Button
        disabled={selected.length === 0 || disabled}
        onClick={() => onSubmit({ type: "translate", exercise_id: exercise.id, token_ids: selected })}
      >
        Check
      </Button>
    </div>
  );
}

const tokenChipStyle: React.CSSProperties = {
  padding: "var(--space-2) var(--space-3)",
  borderRadius: "var(--radius-md)",
  border: "2px solid var(--duo-border)",
  background: "var(--duo-bg)",
  fontWeight: 700,
  fontSize: 15,
  color: "var(--duo-text)",
};

function shuffle<T>(items: T[]): T[] {
  const copy = [...items];
  for (let index = copy.length - 1; index > 0; index -= 1) {
    const swap = Math.floor(Math.random() * (index + 1));
    [copy[index], copy[swap]] = [copy[swap], copy[index]];
  }
  return copy;
}
