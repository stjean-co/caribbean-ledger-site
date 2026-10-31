-- Behaviour tests for 003_portal.sql. Run after 001, 002 and 003 on a scratch database.
-- Expect every line to begin with PASS and no FAIL.

create or replace function pg_temp.try(name text, role_name text, claims text, stmt text, expect_ok boolean)
returns void language plpgsql as $$
declare ok boolean := true; err text;
begin
  perform set_config('request.jwt.claims', coalesce(claims,''), false);
  execute format('set role %I', role_name);
  begin
    execute stmt;
  exception when others then ok := false; err := sqlerrm;
  end;
  execute 'reset role';
  if ok = expect_ok then raise notice 'PASS %', name;
  else raise notice 'FAIL % (ok=%, err=%)', name, ok, err; end if;
end $$;

-- Fixtures (as the owner)
insert into employers (id, name) values
  ('e1e1e1e1-e1e1-4e1e-8e1e-e1e1e1e1e1e1', 'Nevis Holdings'),
  ('e2e2e2e2-e2e2-4e2e-8e2e-e2e2e2e2e2e2', 'Other Group');
insert into employer_members (employer_id, user_id, role) values
  ('e1e1e1e1-e1e1-4e1e-8e1e-e1e1e1e1e1e1', '33333333-3333-3333-3333-333333333333', 'owner');
insert into app_admins (user_id) values ('44444444-4444-4444-4444-444444444444');
insert into jobs (id, employer_id, title, employer, loc, sector, summary, submitted_by, authorized_at, how_to_apply, contact_name, status) values
  ('f1f1f1f1-f1f1-4f1f-8f1f-f1f1f1f1f1f1', 'e1e1e1e1-e1e1-4e1e-8e1e-e1e1e1e1e1e1', 'Chief Financial Officer', 'Nevis Holdings', 'Nevis', 'Finance',
   'Lead finance and reporting for a regional group.', 'cfo@nevis.example', now(), 'jobs@nevis.example', 'Ann Lee', 'pending'),
  ('f2f2f2f2-f2f2-4f2f-8f2f-f2f2f2f2f2f2', 'e1e1e1e1-e1e1-4e1e-8e1e-e1e1e1e1e1e1', 'Operations Director', 'Nevis Holdings', 'Nevis', 'Operations',
   'Run regional operations across three sites.', 'ops@nevis.example', now(), 'ops@nevis.example', 'Ben Cole', 'approved');
insert into job_applications (id, job_id, user_id) values
  ('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1', 'f2f2f2f2-f2f2-4f2f-8f2f-f2f2f2f2f2f2', '11111111-1111-1111-1111-111111111111');
insert into profiles (user_id, full_name) values ('11111111-1111-1111-1111-111111111111', 'Seeker A');

-- Employer member (33...) sees the org's roles, including pending ones
select pg_temp.try('P1 employer member reads own pending role', 'authenticated',
  '{"sub":"33333333-3333-3333-3333-333333333333","role":"authenticated"}',
  $s$select 1 from jobs where id='f1f1f1f1-f1f1-4f1f-8f1f-f1f1f1f1f1f1'$s$, true);
do $$ declare n int; begin
  perform set_config('request.jwt.claims','{"sub":"55555555-5555-5555-5555-555555555555","role":"authenticated"}',false);
  set role authenticated; select count(*) into n from jobs where id='f1f1f1f1-f1f1-4f1f-8f1f-f1f1f1f1f1f1'; reset role;
  if n=0 then raise notice 'PASS P2 non-member sees no pending role'; else raise notice 'FAIL P2 %', n; end if;
end $$;
select pg_temp.try('P3 employer member reads applications to own roles', 'authenticated',
  '{"sub":"33333333-3333-3333-3333-333333333333","role":"authenticated"}',
  $s$select 1 from job_applications where id='a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1'$s$, true);
do $$ declare n int; begin
  perform set_config('request.jwt.claims','{"sub":"33333333-3333-3333-3333-333333333333","role":"authenticated"}',false);
  set role authenticated; select count(*) into n from job_applications; reset role;
  if n=1 then raise notice 'PASS P3b employer sees exactly the application to its role'; else raise notice 'FAIL P3b %', n; end if;
