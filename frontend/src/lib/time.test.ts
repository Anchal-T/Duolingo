import { describe, expect, it } from "vitest";

import { formatClock, formatLeagueCountdown, remainingSeconds } from "@/lib/time";

describe("remainingSeconds", () => {
  it("returns null without a deadline and clamps at zero", () => {
    expect(remainingSeconds(null, 1_000)).toBeNull();
    expect(remainingSeconds("2026-08-13T12:00:00.000Z", Date.parse("2026-08-13T12:01:00.000Z"))).toBe(0);
    expect(remainingSeconds("2026-08-13T12:01:30.000Z", Date.parse("2026-08-13T12:00:00.000Z"))).toBe(90);
  });
});

describe("formatClock", () => {
  it("renders m:ss", () => {
    expect(formatClock(90)).toBe("1:30");
    expect(formatClock(9)).toBe("0:09");
  });
});

describe("formatLeagueCountdown", () => {
  it("shows days then hours for a weekly window", () => {
    const now = Date.parse("2026-08-13T12:00:00.000Z");
    expect(formatLeagueCountdown("2026-08-17T00:00:00.000Z", now)).toBe("3d 12h left");
    expect(formatLeagueCountdown("2026-08-13T14:15:00.000Z", now)).toBe("2h 15m left");
  });
});
