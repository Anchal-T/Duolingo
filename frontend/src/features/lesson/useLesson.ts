"use client";

import { useCallback, useEffect, useReducer, useRef } from "react";

import { completeAttempt, startAttempt, submitAnswer } from "@/lib/api";
import type { AnswerCommand } from "@/lib/types";
import { initialLessonState, lessonReducer } from "@/features/lesson/lesson-reducer";

/**
 * Owns the lesson state machine and all network calls. A stable request id is
 * reused across StrictMode double-effects so start stays idempotent.
 */
export function useLesson(lessonId: number, heartsMax = 5) {
  const [state, dispatch] = useReducer(lessonReducer, initialLessonState);
  const requestIdRef = useRef<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    dispatch({ type: "LOAD_START" });
    const requestId = requestIdRef.current ?? crypto.randomUUID();
    requestIdRef.current = requestId;

    startAttempt(lessonId, requestId)
      .then((payload) => {
        if (!cancelled) dispatch({ type: "LOADED", payload, heartsMax });
      })
      .catch((error: Error) => {
        if (!cancelled) dispatch({ type: "LOAD_FAILED", error: error.message });
      });
    return () => {
      cancelled = true;
    };
  }, [lessonId, heartsMax]);

  const handleAnswer = useCallback(
    async (command: AnswerCommand) => {
      if (state.attemptId === null) return;
      dispatch({ type: "SUBMIT" });
      try {
        const result = await submitAnswer(state.attemptId, command);
        dispatch({ type: "ANSWER_RECEIVED", payload: result });
      } catch (error) {
        dispatch({ type: "FAILED", error: (error as Error).message });
      }
    },
    [state.attemptId],
  );

  const handleAdvance = useCallback(() => dispatch({ type: "ADVANCE" }), []);

  const handleComplete = useCallback(async () => {
    if (state.attemptId === null) return;
    try {
      const result = await completeAttempt(state.attemptId);
      dispatch({ type: "COMPLETED", payload: result });
    } catch (error) {
      dispatch({ type: "FAILED", error: (error as Error).message });
    }
  }, [state.attemptId]);

  const restart = useCallback(() => dispatch({ type: "RESTART" }), []);

  return { state, handleAnswer, handleAdvance, handleComplete, restart };
}