end $$;
select pg_temp.try('P4 employer moves application to shortlisted', 'authenticated',
  '{"sub":"33333333-3333-3333-3333-333333333333","role":"authenticated"}',
  $s$update job_applications set status='shortlisted' where id='a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1'$s$, true);
select pg_temp.try('P5 employer cannot withdraw an application', 'authenticated',
  '{"sub":"33333333-3333-3333-3333-333333333333","role":"authenticated"}',
  $s$update job_applications set status='withdrawn' where id='a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1'$s$, false);
select pg_temp.try('P6 non-member employer cannot message the thread', 'authenticated',
  '{"sub":"55555555-5555-5555-5555-555555555555","role":"authenticated"}',
  $s$insert into messages (application_id,sender_role,sender_id,body) values ('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1','employer','55555555-5555-5555-5555-555555555555','Hello')$s$, false);
select pg_temp.try('P7 member employer messages the seeker', 'authenticated',
  '{"sub":"33333333-3333-3333-3333-333333333333","role":"authenticated"}',
  $s$insert into messages (application_id,sender_role,sender_id,body) values ('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1','employer','33333333-3333-3333-3333-333333333333','Thank you for applying.')$s$, true);
select pg_temp.try('P8 employer cannot post as the Ledger', 'authenticated',
  '{"sub":"33333333-3333-3333-3333-333333333333","role":"authenticated"}',
  $s$insert into messages (application_id,sender_role,sender_id,body) values ('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1','ledger','33333333-3333-3333-3333-333333333333','Pretending')$s$, false);
select pg_temp.try('P9 seeker reads the thread, including the employer reply', 'authenticated',
  '{"sub":"11111111-1111-1111-1111-111111111111","role":"authenticated"}',
  $s$select 1 from messages where application_id='a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1' having count(*)=1$s$, true);
do $$ declare n int; begin
  perform set_config('request.jwt.claims','{"sub":"11111111-1111-1111-1111-111111111111","role":"authenticated"}',false);
  set role authenticated; select count(*) into n from messages where application_id='a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1'; reset role;
  if n=1 then raise notice 'PASS P9b seeker sees the employer message'; else raise notice 'FAIL P9b %', n; end if;
end $$;
select pg_temp.try('P10 member employer reads the applicant profile', 'authenticated',
  '{"sub":"33333333-3333-3333-3333-333333333333","role":"authenticated"}',
  $s$select 1 from profiles where user_id='11111111-1111-1111-1111-111111111111' having count(*)=1$s$, true);
do $$ declare n int; begin
  perform set_config('request.jwt.claims','{"sub":"55555555-5555-5555-5555-555555555555","role":"authenticated"}',false);
  set role authenticated; select count(*) into n from profiles where user_id='11111111-1111-1111-1111-111111111111'; reset role;
  if n=0 then raise notice 'PASS P11 non-member employer cannot read the applicant profile'; else raise notice 'FAIL P11 %', n; end if;
end $$;
select pg_temp.try('P12 employer cannot approve its own role', 'authenticated',
  '{"sub":"33333333-3333-3333-3333-333333333333","role":"authenticated"}',
  $s$update jobs set status='approved', posted_at=now() where id='f1f1f1f1-f1f1-4f1f-8f1f-f1f1f1f1f1f1'$s$, true);
do $$ declare s text; begin
  select status into s from jobs where id='f1f1f1f1-f1f1-4f1f-8f1f-f1f1f1f1f1f1';
  if s='pending' then raise notice 'PASS P12b employer approval silently had no effect'; else raise notice 'FAIL P12b %', s; end if;
end $$;
select pg_temp.try('P13 reviewer approves a pending role', 'authenticated',
  '{"sub":"44444444-4444-4444-4444-444444444444","role":"authenticated"}',
  $s$update jobs set status='approved', posted_at=now(), reviewed_by='reviewer', reviewed_at=now() where id='f1f1f1f1-f1f1-4f1f-8f1f-f1f1f1f1f1f1'$s$, true);
