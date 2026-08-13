"use client";

import { useState } from "react";

import type { FillBlankExercise, TypeAnswerExercise } from "@/lib/types";
import { Button } from "@/components/ui/Button";

interface Props {
  exercise: FillBlankExercise | TypeAnswerExercise;
  disabled: boolean;
  /** Renders the prompt with the input inline (fill-in-the-blank). */
  inline?: boolean;
  onSubmit: (text: string) => void;
}

export function TextInputWidget({ exercise, disabled, inline = false, onSubmit }: Props) {
  const [text, setText] = useState("");

  const input = (
    <input
      value={text}
      onChange={(event) => setText(event.target.value)}
      onKeyDown={(event) => {
        if (event.key === "Enter" && text.trim() && !disabled) onSubmit(text.trim());
      }}
      disabled={disabled}
      autoFocus
      aria-label="Your answer"
      placeholder="Type here…"
      style={{
        flex: 1,
        minWidth: 140,
        padding: "var(--space-3)",
        fontSize: 18,
        fontWeight: 700,
        borderRadius: "var(--radius-md)",
        border: "2px solid var(--duo-border)",
        outline: "none",
        color: "var(--duo-text)",
      }}
    />
  );

  if (inline) {
    const [before, after] = splitOnBlank(exercise.prompt);
    return (
      <div>
        <p style={{ fontSize: 20, lineHeight: 2 }}>
          {before}
          {input}
          {after}
        </p>
        <Button
          disabled={!text.trim() || disabled}
          onClick={() => onSubmit(text.trim())}
          style={{ marginTop: "var(--space-4)" }}
        >
          Check
        </Button>
      </div>
    );
  }

  return (
    <div>
      <h2 style={{ fontSize: 22 }}>{exercise.prompt}</h2>
      <div style={{ display: "flex", gap: "var(--space-3)", margin: "var(--space-5) 0" }}>{input}</div>
      <Button disabled={!text.trim() || disabled} onClick={() => onSubmit(text.trim())}>
        Check
      </Button>
    </div>
  );
}

const BLANK = "___";

function splitOnBlank(prompt: string): [string, string] {
  const index = prompt.indexOf(BLANK);
  if (index === -1) return [prompt, ""];
  return [prompt.slice(0, index), prompt.slice(index + BLANK.length)];
}
