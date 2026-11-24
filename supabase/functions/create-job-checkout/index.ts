// POST { jobId: string } -> { url, reference }
// Starts a one-time Stripe Checkout (payment mode) for a job posting fee.
// The role must be unpaid. The stripe-webhook function marks it paid.
// Config (Supabase Edge Function secrets): STRIPE_SECRET_KEY, STRIPE_PRICE_IDS
// (must include "job:posting": "price_..."), SITE_URL (optional).
import { SUPABASE_URL, serviceHeaders, json, corsHeaders } from "../_shared/supabase.ts";

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: corsHeaders() });
  if (req.method !== "POST") return json({ error: "Method not allowed" }, 405);

  let body: { jobId?: string };
  try { body = await req.json(); } catch { return json({ error: "Invalid request." }, 400); }
  const jobId = (body.jobId ?? "").trim();
  if (!UUID.test(jobId)) return json({ error: "Invalid role reference." }, 400);

  const r = await fetch(
    `${SUPABASE_URL}/rest/v1/jobs?select=id,reference,status,payment_status&id=eq.${jobId}`,
    { headers: serviceHeaders() },
  );
  if (!r.ok) return json({ error: "Could not load the role." }, 502);
  const job = (await r.json())[0];
  if (!job) return json({ error: "Role not found." }, 404);
  if (job.payment_status === "paid") {
    return json({ error: "This posting is already paid.", code: "already_paid" }, 409);
  }
  if (job.status === "rejected" || job.status === "closed") {
    return json({ error: "This role can no longer be paid for.", code: "not_payable" }, 409);
  }

  const prices = JSON.parse(Deno.env.get("STRIPE_PRICE_IDS") ?? "{}") as Record<string, string>;
  const price = prices["job:posting"];
  if (!price) return json({ error: "Posting fees are not configured yet." }, 503);
  const stripeKey = Deno.env.get("STRIPE_SECRET_KEY") ?? "";
  if (!stripeKey) return json({ error: "Payments are not configured yet." }, 503);
  const site = Deno.env.get("SITE_URL") ?? "https://www.caribbeanledger.com";

  const form = new URLSearchParams();
  form.set("mode", "payment");
  form.set("line_items[0][price]", price);
  form.set("line_items[0][quantity]", "1");
  form.set("client_reference_id", job.id);
  form.set("metadata[job_id]", job.id);
  form.set("metadata[kind]", "job_posting");
  form.set("success_url", `${site}/?job_paid=${encodeURIComponent(job.reference)}`);
  form.set("cancel_url", `${site}/?job_paid=cancel_${encodeURIComponent(job.reference)}`);

  const s = await fetch("https://api.stripe.com/v1/checkout/sessions", {
    method: "POST",
    headers: { Authorization: `Bearer ${stripeKey}`, "Content-Type": "application/x-www-form-urlencoded" },
    body: form.toString(),
  });
  const session = await s.json();
  if (!s.ok || !session.url) {
    console.error("job checkout failed", s.status, session?.error?.message);
    return json({ error: "Checkout could not start. Please try again." }, 502);
  }

  // Remember the session so the webhook can match it to this role.
  await fetch(`${SUPABASE_URL}/rest/v1/jobs?id=eq.${job.id}`, {
    method: "PATCH",
    headers: serviceHeaders({ Prefer: "return=minimal" }),
    body: JSON.stringify({ stripe_session_id: session.id }),
  });
  return json({ url: session.url, reference: job.reference });
});
