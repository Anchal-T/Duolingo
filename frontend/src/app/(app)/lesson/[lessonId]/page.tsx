"use client";

import Link from "next/link";
import { useParams } from "next/navigation";

import { refillHearts } from "@/lib/api";
import { ExerciseRenderer } from "@/components/lesson/ExerciseRenderer";
import { FeedbackBar } from "@/components/lesson/FeedbackBar";
import { LessonFooter } from "@/components/lesson/LessonFooter";
import { Button } from "@/components/ui/Button";
import { Modal } from "@/components/ui/Modal";
import { ProgressBar } from "@/components/ui/ProgressBar";
import { HeartIcon } from "@/components/ui/icons";
import { useLesson } from "@/features/lesson/useLesson";

export default function LessonPage() {
  const { lessonId } = useParams<{ lessonId: string }>();
  const { state, handleAnswer, handleAdvance, handleComplete } = useLesson(Number(lessonId));

  const handlePracticeRefill = async () => {
    await refillHearts();
    window.location.reload();
  };

  if (state.phase === "loading") {
    return (
      <div className="lesson-screen" aria-busy="true">
        <p className="lesson-loading">Loading lesson…</p>
      </div>
    );
  }

  if (state.phase === "failed" && !state.result && !state.completion) {
    return (
      <div className="lesson-screen lesson-centered">
        <h2>Something went wrong</h2>
        <p>{state.error}</p>
        <Link href="/learn">
          <Button variant="secondary">Back to path</Button>
        </Link>
      </div>
    );
  }

  if (state.phase === "completed" && state.completion) {
    return (
      <div className="lesson-complete">
        <div className="lesson-complete-body animate-bounce-in">
          <div className="lesson-complete-owl" aria-hidden="true">
            🎉
          </div>
          <h1>Lesson complete!</h1>
          <div className="complete-stats">
            <div className="complete-stat is-xp">
              <small>Total XP</small>
              <b>+{state.completion.xp_awarded}</b>
            </div>
            <div className="complete-stat is-streak">
              <small>Streak</small>
              <b>{state.completion.current_streak} 🔥</b>
            </div>
            <div className="complete-stat is-score">
              <small>Score</small>
              <b>
                {state.completion.score}/{state.total}
              </b>
            </div>
          </div>
        </div>
        <div className="lesson-footer">
          <div className="lesson-footer-inner">
            <Link href="/learn" className="btn btn-primary lesson-check">
              Continue
            </Link>
          </div>
        </div>
      </div>
    );
  }

  const exercise = state.exercises[state.currentIndex];
  const progress = state.total > 0 ? state.answered / state.total : 0;

  return (
    <div className="lesson-screen">
      <div className="lesson-top">
        <Link href="/learn" aria-label="Quit lesson" className="lesson-quit">
          ✕
        </Link>
        <div className="lesson-progress">
          <ProgressBar value={progress} height={16} />
        </div>
        <span aria-label={`${state.hearts} hearts`} className="stat-chip" style={{ color: "var(--duo-red)" }}>
          <HeartIcon color={state.hearts > 0 ? "var(--duo-red)" : "var(--duo-text-light)"} filled={state.hearts > 0} />
          <b>{state.hearts}</b>
        </span>
      </div>

      <div className="lesson-body">
        <div key={exercise?.id} className="animate-slide-up">
          {state.phase === "answering" && exercise && (
            <ExerciseRenderer exercise={exercise} disabled={state.submitting} onSubmit={handleAnswer} />
          )}

          {state.phase === "answering" && !exercise && state.answered >= state.total && state.attemptId !== null && (
            <div className="lesson-centered">
              <h2>All exercises answered</h2>
              <LessonFooter disabled={state.submitting} label="Continue" onCheck={() => void handleComplete()} />
            </div>
          )}
        </div>
      </div>

      {state.phase === "feedback" && state.result && (
        <FeedbackBar
          result={state.result}
          onContinue={() => (state.result?.ready_to_complete ? void handleComplete() : handleAdvance())}
        />
      )}

      <Modal open={state.phase === "failed" && Boolean(state.result)}>
        <div className="hearts-empty">
          <div className="hearts-empty-icon" aria-hidden="true">
            💔
          </div>
          <h2>You ran out of hearts</h2>
          <p>Hearts regenerate over time, or practice to refill instantly.</p>
          <div className="hearts-empty-actions">
            <Link href="/learn">
              <Button variant="secondary">Back to path</Button>
            </Link>
            <Button onClick={handlePracticeRefill}>Practice to refill</Button>
          </div>
        </div>
      </Modal>
    </div>
  );
}
