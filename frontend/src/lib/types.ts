/** Shared types mirroring the backend API contracts (see backend/app/schemas). */

export interface UserPublic {
  id: number;
  email: string;
  username: string;
  display_name: string;
  timezone: string;
  created_at: string;
}

export interface ErrorDetail {
  code: string;
  message: string;
}

export interface ErrorResponse {
  error: ErrorDetail;
}

export interface CourseSummary {
  id: number;
  slug: string;
  title: string;
  source_language: string;
  target_language: string;
}

export type SkillState = "completed" | "available" | "locked";

export interface SkillPathItem {
  id: number;
  slug: string;
  title: string;
  icon: string;
  position: number;
  state: SkillState;
  completed_lessons: number;
  total_lessons: number;
  crown_level: number;
  lesson_ids: number[];
  next_lesson_id: number | null;
}

export interface UnitPathItem {
  id: number;
  title: string;
  description: string | null;
  position: number;
  skills: SkillPathItem[];
}

export interface CoursePath {
  course: CourseSummary;
  units: UnitPathItem[];
}

export interface LessonSummary {
  id: number;
  title: string;
  position: number;
  xp_reward: number;
}

/* ---------------- Exercises (sanitized, no correctness data) ---------------- */

export interface ExerciseBase {
  id: number;
  prompt: string;
  instruction: string | null;
}

export interface OptionItem {
  id: number;
  text: string;
}

export interface TokenItem {
  id: number;
  text: string;
}

export interface MatchItem {
  id: number;
  text: string;
}

export interface MultipleChoiceExercise extends ExerciseBase {
  type: "multiple_choice";
  options: OptionItem[];
}

export interface TranslateExercise extends ExerciseBase {
  type: "translate";
  word_bank: TokenItem[];
}

export interface MatchPairsExercise extends ExerciseBase {
  type: "match_pairs";
  left_items: MatchItem[];
  right_items: MatchItem[];
}

export interface FillBlankExercise extends ExerciseBase {
  type: "fill_blank";
}

export interface TypeAnswerExercise extends ExerciseBase {
  type: "type_answer";
}

export type Exercise =
  | MultipleChoiceExercise
  | TranslateExercise
  | MatchPairsExercise
  | FillBlankExercise
  | TypeAnswerExercise;

export type LessonStartStatus = "in_progress" | "completed" | "failed";

export interface LessonStart {
  attempt_id: number;
  lesson: LessonSummary;
  exercises: Exercise[];
  total_exercises: number;
  starting_hearts: number;
  status: LessonStartStatus;
  answered: number;
}

/* ---------------- Answer commands (discriminated union) ---------------- */

export interface AnswerCommandBase {
  exercise_id: number;
}

export interface MultipleChoiceAnswer extends AnswerCommandBase {
  type: "multiple_choice";
  option_id: number;
}

export interface TranslateAnswer extends AnswerCommandBase {
  type: "translate";
  token_ids: number[];
}

export interface PairAnswer {
  left_id: number;
  right_id: number;
}

export interface MatchPairsAnswer extends AnswerCommandBase {
  type: "match_pairs";
  pairs: PairAnswer[];
}

export interface FillBlankAnswer extends AnswerCommandBase {
  type: "fill_blank";
  text: string;
}

export interface TypeAnswerAnswer extends AnswerCommandBase {
  type: "type_answer";
  text: string;
}

export type AnswerCommand =
  | MultipleChoiceAnswer
  | TranslateAnswer
  | MatchPairsAnswer
  | FillBlankAnswer
  | TypeAnswerAnswer;

export type AttemptStatus = "in_progress" | "completed" | "failed";

export interface AnswerResult {
  exercise_id: number;
  is_correct: boolean;
  correct_answer: string | null;
  explanation: string | null;
  hearts_left: number;
  answered: number;
  total: number;
  status: AttemptStatus;
  ready_to_complete: boolean;
}

export interface CompleteResult {
  attempt_id: number;
  status: AttemptStatus;
  xp_awarded: number;
  score: number;
  total_xp: number;
  current_streak: number;
  hearts_left: number;
}

/* ---------------- Gamification ---------------- */

export interface TopStats {
  streak: number;
  total_xp: number;
  hearts: number;
  hearts_max: number;
  gems: number;
  daily_goal: number;
  daily_xp: number;
  daily_goal_met: boolean;
}

export interface Profile {
  user: UserPublic;
  stats: TopStats;
  total_lessons_completed: number;
  achievements: string[];
}

export interface LeaderboardEntry {
  rank: number;
  user_id: number;
  username: string;
  display_name: string;
  total_xp: number;
  current_streak: number;
  is_me: boolean;
}

export interface Leaderboard {
  entries: LeaderboardEntry[];
}

export interface HeartRefill {
  hearts: number;
  hearts_max: number;
  next_refill_at: string | null;
}
