import type {
  AnswerCommand,
  AnswerResult,
  AttemptMode,
  CompleteResult,
  CoursePath,
  CourseSummary,
  ErrorResponse,
  HeartRefill,
  Leaderboard,
  LessonStart,
  Profile,
  UserPublic,
} from "@/lib/types";

const API_ROOT = "/api/backend";

class ApiError extends Error {
  code: string;
  status: number;

  constructor(status: number, detail: ErrorResponse["error"]) {
    super(detail.message);
    this.name = "ApiError";
    this.code = detail.code;
    this.status = status;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_ROOT}${path}`, {
    ...init,
    headers: {
      accept: "application/json",
      ...(init?.body ? { "content-type": "application/json" } : {}),
      ...init?.headers,
    },
    credentials: "same-origin",
    cache: "no-store",
  });

  if (response.status === 401 && !path.startsWith("/auth/")) {
    // One silent refresh-and-retry for expired access tokens.
    const refreshed = await fetch(`${API_ROOT}/auth/refresh`, {
      method: "POST",
      credentials: "same-origin",
    });
    if (refreshed.ok) {
      return request<T>(path, init);
    }
  }

  if (!response.ok) {
    let detail: ErrorResponse["error"] = { code: "unknown", message: "Request failed" };
    try {
      const body = (await response.json()) as ErrorResponse;
      detail = body.error;
    } catch {
      // keep default detail
    }
    throw new ApiError(response.status, detail);
  }

  if (response.status === 204) {
    return undefined as T;
  }
  return (await response.json()) as T;
}

function post<T>(path: string, body?: unknown): Promise<T> {
  return request<T>(path, {
    method: "POST",
    body: body === undefined ? undefined : JSON.stringify(body),
  });
}

/* ---------------- Auth ---------------- */

export function login(email: string, password: string): Promise<{ user: UserPublic }> {
  return post("/auth/login", { email, password });
}

export function register(payload: {
  email: string;
  username: string;
  display_name?: string;
  password: string;
  timezone?: string;
}): Promise<{ user: UserPublic }> {
  return post("/auth/register", payload);
}

export function logout(): Promise<{ message: string }> {
  return post("/auth/logout");
}

export function fetchMe(): Promise<UserPublic> {
  return request("/auth/me");
}

/* ---------------- Learning path ---------------- */

export function fetchCourses(): Promise<CourseSummary[]> {
  return request("/courses");
}

export function fetchCoursePath(courseId: number): Promise<CoursePath> {
  return request(`/courses/${courseId}/path`);
}

/* ---------------- Lesson loop ---------------- */

export function startAttempt(
  lessonId: number,
  mode: AttemptMode = "standard",
  requestId = crypto.randomUUID(),
): Promise<LessonStart> {
  return post(`/lessons/${lessonId}/attempts`, { request_id: requestId, mode });
}

export function fetchAttempt(attemptId: number): Promise<LessonStart> {
  return request(`/attempts/${attemptId}`);
}

export function submitAnswer(
  attemptId: number,
  command: AnswerCommand,
): Promise<AnswerResult> {
  return post(`/attempts/${attemptId}/answers`, command);
}

export function completeAttempt(attemptId: number): Promise<CompleteResult> {
  return post(`/attempts/${attemptId}/complete`);
}

/* ---------------- Gamification ---------------- */

export function fetchProfile(): Promise<Profile> {
  return request("/profile");
}

export function fetchLeaderboard(): Promise<Leaderboard> {
  return request("/leaderboard");
}

export function refillHearts(): Promise<HeartRefill> {
  return post("/hearts/refill");
}

export function updateDailyGoal(dailyGoal: number): Promise<Profile["stats"]> {
  return request("/profile/daily-goal", {
    method: "PATCH",
    body: JSON.stringify({ daily_goal: dailyGoal }),
  });
}

export { ApiError };
