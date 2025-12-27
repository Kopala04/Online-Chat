const API = "/api";

export async function api<T>(
  path: string,
  opts: RequestInit = {},
  token?: string
): Promise<T> {
  const headers = new Headers(opts.headers);

  // only set JSON content-type when we actually send a body
  if (opts.body && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  if (token) headers.set("Authorization", `Bearer ${token}`);

  const res = await fetch(`${API}${path}`, { ...opts, headers, cache: "no-store" });

  if (!res.ok) {
    throw new Error(await res.text());
  }

  const ct = res.headers.get("content-type") || "";
  if (ct.includes("application/json")) return (await res.json()) as T;

  // fallback for non-json
  return (await res.text()) as unknown as T;
}
