import { NextRequest, NextResponse } from "next/server";

const ACCESS_COOKIE = "access_token";

/**
 * Presence check only: the access token's validity is always enforced by
 * FastAPI on every protected endpoint. This just keeps anonymous users out of
 * the app shell.
 */
export function middleware(request: NextRequest) {
  const hasAccessToken = request.cookies.has(ACCESS_COOKIE);
  if (!hasAccessToken) {
    const loginUrl = new URL("/login", request.url);
    loginUrl.searchParams.set("next", request.nextUrl.pathname);
    return NextResponse.redirect(loginUrl);
  }
  return NextResponse.next();
}

export const config = {
  // Static matcher: route groups are matched by their public paths.
  matcher: [
    "/learn/:path*",
    "/lesson/:path*",
    "/leaderboard/:path*",
    "/profile/:path*",
    "/settings/:path*",
    "/shop/:path*",
  ],
};
