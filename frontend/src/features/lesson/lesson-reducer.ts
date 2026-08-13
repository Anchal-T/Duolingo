/**
 * Lesson player state machine.
 *
 * One reducer owns the entire lesson lifecycle instead of several conflicting
 * booleans. The reducer is pure — network calls live in the page/hook, which
 * dispatch actions back here. The countdown is derived from `deadlineAt`
 * outside the reducer so we do not tick every second.
 *
 *   loading ──▶ answering ──▶ feedback ──▶ advancing ─┐
 *                  ▲              │                    │
 *                  └──────────────┴────────────────────┘ (last → completed/failed)
 */

import type {
  AnswerResult,
  AttemptMode,
  CompleteResult,
  Exercise,
  FailureReason,
  LessonStart,
  LessonSummary,
} from "@/lib/types";

export type LessonPhase =
  | "loading"
  | "answering"
  | "feedback"
  | "advancing"
  | "completed"
  | "failed";

export interface LessonState {
  phase: LessonPhase;
  lesson: LessonSummary | null;
  attemptId: number | null;
  exercises: Exercise[];
  /** Index of the exercise currently on screen. */
  currentIndex: number;
  /** Exercises scored so far, per the server. */
  answered: number;
  total: number;
  hearts: number;
  heartsMax: number;
  mode: AttemptMode;
  deadlineAt: string | null;
  challengeLives: number | null;
  failureReason: FailureReason | null;
  /** Feedback from the last scored answer. */
  result: AnswerResult | null;
  completion: CompleteResult | null;
  /** True while an answer is in flight. */
  submitting: boolean;
  error: string | null;
}

export const initialLessonState: LessonState = {
  phase: "loading",
  lesson: null,
  attemptId: null,
  exercises: [],
  currentIndex: 0,
  answered: 0,
  total: 0,
  hearts: 0,
  heartsMax: 5,
  mode: "standard",
  deadlineAt: null,
  challengeLives: null,
  failureReason: null,
  result: null,
  completion: null,
  submitting: false,
  error: null,
};

export type LessonAction =
  | { type: "LOAD_START" }
  | { type: "LOADED"; payload: LessonStart; heartsMax: number }
  | { type: "LOAD_FAILED"; error: string }
  | { type: "SUBMIT" }
  | { type: "ANSWER_RECEIVED"; payload: AnswerResult }
  | { type: "ADVANCE" }
  | { type: "COMPLETED"; payload: CompleteResult }
  | { type: "TIME_EXPIRED" }
  | { type: "FAILED"; error: string }
  | { type: "RESTART" };

function failMessage(mode: AttemptMode, reason: FailureReason | null): string {
  if (mode === "legendary" && reason === "time_expired") return "Time’s up";
  if (mode === "legendary" && reason === "out_of_lives") return "Out of challenge lives";
  return "You ran out of hearts.";
}

export function lessonReducer(state: LessonState, action: LessonAction): LessonState {
  switch (action.type) {
    case "LOAD_START":
      return { ...initialLessonState, phase: "loading" };

    case "LOADED": {
      const { payload, heartsMax } = action;
      const mode = payload.mode ?? "standard";
      const failed = payload.status === "failed";
      return {
        ...state,
        phase: failed ? "failed" : "answering",
        lesson: payload.lesson,
        attemptId: payload.attempt_id,
        exercises: payload.exercises,
        currentIndex: Math.min(payload.answered, payload.total_exercises),
        answered: payload.answered,
        total: payload.total_exercises,
        hearts: payload.starting_hearts,
        heartsMax,
        mode,
        deadlineAt: payload.deadline_at,
        challengeLives: payload.challenge_lives_left,
        failureReason: payload.failure_reason,
        error: failed ? failMessage(mode, payload.failure_reason) : null,
      };
    }

    case "LOAD_FAILED":
      return { ...state, phase: "failed", error: action.error };

    case "SUBMIT":
      return { ...state, submitting: true };

    case "ANSWER_RECEIVED": {
      const result = action.payload;
      if (result.status === "failed") {
        return {
          ...state,
          phase: "failed",
          submitting: false,
          result,
          hearts: result.hearts_left,
          answered: result.answered,
          challengeLives: result.challenge_lives_left,
          deadlineAt: result.deadline_at ?? state.deadlineAt,
          failureReason: result.failure_reason,
          error: failMessage(state.mode, result.failure_reason),
        };
      }
      return {
        ...state,
        phase: "feedback",
        submitting: false,
        result,
        hearts: result.hearts_left,
        answered: result.answered,
        challengeLives: result.challenge_lives_left,
        deadlineAt: result.deadline_at ?? state.deadlineAt,
      };
    }

    case "ADVANCE":
      if (state.currentIndex + 1 >= state.exercises.length) {
        return { ...state, phase: "feedback" };
      }
      return {
        ...state,
        phase: "answering",
        currentIndex: state.currentIndex + 1,
        result: null,
      };

    case "COMPLETED":
      return {
        ...state,
        phase: "completed",
        completion: action.payload,
        hearts: action.payload.hearts_left,
      };

    case "TIME_EXPIRED":
      if (state.phase === "completed" || state.phase === "failed") return state;
      return {
        ...state,
        phase: "failed",
        submitting: false,
        failureReason: "time_expired",
        error: failMessage("legendary", "time_expired"),
      };

    case "FAILED":
      return { ...state, phase: "failed", submitting: false, error: action.error };

    case "RESTART":
      return {
        ...state,
        phase: "answering",
        currentIndex: 0,
        answered: 0,
        result: null,
        completion: null,
        error: null,
        failureReason: null,
      };

    default:
      return state;
  }
}
