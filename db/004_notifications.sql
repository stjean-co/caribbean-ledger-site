-- =====================================================================
-- Caribbean Ledger: email notifications
-- Job alerts (instant and digest), messages, and application status.
-- Run after 003_portal.sql. Safe to run more than once.
-- Every email is written to notification_outbox and sent by the worker.
-- No message text is ever put in an email; people are asked to sign in instead.
-- =====================================================================

alter table public.job_alerts add column if not exists last_sent_at timestamptz;

insert into public.app_settings (key, value)
values ('site_url', 'https://www.caribbeanledger.com/')
on conflict (key) do nothing;

-- Does a role match an alert? Keywords are comma separated and match any term.
create or replace function public.alert_matches(a public.job_alerts, j public.jobs)
returns boolean
language plpgsql
stable
as $$
declare
  haystack text := lower(coalesce(j.title,'') || ' ' || coalesce(j.summary,'') || ' ' || coalesce(j.sector,''));
  term text;
  any_term boolean := false;
begin
  if a.keywords is not null and btrim(a.keywords) <> '' then
    any_term := false;
    for term in select btrim(lower(k)) from unnest(string_to_array(a.keywords, ',')) as k loop
      if term <> '' and strpos(haystack, term) > 0 then any_term := true; end if;
    end loop;
    if not any_term then return false; end if;
  end if;
  if a.island is not null and j.loc <> a.island then return false; end if;
  if a.sector is not null and j.sector <> a.sector then return false; end if;
  return true;
end;
$$;

-- Instant alerts: one email per matching alert when a role is approved.
create or replace function public.jobs_notify_instant_alerts()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  base text;
begin
  if new.status = 'approved' and old.status is distinct from 'approved' then
    select value into base from public.app_settings where key = 'site_url';
    insert into public.notification_outbox (kind, to_address, subject, body, payload)
    select 'alert',
           a.email,
           'New role on the Caribbean Ledger Jobs Board: ' || new.title,
           concat_ws(E'\n',
             'A role matching your job alert has been approved.', '',
             'Role: ' || new.title,
             'Employer: ' || new.employer,
             'Location: ' || new.loc,
             'Sector: ' || new.sector,
             'Pay shown: ' || coalesce(new.salary, 'Not provided'),
             'Reference: ' || new.reference, '',
             'Find it on the Caribbean Ledger Jobs Board at ' || coalesce(base, '') || ' and search for the reference.', '',
             'You receive this because you set a job alert. You can change or stop alerts in your careers profile.'),
           jsonb_build_object('job_id', new.id, 'alert_id', a.id)
      from public.job_alerts a
     where a.active
       and a.frequency = 'instant'
       and public.alert_matches(a, new);
  end if;
  return new;
end;
$$;

drop trigger if exists jobs_instant_alerts on public.jobs;
create trigger jobs_instant_alerts after update of status on public.jobs
  for each row execute function public.jobs_notify_instant_alerts();

-- Digests: daily and weekly alerts. The worker calls this on every run; each alert
-- is only processed once per period, so repeated calls never send duplicates.
create or replace function public.queue_alert_digests()
returns integer
language plpgsql
security definer
set search_path = public
as $$
declare
  a public.job_alerts%rowtype;
  base text;
  cnt integer;
  listing text;
  since timestamptz;
  queued integer := 0;
