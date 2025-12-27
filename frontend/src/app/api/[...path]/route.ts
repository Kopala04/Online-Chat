import { NextRequest } from "next/server";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

const BACKEND = "http://127.0.0.1:8000";

type Ctx = { params: Promise<{ path: string[] }> };

async function handler(req: NextRequest, ctx: Ctx) {
  const { path } = await ctx.params; // ✅ IMPORTANT: await params

  const url = new URL(req.url);
  const target = `${BACKEND}/${path.join("/")}${url.search}`;

  const headers = new Headers(req.headers);
  headers.delete("host");

  const body =
    req.method === "GET" || req.method === "HEAD"
      ? undefined
      : await req.arrayBuffer();

  const res = await fetch(target, {
    method: req.method,
    headers,
    body,
  });

  return new Response(await res.arrayBuffer(), {
    status: res.status,
    headers: res.headers,
  });
}

export async function GET(req: NextRequest, ctx: Ctx) { return handler(req, ctx); }
export async function POST(req: NextRequest, ctx: Ctx) { return handler(req, ctx); }
export async function PUT(req: NextRequest, ctx: Ctx) { return handler(req, ctx); }
export async function PATCH(req: NextRequest, ctx: Ctx) { return handler(req, ctx); }
export async function DELETE(req: NextRequest, ctx: Ctx) { return handler(req, ctx); }
