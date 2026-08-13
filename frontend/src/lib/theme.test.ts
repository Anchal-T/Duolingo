import { describe, expect, it } from "vitest";

import { readThemePreference, resolveTheme } from "@/lib/theme";

describe("resolveTheme", () => {
  it("uses the explicit preference", () => {
    expect(resolveTheme("dark", false)).toBe("dark");
    expect(resolveTheme("light", true)).toBe("light");
  });

  it("follows the system preference", () => {
    expect(resolveTheme("system", true)).toBe("dark");
    expect(resolveTheme("system", false)).toBe("light");
  });
});

describe("readThemePreference", () => {
  it("defaults to system and ignores unknown values", () => {
    expect(readThemePreference(null)).toBe("system");
    expect(readThemePreference({ getItem: () => "neon" })).toBe("system");
    expect(readThemePreference({ getItem: () => "dark" })).toBe("dark");
  });
});
