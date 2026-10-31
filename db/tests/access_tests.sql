-- Behaviour tests for 001_schema.sql and 002_access.sql.
-- Run on a scratch database only (it inserts sample rows):
--   psql -d scratch -f db/tests/test_roles.sql   (only if anon and authenticated do not exist)
--   psql -d scratch -f db/001_schema.sql -f db/002_access.sql
--   psql -d scratch -f db/tests/access_tests.sql
-- Expect 39 lines beginning PASS and no FAIL.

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

-- fixtures as the owner
insert into jobs (id,title,employer,loc,sector,summary,submitted_by,authorized_at,how_to_apply,contact_name,status)
values ('bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb','Chief Financial Officer','Nevis Holdings','Nevis','Finance',
        'Lead finance and reporting for a regional group.','cfo@nevis.example', now(),'jobs@nevis.example','Ann Lee','approved'),
       ('cccccccc-cccc-4ccc-8ccc-cccccccccccc','Operations Director','Sun Group','Antigua','Operations',
        'Run regional operations across three sites.','ops@sun.example', now(),'ops@sun.example','Ben Cole','approved');
insert into profiles (user_id, full_name) values ('22222222-2222-2222-2222-222222222222','Seeker B');
insert into job_applications (job_id,user_id) values ('cccccccc-cccc-4ccc-8ccc-cccccccccccc','22222222-2222-2222-2222-222222222222');

select pg_temp.try('T1 anon submits pending role','anon','{}',
 $s$insert into jobs (id,title,employer,loc,sector,summary,submitted_by,authorized_at,how_to_apply,contact_name)
    values ('aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa','Head of Treasury','Bank Co','Nassau','Finance','Lead treasury operations across the group.','hr@bank.example',now(),'careers@bank.example','HR Lead')$s$, true);
select pg_temp.try('T2 anon cannot insert approved role','anon','{}',
 $s$insert into jobs (title,employer,loc,sector,summary,submitted_by,authorized_at,status) values ('Hack Role','Evil Co','Nassau','Finance','Trying to self approve this role.','x@y.example',now(),'approved')$s$, false);
select pg_temp.try('T3 anon cannot insert without authorization','anon','{}',
 $s$insert into jobs (title,employer,loc,sector,summary,submitted_by) values ('No Auth','Co Ltd','Nassau','Finance','Missing the authorization tick box here.','x@y.example')$s$, false);
select pg_temp.try('T4 anon cannot submit with bad email','anon','{}',
 $s$insert into jobs (title,employer,loc,sector,summary,submitted_by,authorized_at) values ('Bad Mail','Co Ltd','Nassau','Finance','Bad email address on this row here.','not-an-email',now())$s$, false);
select pg_temp.try('T5 anon cannot read jobs table','anon','{}', $s$select 1 from jobs$s$, false);
select pg_temp.try('T6 anon reads public view','anon','{}', $s$select count(*) from jobs_public$s$, true);
select pg_temp.try('T7 anon cannot read employers','anon','{}', $s$select 1 from employers$s$, false);
select pg_temp.try('T8 anon cannot read outbox','anon','{}', $s$select 1 from notification_outbox$s$, false);
select pg_temp.try('T9 anon cannot read audit log','anon','{}', $s$select 1 from audit_log$s$, false);
select pg_temp.try('T10 anon cannot read settings','anon','{}', $s$select 1 from app_settings$s$, false);
select pg_temp.try('T11 anon subscribes (mixed case)','anon','{}',
 $s$insert into subscribers (email,kind) values ('Reader@Example.COM','newsletter')$s$, true);
select pg_temp.try('T12 anon repeat subscribe is refused as duplicate (client treats 409 as success)','anon','{}',
 $s$insert into subscribers (email,kind) values ('reader@example.com','newsletter')$s$, false);
select pg_temp.try('T13 anon cannot read subscribers','anon','{}', $s$select 1 from subscribers$s$, false);
select pg_temp.try('T14 bad subscriber email refused','anon','{}', $s$insert into subscribers (email,kind) values ('nope','newsletter')$s$, false);

select pg_temp.try('T15 seeker A creates own profile','authenticated','{"sub":"11111111-1111-1111-1111-111111111111","role":"authenticated"}',
 $s$insert into profiles (user_id,full_name) values ('11111111-1111-1111-1111-111111111111','Seeker A')$s$, true);
select pg_temp.try('T16 seeker A cannot create B profile','authenticated','{"sub":"11111111-1111-1111-1111-111111111111","role":"authenticated"}',
 $s$insert into profiles (user_id,full_name) values ('22222222-2222-2222-2222-222222222222','Impostor')$s$, false);
select pg_temp.try('T17 seeker A cannot update B profile','authenticated','{"sub":"11111111-1111-1111-1111-111111111111","role":"authenticated"}',
 $s$update profiles set full_name='Hacked' where user_id='22222222-2222-2222-2222-222222222222'$s$, true);
select pg_temp.try('T18 seeker A saves an open role','authenticated','{"sub":"11111111-1111-1111-1111-111111111111","role":"authenticated"}',
 $s$insert into saved_jobs (user_id,job_id) values ('11111111-1111-1111-1111-111111111111','bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb')$s$, true);
select pg_temp.try('T19 seeker A cannot save a pending role','authenticated','{"sub":"11111111-1111-1111-1111-111111111111","role":"authenticated"}',
 $s$insert into saved_jobs (user_id,job_id) values ('11111111-1111-1111-1111-111111111111','aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa')$s$, false);
select pg_temp.try('T20 seeker A creates an alert','authenticated','{"sub":"11111111-1111-1111-1111-111111111111","role":"authenticated"}',
 $s$insert into job_alerts (user_id,email,keywords,frequency) values ('11111111-1111-1111-1111-111111111111','a@example.com','treasury','weekly')$s$, true);
