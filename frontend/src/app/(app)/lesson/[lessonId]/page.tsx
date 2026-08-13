"use client";

import Link from "next/link";
import { useParams } from "next/navigation";

import { refillHearts } from "@/lib/api";
import { ExerciseRenderer } from "@/components/lesson/ExerciseRenderer";
import { FeedbackBar } from "@/components/lesson/FeedbackBar";
import { Button } from "@/components/ui/Button";
import { Modal } from "@/components/ui/Modal";
import { ProgressBar } from "@/components/ui/ProgressBar";
import { HeartIcon } from "@/components/ui/icons";
import { useLesson } from "@/features/lesson/useLesson";

export default function LessonPage() {
  const { lessonId } = useParams<{ lessonId: string }>();
  const { state, handleAnswer, handleAdvance, handleComplete } = useLesson(Number(lessonId));

  // Out-of-hearts: mock a practice session to refill, then start fresh.
  const handlePracticeRefill = async () => {
    await refillHearts();
    window.location.reload();
  };

  if (state.phase === "loading") {
    return (
      <main style={{ padding: "var(--space-7)", textAlign: "center" }} aria-busy="true">
        Loading lesson…
      </main>
    );
  }

  if (state.phase === "failed" && !state.result && !state.completion) {
    // Failed to load or a terminal error before scoring anything.
    return (
      <main style={{ padding: "var(--space-7)", textAlign: "center" }}>
        <h2>Something went wrong</h2>
        <p>{state.error}</p>
        <Link href="/learn">
          <Button variant="secondary">Back to path</Button>
        </Link>
      </main>
    );
  }

  const exercise = state.exercises[state.currentIndex];
  const progress = state.total > 0 ? state.answered / state.total : 0;

  return (
    <main style={{ maxWidth: 640, margin: "0 auto", padding: "var(--space-5)" }}>
      {/* Header: progress + hearts */}
      <div style={{ display: "flex", alignItems: "center", gap: "var(--space-4)", marginBottom: "var(--space-6)" }}>
        <Link href="/learn" aria-label="Quit lesson" style={{ fontSize: 20, color: "var(--duo-text-light)" }}>
          ✕
        </Link>
        <div style={{ flex: 1 }}>
          <ProgressBar value={progress} />
        </div>
        <span aria-label={`${state.hearts} hearts`} style={{ display: "inline-flex", alignItems: "center", gap: 4 }}>
          <HeartIcon color={state.hearts > 0 ? "var(--duo-red)" : "var(--duo-text-light)"} filled={state.hearts > 0} />
          <b>{state.hearts}</b>
        </span>
      </div>

      {/* Exercise / feedback area */}
      <div key={exercise?.id} className="animate-slide-up">
        {state.phase === "answering" && exercise && (
          <ExerciseRenderer
            exercise={exercise}
            disabled={state.submitting}
            onSubmit={handleAnswer}
          />
        )}

        {/* Edge case: all exercises answered but completion not yet confirmed
            (e.g. a refresh after the final answer). Offer the completion call. */}
        {state.phase === "answering" &&
          !exercise &&
          state.answered >= state.total &&
          state.attemptId !== null && (
            <div style={{ textAlign: "center", paddingTop: "var(--space-6)" }}>
              <h2>All exercises answered</h2>
              <Button onClick={() => void handleComplete()} disabled={state.submitting}>
                Complete lesson
              </Button>
            </div>
          )}

        {state.phase === "feedback" && state.result && (
          <>
            <FeedbackBar result={state.result} />
            <div style={{ display: "flex", justifyContent: "flex-end", marginTop: "var(--space-5)" }}>
              <Button
                onClick={() =>
                  state.result?.ready_to_complete ? void handleComplete() : handleAdvance()
                }
              >
                Continue
              </Button>
            </div>
          </>
        )}
      </div>

      {/* Lesson complete modal */}
      <Modal open={state.phase === "completed"}>
        {state.completion && (
          <div style={{ textAlign: "center" }}>
            <div style={{ fontSize: 56 }}>🎉</div>
            <h2>Lesson complete!</h2>
            <p style={{ fontSize: 20 }}>
              <b>+{state.completion.xp_awarded} XP</b>
            </p>
            <p>
              Score {state.completion.score}/{state.total} · Streak {state.completion.current_streak} 🔥
            </p>
            <Link href="/learn" style={{ display: "block", marginTop: "var(--space-5)" }}>
              <Button>Continue</Button>
            </Link>
          </div>
        )}
      </Modal>

      {/* Out of hearts modal */}
      <Modal open={state.phase === "failed" && Boolean(state.result)}>
        <div style={{ textAlign: "center" }}>
          <div style={{ fontSize: 56 }}>💔</div>
          <h2>You ran out of hearts</h2>
          <p>Hearts regenerate over time, or practice to refill instantly.</p>
          <div style={{ display: "flex", gap: "var(--space-3)", justifyContent: "center", marginTop: "var(--space-5)" }}>
            <Link href="/learn">
              <Button variant="secondary">Back to path</Button>
            </Link>
            <Button onClick={handlePracticeRefill}>Practice to refill ❤️</Button>
          </div>
        </div>
      </Modal>
    </main>
  );
}
