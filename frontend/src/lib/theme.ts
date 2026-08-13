export type ThemePreference = "light" | "dark" | "system";
export type ResolvedTheme = "light" | "dark";

export const THEME_STORAGE_KEY = "duo-theme";

export function resolveTheme(preference: ThemePreference, prefersDark: boolean): ResolvedTheme {
  if (preference === "system") return prefersDark ? "dark" : "light";
  return preference;
}

export function readThemePreference(storage: Pick<Storage, "getItem"> | null): ThemePreference {
  const raw = storage?.getItem(THEME_STORAGE_KEY);
  if (raw === "light" || raw === "dark" || raw === "system") return raw;
  return "system";
}

export function applyResolvedTheme(theme: ResolvedTheme, root: HTMLElement): void {
  root.setAttribute("data-theme", theme);
}
