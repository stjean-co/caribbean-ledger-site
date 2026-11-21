// POST { plan: "plus" | "premium" | "pro", period: "monthly" | "annual", seats?: number }
// Returns { url } for a Stripe Checkout session. Signed-in members only.
// Closed until SUBSCRIPTIONS_LIVE is "true" (launch: December 1, 2026).
import {
  SUBSCRIPTIONS_OPEN_DATE, currentUser, getSubscription, json, corsHeaders,
} from "../_shared/supabase.ts";

const PLANS = ["plus", "premium", "pro"];
const PERIODS = ["monthly", "annual"];

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: corsHeaders() });
  if (req.method !== "POST") return json({ error: "Method not allowed" }, 405);

  if (Deno.env.get("SUBSCRIPTIONS_LIVE") !== "true") {
    return json({ error: `Subscriptions open ${SUBSCRIPTIONS_OPEN_DATE}.`, code: "not_open" }, 403);
  }

  const user = await currentUser(req);
  if (!user) return json({ error: "Sign in to join a plan.", code: "signed_out" }, 401);

  let body: { plan?: string; period?: string; seats?: number };
  try { body = await req.json(); } catch { return json({ error: "Invalid request." }, 400); }
  const plan = body.plan ?? "";
  const period = body.period ?? "";
  if (!PLANS.includes(plan) || !PERIODS.includes(period)) {
    return json({ error: "Choose a plan and a billing period." }, 400);
  }

  // Refuse a second paid subscription for a member who already has an active one.
  const current = await getSubscription(user.id);
  if (current && current.provider === "stripe" && ["active", "trialing"].includes(current.status) && current.plan !== "free") {
    return json({ error: "You already have an active plan. Manage it from your billing page.", code: "already_active" }, 409);
  }

  const prices = JSON.parse(Deno.env.get("STRIPE_PRICE_IDS") ?? "{}") as Record<string, string>;
  const price = prices[`${plan}:${period}`];
  if (!price) return json({ error: "This plan is not configured yet." }, 503);

  const stripeKey = Deno.env.get("STRIPE_SECRET_KEY") ?? "";
  if (!stripeKey) return json({ error: "Payments are not configured yet." }, 503);

  // Pro is sold per seat, with a minimum of five seats.
  const quantity = plan === "pro" ? Math.max(5, Math.floor(Number(body.seats) || 5)) : 1;
  const site = Deno.env.get("SITE_URL") ?? "https://www.caribbeanledger.com";

  const form = new URLSearchParams();
  form.set("mode", "subscription");
  form.set("line_items[0][price]", price);
  form.set("line_items[0][quantity]", String(quantity));
  form.set("client_reference_id", user.id);
  if (user.email) form.set("customer_email", user.email);
  form.set("success_url", `${site}/?checkout=success`);
  form.set("cancel_url", `${site}/?checkout=cancel`);
  form.set("allow_promotion_codes", "true");
  form.set("subscription_data[metadata][user_id]", user.id);
  form.set("subscription_data[metadata][plan]", plan);
  form.set("subscription_data[metadata][period]", period);
  // The subscribe page promises a first month free on monthly Plus and Premium.
  if (period === "monthly" && plan !== "pro") {
    form.set("subscription_data[trial_period_days]", "30");
  }

  const r = await fetch("https://api.stripe.com/v1/checkout/sessions", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${stripeKey}`,
      "Content-Type": "application/x-www-form-urlencoded",
    },
    body: form.toString(),
  });
  const session = await r.json();
  if (!r.ok || !session.url) {
    console.error("stripe checkout failed", r.status, session?.error?.message);
    return json({ error: "Checkout could not start. Please try again." }, 502);
  }
  return json({ url: session.url });
});
