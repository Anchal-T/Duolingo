"use client";

import type { AnswerResult } from "@/lib/types";

interface FeedbackBarProps {
  result: AnswerResult;
}

export function FeedbackBar({ result }: FeedbackBarProps) {
  const correct = result.is_correct;
  return (
    <div
      role="status"
      className="animate-slide-up"
      style={{
        background: correct ? "var(--duo-green)" : "var(--duo-red)",
        color: "#fff",
        padding: "var(--space-4) var(--space-5)",
        borderRadius: "var(--radius-md)",
      }}
    >
      <div style={{ display: "flex", alignItems: "center", gap: "var(--space-2)", fontWeight: 900 }}>
        <span style={{ fontSize: 22 }}>{correct ? "✓" : "✗"}</span>
        <span>{correct ? "Correct!" : "Incorrect"}</span>
      </div>
      {!correct && result.correct_answer && (
        <p style={{ margin: "var(--space-2) 0 0" }}>
          Correct answer: <b>{result.correct_answer}</b>
        </p>
      )}
      {result.explanation && <p style={{ margin: "var(--space-2) 0 0", opacity: 0.9 }}>{result.explanation}</p>}
    </div>
  );
}
