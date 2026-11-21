// Shared helpers for the Caribbean Ledger Edge Functions.
// SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY are provided by Supabase to every function.

export const SUPABASE_URL = Deno.env.get("SUPABASE_URL") ?? "";
export const SERVICE_KEY = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY") ?? "";

export const SUBSCRIPTIONS_OPEN_DATE = "December 1, 2026";

// Browsers may call the functions only from the Ledger's own site.
export function corsHeaders(): Record<string, string> {
  return {
    "Access-Control-Allow-Origin": Deno.env.get("SITE_URL") ?? "https://www.caribbeanledger.com",
    "Access-Control-Allow-Headers": "authorization, apikey, content-type",
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Vary": "Origin",
  };
}

export function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { ...corsHeaders(), "Content-Type": "application/json" },
  });
}

// Identify the caller from their sign-in token. Returns null when signed out.
export async function currentUser(req: Request): Promise<{ id: string; email: string } | null> {
  const auth = req.headers.get("authorization") ?? "";
  const apikey = req.headers.get("apikey") ?? "";
  if (!auth.startsWith("Bearer ") || !apikey) return null;
  const r = await fetch(`${SUPABASE_URL}/auth/v1/user`, {
    headers: { apikey, Authorization: auth },
  });
  if (!r.ok) return null;
  const u = await r.json();
  if (!u?.id) return null;
  return { id: u.id, email: u.email ?? "" };
}

// Server-side REST calls with the service role (bypasses row level security).
export function serviceHeaders(extra: Record<string, string> = {}): Record<string, string> {
  return {
    apikey: SERVICE_KEY,
    Authorization: `Bearer ${SERVICE_KEY}`,
    "Content-Type": "application/json",
    ...extra,
  };
}

export async function getSubscription(userId: string) {
  const r = await fetch(
    `${SUPABASE_URL}/rest/v1/subscriptions?select=plan,status,provider&user_id=eq.${encodeURIComponent(userId)}`,
    { headers: serviceHeaders() },
  );
  if (!r.ok) throw new Error(`subscriptions read ${r.status}`);
  const rows = await r.json();
  return rows[0] ?? null;
}
