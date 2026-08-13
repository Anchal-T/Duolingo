import { describe, expect, it } from "vitest";

import { canSpeak, isSpeechEnabled } from "@/lib/speech";

describe("speech fallback", () => {
  it("is unavailable without speechSynthesis", () => {
    expect(canSpeak(undefined)).toBe(false);
    expect(canSpeak(null)).toBe(false);
    expect(canSpeak({ speak: () => undefined })).toBe(true);
  });

  it("defaults to enabled unless the learner turned it off", () => {
    expect(isSpeechEnabled(null)).toBe(true);
    expect(isSpeechEnabled({ getItem: () => "off" })).toBe(false);
    expect(isSpeechEnabled({ getItem: () => "on" })).toBe(true);
  });
});
