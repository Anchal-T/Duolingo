"use client";

import { useCallback, useEffect, useReducer, useState } from "react";

import { completeAttempt, startAttempt, submitAnswer } from "@/lib/api";
import { stopSpeech } from "@/lib/speech";
import { remainingSeconds } from "@/lib/time";
import type { AnswerCommand, AttemptMode } from "@/lib/types";
import { initialLessonState, lessonReducer } from "@/features/lesson/lesson-reducer";
import { useToast } from "@/components/ui/Toast";

/** Survives Strict Mode remounts; a ref on the hook instance does not. */
const startPromises = new Map<string, ReturnType<typeof startAttempt>>();

function startOnce(lessonId: number, mode: AttemptMode) {
  const key = `${lessonId}:${mode}`;
  const existing = startPromises.get(key);
  if (existing) return existing;
  const promise = startAttempt(lessonId, mode).finally(() => {
    startPromises.delete(key);
  });
  startPromises.set(key, promise);
  return promise;
}

/**
 * Owns the lesson state machine and all network calls. React Strict Mode
 * remounts the effect; we reuse the in-flight start promise so only one POST
 * runs. Countdown is derived from `deadline_at` rather than reducer ticks.
 */
export function useLesson(lessonId: number, mode: AttemptMode = "standard", heartsMax = 5) {
  const [state, dispatch] = useReducer(lessonReducer, initialLessonState);
  const { showToast } = useToast();
  const [nowMs, setNowMs] = useState(() => Date.now());

  useEffect(() => {
    let cancelled = false;
    dispatch({ type: "LOAD_START" });

    startOnce(lessonId, mode)
      .then((payload) => {
        if (!cancelled) dispatch({ type: "LOADED", payload, heartsMax });
      })
      .catch((error: Error) => {
        if (!cancelled) dispatch({ type: "LOAD_FAILED", error: error.message });
      });
    return () => {
      cancelled = true;
    };
  }, [lessonId, mode, heartsMax]);

  const timed =
    state.mode === "legendary" &&
    Boolean(state.deadlineAt) &&
    state.phase !== "completed" &&
    state.phase !== "failed" &&
    state.phase !== "loading";

  useEffect(() => {
    if (!timed) return;
    const id = window.setInterval(() => setNowMs(Date.now()), 250);
    return () => window.clearInterval(id);
  }, [timed]);

  const remaining = remainingSeconds(state.deadlineAt, nowMs);

  useEffect(() => {
    if (timed && remaining === 0) dispatch({ type: "TIME_EXPIRED" });
  }, [timed, remaining]);

  // Stop audio when the learner moves to a new exercise — not on every phase
  // flip, so feedback does not race a just-started utterance.
  useEffect(() => {
    stopSpeech();
  }, [state.currentIndex]);

  const handleAnswer = useCallback(
    async (command: AnswerCommand) => {
      if (state.attemptId === null || state.submitting) return;
      dispatch({ type: "SUBMIT" });
      try {
        const result = await submitAnswer(state.attemptId, command);
        dispatch({ type: "ANSWER_RECEIVED", payload: result });
        if (!result.is_correct && result.status !== "failed" && state.mode !== "legendary") {
          showToast("You lost a heart", "danger");
        }
      } catch (error) {
        dispatch({ type: "FAILED", error: (error as Error).message });
      }
    },
    [state.attemptId, state.submitting, state.mode, showToast],
  );

  const handleAdvance = useCallback(() => dispatch({ type: "ADVANCE" }), []);

  const handleComplete = useCallback(async () => {
    if (state.attemptId === null) return;
    try {
      const result = await completeAttempt(state.attemptId);
      dispatch({ type: "COMPLETED", payload: result });
      showToast(`+${result.xp_awarded} XP · ${result.current_streak} day streak`);
      for (const badge of result.new_achievements) {
        showToast(`Badge unlocked: ${badge.title}`);
      }
    } catch (error) {
      dispatch({ type: "FAILED", error: (error as Error).message });
    }
  }, [state.attemptId, showToast]);

  const restart = useCallback(() => dispatch({ type: "RESTART" }), []);

  return { state, remaining, handleAnswer, handleAdvance, handleComplete, restart };
}
