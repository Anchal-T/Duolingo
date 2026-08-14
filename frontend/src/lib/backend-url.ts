/** Normalize Vercel BACKEND_URL so accidental /api/v1 or trailing slashes cannot 404. */
export function backendOrigin(raw = process.env.BACKEND_URL ?? "http://localhost:8000"): string {
  return raw
    .trim()
    .replace(/^['"]|['"]$/g, "")
    .replace(/\/+$/, "")
    .replace(/\/api\/v1$/i, "")
    .replace(/\/api$/i, "");
}

export function backendApiUrl(path: string[], search = ""): string {
  const joined = path.filter(Boolean).join("/");
  return `${backendOrigin()}/api/v1/${joined}${search}`;
}
