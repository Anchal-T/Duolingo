import { describe, expect, it } from "vitest";

import { backendApiUrl, backendOrigin } from "@/lib/backend-url";

describe("backendOrigin", () => {
  it("strips trailing slashes, quotes, and /api/v1", () => {
    expect(backendOrigin("https://api.example.com/")).toBe("https://api.example.com");
    expect(backendOrigin("https://api.example.com/api/v1")).toBe("https://api.example.com");
    expect(backendOrigin('"https://api.example.com/api/v1/"')).toBe("https://api.example.com");
  });
});

describe("backendApiUrl", () => {
  it("builds /api/v1/auth/login once", () => {
    expect(backendApiUrl(["auth", "login"])).toMatch(/\/api\/v1\/auth\/login$/);
  });
});
