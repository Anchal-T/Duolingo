import { describe, expect, it } from "vitest";

import { canSpeak, isSpeechEnabled, pickVoice } from "@/lib/speech";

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

  it("picks an exact locale voice, then a language match", () => {
    const voices = [
      { lang: "es-ES", name: "Spanish" },
      { lang: "en-GB", name: "British" },
      { lang: "en-US", name: "American" },
    ];
    expect(pickVoice(voices, "en-US")?.name).toBe("American");
    expect(pickVoice(voices, "en-AU")?.name).toBe("British");
    expect(pickVoice(voices, "fr-FR")).toBeNull();
  });
});