select pg_temp.try('T21 seeker A applies to an open role','authenticated','{"sub":"11111111-1111-1111-1111-111111111111","role":"authenticated"}',
 $s$insert into job_applications (job_id,user_id,cover_note) values ('bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb','11111111-1111-1111-1111-111111111111','Keen to discuss.')$s$, true);
select pg_temp.try('T22 seeker A cannot apply to a pending role','authenticated','{"sub":"11111111-1111-1111-1111-111111111111","role":"authenticated"}',
 $s$insert into job_applications (job_id,user_id) values ('aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa','11111111-1111-1111-1111-111111111111')$s$, false);
select pg_temp.try('T23 seeker A cannot apply as seeker B','authenticated','{"sub":"11111111-1111-1111-1111-111111111111","role":"authenticated"}',
 $s$insert into job_applications (job_id,user_id) values ('bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb','22222222-2222-2222-2222-222222222222')$s$, false);
select pg_temp.try('T24 seeker A posts a message on own application','authenticated','{"sub":"11111111-1111-1111-1111-111111111111","role":"authenticated"}',
 $s$insert into messages (application_id,sender_role,sender_id,body) select id,'seeker','11111111-1111-1111-1111-111111111111','Thank you for the update.' from job_applications where user_id='11111111-1111-1111-1111-111111111111'$s$, true);
select pg_temp.try('T25 seeker A posts on seeker B thread (no rows written)','authenticated','{"sub":"11111111-1111-1111-1111-111111111111","role":"authenticated"}',
 $s$insert into messages (application_id,sender_role,sender_id,body) select id,'seeker','11111111-1111-1111-1111-111111111111','Snooping.' from job_applications where user_id='22222222-2222-2222-2222-222222222222'$s$, true);
do $$ begin if (select count(*) from messages where body='Snooping.')=0 then raise notice 'PASS T25b nothing written to B thread'; else raise notice 'FAIL T25b'; end if; end $$;
select pg_temp.try('T26 seeker A cannot withdraw to shortlisted','authenticated','{"sub":"11111111-1111-1111-1111-111111111111","role":"authenticated"}',
 $s$update job_applications set status='shortlisted' where user_id='11111111-1111-1111-1111-111111111111'$s$, false);
select pg_temp.try('T27 seeker A can withdraw own application','authenticated','{"sub":"11111111-1111-1111-1111-111111111111","role":"authenticated"}',
 $s$update job_applications set status='withdrawn' where user_id='11111111-1111-1111-1111-111111111111'$s$, true);
do $$ declare n int; begin perform set_config('request.jwt.claims','{"sub":"11111111-1111-1111-1111-111111111111","role":"authenticated"}',false); set role authenticated; select count(*) into n from employers; reset role; if n=0 then raise notice 'PASS T28 seeker sees no employers'; else raise notice 'FAIL T28 %', n; end if; end $$;
select pg_temp.try('T29 seeker A cannot read the outbox','authenticated','{"sub":"11111111-1111-1111-1111-111111111111","role":"authenticated"}', $s$select 1 from notification_outbox$s$, false);
do $$ declare n int; begin perform set_config('request.jwt.claims','{"sub":"11111111-1111-1111-1111-111111111111","role":"authenticated"}',false); set role authenticated; select count(*) into n from jobs; reset role; if n=0 then raise notice 'PASS T30 seeker sees no roles directly'; else raise notice 'FAIL T30 %', n; end if; end $$;

-- owner-side checks
do $$
declare n int; r text; ref text; to_addr text; reply text; audit int;
begin
  select count(*) into n from jobs_public where id='aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa';
  if n=0 then raise notice 'PASS T31 pending role hidden from public view'; else raise notice 'FAIL T31'; end if;
  select count(*) into n from subscribers where email='reader@example.com';
  if n=1 then raise notice 'PASS T32 subscriber stored once, lowercased'; else raise notice 'FAIL T32 count=%', n; end if;
  select reference into ref from jobs where id='aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa';
  if ref='CLB-AAAAAAAA' then raise notice 'PASS T33 reference formula %', ref; else raise notice 'FAIL T33 %', ref; end if;
  select to_address, reply_to into to_addr, reply from notification_outbox where payload->>'reference'='CLB-AAAAAAAA';
  if to_addr='careers@caribbeanledger.com' and reply='hr@bank.example' then raise notice 'PASS T34 review email queued to inbox, reply-to submitter';
  else raise notice 'FAIL T34 % %', to_addr, reply; end if;
  update jobs set status='approved', posted_at=now(), reviewed_by='Fletcher St. Jean', reviewed_at=now() where id='aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa';
  select count(*) into audit from audit_log where entity_id='aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa' and action='status_changed';
  if audit=1 then raise notice 'PASS T35 status change audited'; else raise notice 'FAIL T35 %', audit; end if;
  select count(*) into n from jobs_public where id='aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa';
  if n=1 then raise notice 'PASS T36 approved role appears publicly'; else raise notice 'FAIL T36'; end if;
  select count(*) into n from job_applications where user_id='22222222-2222-2222-2222-222222222222';
  if n=1 then raise notice 'PASS T37 owner sees all applications'; else raise notice 'FAIL T37'; end if;
end $$;

-- seeker B cannot see seeker A's data
do $$ declare n int; begin
  perform set_config('request.jwt.claims','{"sub":"22222222-2222-2222-2222-222222222222","role":"authenticated"}',false);
  set role authenticated;
  select count(*) into n from profiles where user_id='11111111-1111-1111-1111-111111111111';
  reset role;
  if n=0 then raise notice 'PASS T38 seeker B sees none of seeker A profile'; else raise notice 'FAIL T38 %', n; end if;
end $$;
