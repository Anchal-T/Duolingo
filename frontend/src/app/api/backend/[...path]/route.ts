import { NextRequest, NextResponse } from "next/server";

import { backendApiUrl, backendOrigin } from "@/lib/backend-url";

export const dynamic = "force-dynamic";

/**
 * Same-origin proxy: the browser only ever talks to Next.js, so auth cookies
 * stay HttpOnly and out of JavaScript. Allowed methods are forwarded verbatim
 * with their cookies; Set-Cookie headers from FastAPI are relayed back.
 */
async function handler(
  request: NextRequest,
  { params }: { params: Promise<{ path: string[] }> },
) {
  const { path } = await params;
  const method = request.method;
  const allowed = new Set(["GET", "POST", "PATCH", "PUT", "DELETE"]);
  if (!allowed.has(method)) {
    return NextResponse.json(
      { error: { code: "method_not_allowed", message: `Method ${method} not allowed` } },
      { status: 405 },
    );
  }

  const url = backendApiUrl(path, request.nextUrl.search);

  const headers = new Headers();
  const cookie = request.headers.get("cookie");
  if (cookie) headers.set("cookie", cookie);
  const contentType = request.headers.get("content-type");
  if (contentType) headers.set("content-type", contentType);
  headers.set("accept", "application/json");

  const body =
    method === "GET" || method === "HEAD" ? undefined : await request.arrayBuffer();

  try {
    const upstream = await fetch(url, {
      method,
      headers,
      body: body && body.byteLength > 0 ? body : undefined,
      cache: "no-store",
      redirect: "manual",
    });

    const upstreamBody = await upstream.arrayBuffer();
    const response = new NextResponse(
      upstreamBody.byteLength > 0 ? upstreamBody : null,
      {
        status: upstream.status,
        headers: {
          "content-type": upstream.headers.get("content-type") ?? "application/json",
          "x-backend-origin": backendOrigin(),
        },
      },
    );

    for (const cookieHeader of upstream.headers.getSetCookie()) {
      response.headers.append("set-cookie", cookieHeader);
    }
    return response;
  } catch {
    return NextResponse.json(
      {
        error: {
          code: "upstream_unavailable",
          message: `Backend is unavailable (${backendOrigin()})`,
        },
      },
      { status: 502 },
    );
  }
}

export const GET = handler;
export const POST = handler;
export const PATCH = handler;
export const PUT = handler;
export const DELETE = handler;
