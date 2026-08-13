"use client";

import { useCallback, useEffect, useReducer, useRef } from "react";

import { completeAttempt, startAttempt, submitAnswer } from "@/lib/api";
import type { AnswerCommand } from "@/lib/types";
import { initialLessonState, lessonReducer } from "@/features/lesson/lesson-reducer";
import { useToast } from "@/components/ui/Toast";

/**
 * Owns the lesson state machine and all network calls. React Strict Mode
 * remounts the effect; we reuse the in-flight start promise so only one POST
 * runs.
 */
export function useLesson(lessonId: number, heartsMax = 5) {
  const [state, dispatch] = useReducer(lessonReducer, initialLessonState);
  const inflightRef = useRef<{ lessonId: number; promise: ReturnType<typeof startAttempt> } | null>(
    null,
  );
  const { showToast } = useToast();

  useEffect(() => {
    let cancelled = false;
    dispatch({ type: "LOAD_START" });

    const inflight =
      inflightRef.current?.lessonId === lessonId
        ? inflightRef.current
        : { lessonId, promise: startAttempt(lessonId) };
    inflightRef.current = inflight;

    inflight.promise
      .then((payload) => {
        if (!cancelled) dispatch({ type: "LOADED", payload, heartsMax });
      })
      .catch((error: Error) => {
        if (inflightRef.current?.lessonId === lessonId) {
          inflightRef.current = null;
        }
        if (!cancelled) dispatch({ type: "LOAD_FAILED", error: error.message });
      });
    return () => {
      cancelled = true;
    };
  }, [lessonId, heartsMax]);

  const handleAnswer = useCallback(
    async (command: AnswerCommand) => {
      if (state.attemptId === null || state.submitting) return;
      dispatch({ type: "SUBMIT" });
      try {
        const result = await submitAnswer(state.attemptId, command);
        dispatch({ type: "ANSWER_RECEIVED", payload: result });
        if (!result.is_correct && result.status !== "failed") {
          showToast("You lost a heart", "danger");
        }
      } catch (error) {
        dispatch({ type: "FAILED", error: (error as Error).message });
      }
    },
    [state.attemptId, state.submitting, showToast],
  );

  const handleAdvance = useCallback(() => dispatch({ type: "ADVANCE" }), []);

  const handleComplete = useCallback(async () => {
    if (state.attemptId === null) return;
    try {
      const result = await completeAttempt(state.attemptId);
      dispatch({ type: "COMPLETED", payload: result });
      showToast(`+${result.xp_awarded} XP · ${result.current_streak} day streak`);
    } catch (error) {
      dispatch({ type: "FAILED", error: (error as Error).message });
    }
  }, [state.attemptId, showToast]);

  const restart = useCallback(() => dispatch({ type: "RESTART" }), []);

  return { state, handleAnswer, handleAdvance, handleComplete, restart };
}