begin
  select value into base from public.app_settings where key = 'site_url';
  for a in
    select * from public.job_alerts
     where active
       and frequency in ('daily','weekly')
       and (last_sent_at is null
            or last_sent_at < now() - case when frequency = 'daily' then interval '1 day' else interval '7 days' end)
  loop
    since := coalesce(a.last_sent_at, now() - interval '7 days');
    select count(*), string_agg(
             j.title || ' at ' || j.employer || ' (' || j.loc || ', ' || j.reference || ')',
             E'\n' order by j.posted_at)
      into cnt, listing
      from public.jobs j
     where j.status = 'approved'
       and j.posted_at > since
       and public.alert_matches(a, j);

    if cnt > 0 then
      insert into public.notification_outbox (kind, to_address, subject, body, payload)
      values ('alert_digest', a.email,
              'Your ' || a.frequency || ' job alert: ' || cnt || ' new role' || case when cnt = 1 then '' else 's' end,
              concat_ws(E'\n',
                'New roles matching your job alert on the Caribbean Ledger Jobs Board:', '',
                listing, '',
                'Search for the reference on the board at ' || coalesce(base, '') || '.', '',
                'You receive this because you set a job alert. You can change or stop alerts in your careers profile.'),
              jsonb_build_object('alert_id', a.id, 'count', cnt));
      queued := queued + 1;
    end if;

    update public.job_alerts set last_sent_at = now() where id = a.id;
  end loop;
  return queued;
end;
$$;

-- Messages: tell the other party that something is waiting. No message text in the email.
create or replace function public.messages_notify()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  app public.job_applications%rowtype;
  j public.jobs%rowtype;
  to_addr text;
  subj text;
  body text;
begin
  select * into app from public.job_applications where id = new.application_id;
  select * into j from public.jobs where id = app.job_id;

  if new.sender_role = 'employer' then
    select p.email into to_addr from public.profiles p where p.user_id = app.user_id;
    subj := 'New message about ' || j.title;
    body := 'An employer has replied to your application for ' || j.title || ' (' || j.reference || '). Sign in to the Caribbean Ledger Careers page to read the message.';
  elsif new.sender_role = 'ledger' then
    select p.email into to_addr from public.profiles p where p.user_id = app.user_id;
    subj := 'New message from the Ledger about ' || j.title;
    body := 'The Caribbean Ledger careers desk has sent you a message about your application for ' || j.title || ' (' || j.reference || '). Sign in to read it.';
  else
    to_addr := j.submitted_by;
    subj := 'A candidate has written to you about ' || j.title;
    body := 'A candidate has sent you a message about ' || j.title || ' (' || j.reference || '). Sign in to your employer inbox to read and reply.';
  end if;

  if to_addr is not null then
    insert into public.notification_outbox (kind, to_address, subject, body, payload)
    values ('message', to_addr, subj, body, jsonb_build_object('application_id', app.id));
  end if;
  return new;
end;
$$;

drop trigger if exists messages_notify on public.messages;
create trigger messages_notify after insert on public.messages
  for each row execute function public.messages_notify();

-- Application status: tell the seeker when they are shortlisted or declined.
create or replace function public.applications_notify_status()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  j public.jobs%rowtype;
  to_addr text;
begin
  if new.status in ('shortlisted','declined') and new.status is distinct from old.status then
    select * into j from public.jobs where id = new.job_id;
    select p.email into to_addr from public.profiles p where p.user_id = new.user_id;
    if to_addr is not null then
      insert into public.notification_outbox (kind, to_address, subject, body, payload)
      values ('status', to_addr,
              'Update on your application for ' || j.title,
              case when new.status = 'shortlisted'
                   then 'Good news: your application for ' || j.title || ' (' || j.reference || ') has been shortlisted. Sign in to the Careers page for the next steps.'
                   else 'Thank you for applying for ' || j.title || ' (' || j.reference || '). The employer has chosen not to take your application further. Keep exploring the board for other roles.'
              end,
              jsonb_build_object('application_id', new.id, 'status', new.status));
    end if;
  end if;
  return new;
end;
$$;

drop trigger if exists applications_notify_status on public.job_applications;
create trigger applications_notify_status after update of status on public.job_applications
  for each row execute function public.applications_notify_status();

-- Helpers run by the Ledger's functions only, never by the public API.
revoke execute on function public.alert_matches(public.job_alerts, public.jobs) from public, anon, authenticated;
revoke execute on function public.jobs_notify_instant_alerts() from public, anon, authenticated;
revoke execute on function public.queue_alert_digests() from public, anon, authenticated;
revoke execute on function public.messages_notify() from public, anon, authenticated;
revoke execute on function public.applications_notify_status() from public, anon, authenticated;
