// HTTP Basic Auth for the whole family site (Netlify Edge Function).
// User name and password live only in Netlify environment variables
// SITE_USER and SITE_PASSWORD (scope: at least Functions). Never in the repo or in files.
// When they are missing, the site lets nobody in (fail closed, 503).
//
// Every path is guarded (/*), so the shape of a path does not matter: capitals,
// percent escapes, backslashes or double slashes (//path) get around nothing.
// The only exception is exactly /robots.txt ("Disallow: /", reveals nothing).

const REALM = "Family";
const NOINDEX = "noindex, nofollow, noarchive, noimageindex";

async function digest(s: string): Promise<Uint8Array> {
  const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s));
  return new Uint8Array(buf);
}

// Constant-time comparison (through digests of equal length).
async function same(a: string, b: string): Promise<boolean> {
  const [x, y] = await Promise.all([digest(a), digest(b)]);
  let diff = 0;
  for (let i = 0; i < x.length; i++) diff |= x[i] ^ y[i];
  return diff === 0;
}

function deny(status: number, body: string): Response {
  const headers = new Headers({
    "Content-Type": "text/plain; charset=utf-8",
    "Cache-Control": "no-store",
    "X-Robots-Tag": NOINDEX,
  });
  if (status === 401) headers.set("WWW-Authenticate", `Basic realm="${REALM}", charset="UTF-8"`);
  return new Response(body, { status, headers });
}

export default async (request: Request, context: { next: () => Promise<Response> }) => {
  if (new URL(request.url).pathname === "/robots.txt") {
    const res = await context.next();
    const out = new Response(res.body, res);
    out.headers.set("X-Robots-Tag", NOINDEX);
    return out;
  }

  const user = Netlify.env.get("SITE_USER");
  const pass = Netlify.env.get("SITE_PASSWORD");
  if (!user || !pass) return deny(503, "The site is not open yet.");

  const header = request.headers.get("authorization") || "";
  const m = header.match(/^Basic\s+([A-Za-z0-9+/=]+)$/i);
  if (!m) return deny(401, "Sign in required.");

  let decoded = "";
  try {
    const bytes = Uint8Array.from(atob(m[1]), (c) => c.charCodeAt(0));
    decoded = new TextDecoder().decode(bytes);
  } catch {
    return deny(401, "Sign in required.");
  }
  const i = decoded.indexOf(":");
  const gotUser = i >= 0 ? decoded.slice(0, i) : "";
  const gotPass = i >= 0 ? decoded.slice(i + 1) : "";
  const okUser = await same(gotUser, user);
  const okPass = await same(gotPass, pass);
  if (!(okUser && okPass)) return deny(401, "Sign in required.");

  const res = await context.next();
  const out = new Response(res.body, res);
  out.headers.set("X-Robots-Tag", NOINDEX);
  // Pages are never cached; images only in the signed-in browser (private),
  // so the album does not download again on every click.
  const type = out.headers.get("content-type") || "";
  out.headers.set(
    "Cache-Control",
    type.startsWith("text/html") || res.status >= 300 ? "private, no-store" : "private, max-age=300",
  );
  return out;
};

export const config = { path: "/*" };
