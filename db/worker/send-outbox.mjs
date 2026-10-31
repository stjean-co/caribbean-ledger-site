// =====================================================================
// Caribbean Ledger: outbox worker
//
// Sends every queued email in notification_outbox, then marks it sent or failed.
// It is plain Node 18+ with the standard `pg` driver, so it runs on any host:
// a small VM, a container, a GitHub Action on a schedule, or a hosted cron.
// Nothing in it is specific to one vendor. Only the connection string changes.
//
// Environment:
//   DATABASE_URL    PostgreSQL connection string (use a role that can read and update the outbox)
//   RESEND_API_KEY  API key for the mail provider
//   MAIL_API_URL    optional, defaults to https://api.resend.com/emails
//   FROM_ADDRESS    sender on a verified domain, for example "Caribbean Ledger Jobs Board <jobs@caribbeanledger.com>"
//   BATCH_SIZE      optional, default 20
//
// Run once:   node db/worker/send-outbox.mjs
// Run often:  schedule it every minute or five minutes with your host's scheduler.
// =====================================================================

import pg from 'pg';
import { pathToFileURL } from 'node:url';

const {
  DATABASE_URL,
  RESEND_API_KEY,
  MAIL_API_URL = 'https://api.resend.com/emails',
  FROM_ADDRESS = 'Caribbean Ledger Jobs Board <jobs@caribbeanledger.com>',
  BATCH_SIZE = '20',
} = process.env;

if (!DATABASE_URL) throw new Error('DATABASE_URL is not set');
if (!RESEND_API_KEY) throw new Error('RESEND_API_KEY is not set');

const MAX_ATTEMPTS = 5;

async function sendOne(row) {
  const res = await fetch(MAIL_API_URL, {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${RESEND_API_KEY}`,
      'Content-Type': 'application/json',
      'Idempotency-Key': `outbox-${row.id}`,
    },
    body: JSON.stringify({
      from: FROM_ADDRESS,
      to: [row.to_address],
      reply_to: row.reply_to || undefined,
      subject: row.subject,
      text: row.body,
    }),
  });
  if (!res.ok) {
    const detail = await res.text();
    throw new Error(`mail provider ${res.status}: ${detail.slice(0, 300)}`);
  }
}

export async function drainOutbox({ client, limit = Number(BATCH_SIZE), send = sendOne } = {}) {
  const own = !client;
  const db = client || new pg.Client({ connectionString: DATABASE_URL });
  if (own) await db.connect();
  let sent = 0;
  let failed = 0;
  try {
    // Queue due daily and weekly job alert digests. Safe on every run: each alert is handled once per period.
    await db.query('select public.queue_alert_digests()');
    // Claim a batch. SKIP LOCKED lets two workers run at once without sending twice.
    await db.query('begin');
    const { rows } = await db.query(
      `select id, to_address, reply_to, subject, body, attempts
         from notification_outbox
        where status = 'queued'
        order by created_at
        limit $1
          for update skip locked`,
      [limit],
    );
    for (const row of rows) {
      try {
        await send(row);
        await db.query(
          `update notification_outbox
              set status = 'sent', sent_at = now(), attempts = attempts + 1, last_error = null
            where id = $1`,
          [row.id],
        );
        sent += 1;
      } catch (err) {
        const give_up = row.attempts + 1 >= MAX_ATTEMPTS;
        await db.query(
          `update notification_outbox
              set status = $2, attempts = attempts + 1, last_error = $3
            where id = $1`,
          [row.id, give_up ? 'failed' : 'queued', String(err.message || err).slice(0, 500)],
        );
        failed += 1;
      }
    }
    await db.query('commit');
  } catch (err) {
    await db.query('rollback').catch(() => {});
    throw err;
  } finally {
    if (own) await db.end();
  }
  return { sent, failed };
}

// Run directly from the command line.
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  drainOutbox()
    .then(({ sent, failed }) => {
      console.log(`outbox: ${sent} sent, ${failed} failed`);
    })
    .catch((err) => {
      console.error(err);
      process.exit(1);
    });
}
