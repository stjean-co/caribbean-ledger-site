// Stripe sends signed events here. This function is the only writer of paid plans.
// Configure in Stripe: endpoint https://<project>.supabase.co/functions/v1/stripe-webhook
// Events: checkout.session.completed, customer.subscription.created, customer.subscription.updated,
// customer.subscription.deleted.
import { SUPABASE_URL, serviceHeaders, json } from "../_shared/supabase.ts";

const enc = new TextEncoder();

async function verifySignature(raw: string, header: string, secret: string): Promise<boolean> {
  const parts = Object.fromEntries(header.split(",").map((p) => p.split("=") as [string, string]));
  const t = parts["t"];
  const sigs = header.split(",").filter((p) => p.startsWith("v1=")).map((p) => p.slice(3));
  if (!t || sigs.length === 0) return false;
  // Reject replays older than five minutes.
  if (Math.abs(Date.now() / 1000 - Number(t)) > 300) return false;
  const key = await crypto.subtle.importKey(
    "raw", enc.encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"],
  );
  const mac = await crypto.subtle.sign("HMAC", key, enc.encode(`${t}.${raw}`));
  const expected = [...new Uint8Array(mac)].map((b) => b.toString(16).padStart(2, "0")).join("");
  return sigs.some((s) => timingSafeEqual(s, expected));
}

function timingSafeEqual(a: string, b: string): boolean {
  if (a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
}

// Map a Stripe subscription status onto the status the site uses.
function mapStatus(s: string): string {
  switch (s) {
    case "active": return "active";
    case "trialing": return "trialing";
    case "past_due":
    case "unpaid":
    case "paused": return "past_due";
    case "canceled":
    case "incomplete_expired": return "canceled";
    default: return "inactive";
  }
}

// Price id -> { plan, period }, from the STRIPE_PRICE_IDS secret ("plus:monthly" -> price_...).
function priceLookup(): Record<string, { plan: string; period: string }> {
  const map = JSON.parse(Deno.env.get("STRIPE_PRICE_IDS") ?? "{}") as Record<string, string>;
  const out: Record<string, { plan: string; period: string }> = {};
  for (const [k, price] of Object.entries(map)) {
    const [plan, period] = k.split(":");
    out[price] = { plan, period };
  }
  return out;
}

async function upsertByUser(row: Record<string, unknown>) {
  const r = await fetch(`${SUPABASE_URL}/rest/v1/subscriptions?on_conflict=user_id`, {
    method: "POST",
    headers: serviceHeaders({ Prefer: "resolution=merge-duplicates,return=minimal" }),
    body: JSON.stringify(row),
  });
  if (!r.ok) throw new Error(`subscriptions upsert ${r.status}`);
}

async function patchBySubscription(subId: string, row: Record<string, unknown>): Promise<boolean> {
  const r = await fetch(
    `${SUPABASE_URL}/rest/v1/subscriptions?provider_subscription_id=eq.${encodeURIComponent(subId)}`,
    { method: "PATCH", headers: serviceHeaders({ Prefer: "return=representation" }), body: JSON.stringify(row) },
  );
  if (!r.ok) throw new Error(`subscriptions patch ${r.status}`);
  const rows = await r.json();
  return Array.isArray(rows) && rows.length > 0;
}

async function handleSubscription(sub: any, eventType: string) {
  const prices = priceLookup();
  const item = sub.items?.data?.[0];
  const priceId = item?.price?.id as string | undefined;
  const mapped = (priceId && prices[priceId]) || {
    plan: sub.metadata?.plan ?? null,
    period: sub.metadata?.period ?? null,
  };
  const status = eventType === "customer.subscription.deleted" ? "canceled" : mapStatus(sub.status);
  const periodEnd = item?.current_period_end ?? sub.current_period_end ?? null;
  const fields: Record<string, unknown> = {
    provider: "stripe",
    provider_customer_id: sub.customer,
    provider_subscription_id: sub.id,
    status,
    current_period_end: periodEnd ? new Date(periodEnd * 1000).toISOString() : null,
    seats: item?.quantity ?? null,
  };
  if (mapped.plan) fields.plan = mapped.plan;
  if (mapped.period) fields.period = mapped.period;

  // Known subscription: update it. First sight: the metadata carries the member id.
  const updated = await patchBySubscription(sub.id, fields);
  if (!updated && sub.metadata?.user_id) {
    await upsertByUser({ user_id: sub.metadata.user_id, ...fields });
  }
}

// A job posting fee was paid: mark the role paid and start its listing (only once, so retries are safe).
// The listing runs for the length the employer chose at checkout.
const LISTING_DAYS = [7, 14, 30, 45, 60];

async function markJobPaid(jobId: string, sessionId: string, paidAt: number, listingDays: number) {
  if (!LISTING_DAYS.includes(listingDays)) throw new Error(`bad listing_days ${listingDays}`);
  const paid = new Date(paidAt * 1000);
  const expires = new Date(paid.getTime() + listingDays * 86400000);
  const r = await fetch(
    `${SUPABASE_URL}/rest/v1/jobs?id=eq.${encodeURIComponent(jobId)}&payment_status=eq.unpaid`,
    {
      method: "PATCH",
      headers: serviceHeaders({ Prefer: "return=minimal" }),
      body: JSON.stringify({
        payment_status: "paid",
        paid_at: paid.toISOString(),
        expires_at: expires.toISOString(),
        stripe_session_id: sessionId,
      }),
    },
  );
  if (!r.ok) throw new Error(`jobs paid update ${r.status}`);
}

Deno.serve(async (req) => {
  if (req.method !== "POST") return json({ error: "Method not allowed" }, 405);
  const secret = Deno.env.get("STRIPE_WEBHOOK_SECRET") ?? "";
  if (!secret) return json({ error: "Webhook not configured" }, 503);

  const raw = await req.text();
  const sigHeader = req.headers.get("stripe-signature") ?? "";
  if (!(await verifySignature(raw, sigHeader, secret))) {
    return json({ error: "Bad signature" }, 400);
  }

  const event = JSON.parse(raw);
  const obj = event.data?.object;
  try {
    if (event.type === "checkout.session.completed" && obj?.mode === "payment"
        && obj.metadata?.kind === "job_posting" && obj.metadata?.job_id && obj.payment_status === "paid") {
      await markJobPaid(obj.metadata.job_id, obj.id, obj.created ?? Math.floor(Date.now() / 1000), Number(obj.metadata.listing_days));
    } else if (event.type === "checkout.session.completed" && obj?.mode === "subscription") {
      const userId = obj.client_reference_id || obj.metadata?.user_id;
      if (userId) {
        // Link the member to the Stripe customer and subscription. The subscription
        // events that follow set the plan and status.
        await upsertByUser({
          user_id: userId,
          provider: "stripe",
          provider_customer_id: obj.customer,
          provider_subscription_id: obj.subscription,
        });
      }
    } else if (event.type.startsWith("customer.subscription.")) {
      await handleSubscription(obj, event.type);
    }
    return json({ received: true });
  } catch (e) {
    console.error("webhook handling failed", event.type, String(e));
    // A 500 makes Stripe retry the event later.
    return json({ error: "Temporary failure" }, 500);
  }
});