do $$ declare n int; begin
  select count(*) into n from jobs_public where id='f1f1f1f1-f1f1-4f1f-8f1f-f1f1f1f1f1f1';
  if n=1 then raise notice 'PASS P13b approved role now public'; else raise notice 'FAIL P13b'; end if;
  select count(*) into n from audit_log where entity_id='f1f1f1f1-f1f1-4f1f-8f1f-f1f1f1f1f1f1' and action='status_changed';
  if n=1 then raise notice 'PASS P13c reviewer action audited'; else raise notice 'FAIL P13c %', n; end if;
end $$;
select pg_temp.try('P14 reviewer posts as the Ledger', 'authenticated',
  '{"sub":"44444444-4444-4444-4444-444444444444","role":"authenticated"}',
  $s$insert into messages (application_id,sender_role,sender_id,body) values ('a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1','ledger','44444444-4444-4444-4444-444444444444','Your application is with the employer.')$s$, true);
select pg_temp.try('P15 seeker cannot read the admin list', 'authenticated',
  '{"sub":"11111111-1111-1111-1111-111111111111","role":"authenticated"}',
  $s$select 1 from app_admins$s$, false);
select pg_temp.try('P16 seeker cannot read memberships of others', 'authenticated',
  '{"sub":"11111111-1111-1111-1111-111111111111","role":"authenticated"}',
  $s$select 1 from employer_members$s$, true);
do $$ declare n int; begin
  perform set_config('request.jwt.claims','{"sub":"33333333-3333-3333-3333-333333333333","role":"authenticated"}',false);
  set role authenticated; select count(*) into n from employers; reset role;
  if n=1 then raise notice 'PASS P17 member sees only own employer'; else raise notice 'FAIL P17 %', n; end if;
end $$;
select pg_temp.try('P18 seeker saves the profile with an upsert', 'authenticated',
  '{"sub":"11111111-1111-1111-1111-111111111111","role":"authenticated"}',
  $s$insert into profiles (user_id, full_name, headline, island, sectors, summary, years, link, cv_text)
     values ('11111111-1111-1111-1111-111111111111','Seeker A','Controller','Nevis','Finance','Summary','6-10 years','https://example.com','CV text')
     on conflict (user_id) do update set full_name=excluded.full_name, headline=excluded.headline, island=excluded.island,
       sectors=excluded.sectors, summary=excluded.summary, years=excluded.years, link=excluded.link, cv_text=excluded.cv_text$s$, true);
select pg_temp.try('P19 seeker cannot save a profile for someone else', 'authenticated',
  '{"sub":"11111111-1111-1111-1111-111111111111","role":"authenticated"}',
  $s$insert into profiles (user_id, full_name) values ('22222222-2222-2222-2222-222222222222','Impostor')
     on conflict (user_id) do update set full_name=excluded.full_name$s$, false);
select pg_temp.try('P20 seeker creates a job alert', 'authenticated',
  '{"sub":"11111111-1111-1111-1111-111111111111","role":"authenticated"}',
  $s$insert into job_alerts (user_id,email,keywords,island,sector,frequency) values ('11111111-1111-1111-1111-111111111111','a@example.com','treasury','Nevis','Finance','weekly')$s$, true);
select pg_temp.try('P21 seeker cannot read another user''s alerts', 'authenticated',
  '{"sub":"22222222-2222-2222-2222-222222222222","role":"authenticated"}',
  $s$select 1 from job_alerts where user_id='11111111-1111-1111-1111-111111111111' having count(*)>0$s$, true);
do $$ declare n int; begin
  perform set_config('request.jwt.claims','{"sub":"22222222-2222-2222-2222-222222222222","role":"authenticated"}',false);
  set role authenticated; select count(*) into n from job_alerts where user_id='11111111-1111-1111-1111-111111111111'; reset role;
  if n=0 then raise notice 'PASS P21b other seekers see no alerts'; else raise notice 'FAIL P21b %', n; end if;
end $$;

do $$ declare n int; begin
  perform set_config('request.jwt.claims','{"sub":"11111111-1111-1111-1111-111111111111","role":"authenticated"}',false);
  set role authenticated; select count(*) into n from messages where application_id='a1a1a1a1-a1a1-4a1a-8a1a-a1a1a1a1a1a1'; reset role;
  if n=2 then raise notice 'PASS P22 seeker sees the Ledger message after review'; else raise notice 'FAIL P22 %', n; end if;
end $$;
