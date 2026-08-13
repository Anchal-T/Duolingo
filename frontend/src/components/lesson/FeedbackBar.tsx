"use client";

import type { AnswerResult } from "@/lib/types";
import { Button } from "@/components/ui/Button";

interface FeedbackBarProps {
  result: AnswerResult;
  onContinue: () => void;
}

export function FeedbackBar({ result, onContinue }: FeedbackBarProps) {
  const correct = result.is_correct;
  return (
    <div
      role="status"
      className={`feedback-dock animate-slide-up ${correct ? "is-correct" : "is-wrong"}`}
    >
      <div className="feedback-inner">
        <div className="feedback-copy">
          <h3>{correct ? "Nice!" : "Correct solution:"}</h3>
          {!correct && result.correct_answer && <p>{result.correct_answer}</p>}
          {result.explanation && <p>{result.explanation}</p>}
        </div>
        <Button variant={correct ? "correct" : "wrong"} className="lesson-check" onClick={onContinue}>
          Continue
        </Button>
      </div>
    </div>
  );
}
