import { describe, expect, it } from "vitest";

import type { AnswerResult, CompleteResult, LessonStart } from "@/lib/types";
import {
  initialLessonState,
  lessonReducer,
  type LessonState,
} from "@/features/lesson/lesson-reducer";

const start: LessonStart = {
  attempt_id: 7,
  lesson: { id: 1, title: "Greetings", position: 1, xp_reward: 10 },
  exercises: [
    {
      id: 1,
      type: "multiple_choice",
      prompt: "p",
      instruction: null,
      speech_text: "p",
      speech_locale: "en-US",
      options: [{ id: 1, text: "A" }],
    },
    {
      id: 2,
      type: "type_answer",
      prompt: "p2",
      instruction: null,
      speech_text: "p2",
      speech_locale: "en-US",
    },
  ],
  total_exercises: 2,
  starting_hearts: 5,
  status: "in_progress",
  answered: 0,
  mode: "standard",
  deadline_at: null,
  challenge_lives_left: null,
  failure_reason: null,
};

const correct: AnswerResult = {
  exercise_id: 1,
  is_correct: true,
  correct_answer: null,
  explanation: null,
  hearts_left: 5,
  answered: 1,
  total: 2,
  status: "in_progress",
  ready_to_complete: false,
  challenge_lives_left: null,
  deadline_at: null,
  failure_reason: null,
};

const last: AnswerResult = { ...correct, answered: 2, ready_to_complete: true };

const completed: CompleteResult = {
  attempt_id: 7,
  status: "completed",
  xp_awarded: 10,
  score: 2,
  total_xp: 40,
  current_streak: 4,
  hearts_left: 5,
  mode: "standard",
  new_achievements: [],
};

describe("lessonReducer", () => {
  it("starts in the loading phase", () => {
    expect(initialLessonState.phase).toBe("loading");
  });

  it("moves loading -> answering with the resume index", () => {
    const state = lessonReducer(initialLessonState, { type: "LOADED", payload: start, heartsMax: 5 });
    expect(state.phase).toBe("answering");
    expect(state.attemptId).toBe(7);
    expect(state.currentIndex).toBe(0);
    expect(state.exercises).toHaveLength(2);
  });

  it("resumes at the answered index for an in-flight attempt", () => {
    const state = lessonReducer(initialLessonState, {
      type: "LOADED",
      payload: { ...start, answered: 1 },
      heartsMax: 5,
    });
    expect(state.currentIndex).toBe(1);
  });

  it("flags submission while an answer is in flight", () => {
    const loaded = lessonReducer(initialLessonState, { type: "LOADED", payload: start, heartsMax: 5 });
    expect(lessonReducer(loaded, { type: "SUBMIT" }).submitting).toBe(true);
  });

  it("shows feedback after a correct answer and tracks hearts", () => {
    let state: LessonState = lessonReducer(initialLessonState, { type: "LOADED", payload: start, heartsMax: 5 });
    state = lessonReducer(state, { type: "ANSWER_RECEIVED", payload: correct });
    expect(state.phase).toBe("feedback");
    expect(state.answered).toBe(1);
    expect(state.result?.is_correct).toBe(true);
    expect(state.hearts).toBe(5);
  });

  it("reduces hearts on a wrong answer", () => {
    let state: LessonState = lessonReducer(initialLessonState, { type: "LOADED", payload: start, heartsMax: 5 });
    state = lessonReducer(state, {
      type: "ANSWER_RECEIVED",
      payload: { ...correct, is_correct: false, hearts_left: 4 },
    });
    expect(state.hearts).toBe(4);
  });

  it("advances to the next exercise", () => {
    let state: LessonState = lessonReducer(initialLessonState, { type: "LOADED", payload: start, heartsMax: 5 });
    state = lessonReducer(state, { type: "ANSWER_RECEIVED", payload: correct });
    state = lessonReducer(state, { type: "ADVANCE" });
    expect(state.phase).toBe("answering");
    expect(state.currentIndex).toBe(1);
    expect(state.result).toBeNull();
  });

  it("does not advance past the last exercise; completion is server-driven", () => {
    let state: LessonState = lessonReducer(initialLessonState, { type: "LOADED", payload: start, heartsMax: 5 });
    state = lessonReducer(state, { type: "ANSWER_RECEIVED", payload: correct });
    state = lessonReducer(state, { type: "ADVANCE" }); // now at index 1 (last)
    state = lessonReducer(state, { type: "ANSWER_RECEIVED", payload: last });
    expect(state.phase).toBe("feedback");
    expect(state.result?.ready_to_complete).toBe(true);
    const guarded = lessonReducer(state, { type: "ADVANCE" });
    expect(guarded.currentIndex).toBe(1);
    expect(guarded.phase).toBe("feedback");
  });

  it("transitions to completed on COMPLETED", () => {
    let state: LessonState = lessonReducer(initialLessonState, { type: "LOADED", payload: start, heartsMax: 5 });
    state = lessonReducer(state, { type: "COMPLETED", payload: completed });
    expect(state.phase).toBe("completed");
    expect(state.completion?.xp_awarded).toBe(10);
  });

  it("transitions to failed when the server reports failure", () => {
    let state: LessonState = lessonReducer(initialLessonState, { type: "LOADED", payload: start, heartsMax: 5 });
    state = lessonReducer(state, {
      type: "ANSWER_RECEIVED",
      payload: { ...correct, is_correct: false, hearts_left: 0, status: "failed" },
    });
    expect(state.phase).toBe("failed");
  });

  it("restarts the lesson from the first exercise", () => {
    let state: LessonState = lessonReducer(initialLessonState, { type: "LOADED", payload: start, heartsMax: 5 });
    state = lessonReducer(state, { type: "ANSWER_RECEIVED", payload: correct });
    state = lessonReducer(state, { type: "RESTART" });
    expect(state.phase).toBe("answering");
    expect(state.currentIndex).toBe(0);
    expect(state.answered).toBe(0);
  });

  it("loads legendary mode with a deadline and lives", () => {
    const state = lessonReducer(initialLessonState, {
      type: "LOADED",
      payload: {
        ...start,
        mode: "legendary",
        deadline_at: "2026-08-13T12:01:30.000Z",
        challenge_lives_left: 3,
      },
      heartsMax: 5,
    });
    expect(state.mode).toBe("legendary");
    expect(state.deadlineAt).toBe("2026-08-13T12:01:30.000Z");
    expect(state.challengeLives).toBe(3);
  });

  it("fails a legendary attempt when time expires without ticking the clock in the reducer", () => {
    let state: LessonState = lessonReducer(initialLessonState, {
      type: "LOADED",
      payload: { ...start, mode: "legendary", deadline_at: "2026-08-13T12:01:30.000Z", challenge_lives_left: 2 },
      heartsMax: 5,
    });
    state = lessonReducer(state, { type: "TIME_EXPIRED" });
    expect(state.phase).toBe("failed");
    expect(state.failureReason).toBe("time_expired");
    expect(state.hearts).toBe(5);
  });

  it("does not overwrite a completed lesson when time expires", () => {
    let state: LessonState = lessonReducer(initialLessonState, { type: "LOADED", payload: start, heartsMax: 5 });
    state = lessonReducer(state, { type: "COMPLETED", payload: completed });
    expect(lessonReducer(state, { type: "TIME_EXPIRED" }).phase).toBe("completed");
  });
});
