-- Behaviour tests for 004_notifications.sql. Run after 001 to 004 on a scratch database.
-- Expect every line to begin with PASS and no FAIL.

-- Fixtures (as the owner)
insert into employers (id,name) values ('e5e5e5e5-e5e5-4e5e-8e5e-e5e5e5e5e5e5','Notify Co');
insert into employer_members (employer_id,user_id,role) values ('e5e5e5e5-e5e5-4e5e-8e5e-e5e5e5e5e5e5','33333333-3333-3333-3333-333333333333','owner');
insert into app_admins (user_id) values ('44444444-4444-4444-4444-444444444444');
insert into profiles (user_id,full_name,email) values ('11111111-1111-1111-1111-111111111111','Seeker A','a@example.com');
insert into profiles (user_id,full_name,email) values ('22222222-2222-2222-2222-222222222222','Seeker B','b@example.com');
insert into job_alerts (user_id,email,keywords,island,frequency) values
  ('11111111-1111-1111-1111-111111111111','a@example.com','treasury, audit','Nevis','instant'),
  ('22222222-2222-2222-2222-222222222222','b@example.com','marketing','Nevis','instant');

-- A role is submitted, then approved by a reviewer
insert into jobs (id,employer_id,title,employer,loc,sector,summary,submitted_by,authorized_at,how_to_apply,contact_name,status) values
 ('d1d1d1d1-d1d1-4d1d-8d1d-d1d1d1d1d1d1','e5e5e5e5-e5e5-4e5e-8e5e-e5e5e5e5e5e5','Group Treasury Manager','Notify Co','Nevis','Finance',
  'Manage treasury operations and cash forecasting for the group.','hr@notify.example',now(),'hr@notify.example','HR','pending');
select set_config('request.jwt.claims','{"sub":"44444444-4444-4444-4444-444444444444","role":"authenticated"}',false);
set role authenticated;
update jobs set status='approved', posted_at=now(), reviewed_by='reviewer', reviewed_at=now() where id='d1d1d1d1-d1d1-4d1d-8d1d-d1d1d1d1d1d1';
reset role;
do $$ declare n int; begin
  select count(*) into n from notification_outbox where kind='alert' and to_address='a@example.com';
  if n=1 then raise notice 'PASS N1 matching instant alert emailed on approval'; else raise notice 'FAIL N1 %', n; end if;
  select count(*) into n from notification_outbox where kind='alert' and to_address='b@example.com';
  if n=0 then raise notice 'PASS N2 non-matching alert not emailed'; else raise notice 'FAIL N2 %', n; end if;
  select count(*) into n from notification_outbox where kind='alert' and body like '%CLB-%' and body like '%Group Treasury Manager%';
  if n=1 then raise notice 'PASS N3 alert names the role and its reference'; else raise notice 'FAIL N3 %', n; end if;
end $$;

-- Application and conversation
insert into job_applications (id,job_id,user_id) values ('a9a9a9a9-a9a9-4a9a-8a9a-a9a9a9a9a9a9','d1d1d1d1-d1d1-4d1d-8d1d-d1d1d1d1d1d1','11111111-1111-1111-1111-111111111111');
select set_config('request.jwt.claims','{"sub":"11111111-1111-1111-1111-111111111111","role":"authenticated"}',false);
set role authenticated;
insert into messages (application_id,sender_role,sender_id,body) values ('a9a9a9a9-a9a9-4a9a-8a9a-a9a9a9a9a9a9','seeker','11111111-1111-1111-1111-111111111111','My private note about salary expectations');
reset role;
do $$ declare n int; begin
  select count(*) into n from notification_outbox where kind='message' and to_address='hr@notify.example';
  if n=1 then raise notice 'PASS N4 candidate message tells the employer contact'; else raise notice 'FAIL N4 %', n; end if;
  select count(*) into n from notification_outbox where body like '%salary expectations%';
  if n=0 then raise notice 'PASS N5 message text never appears in any email'; else raise notice 'FAIL N5'; end if;
end $$;
select set_config('request.jwt.claims','{"sub":"33333333-3333-3333-3333-333333333333","role":"authenticated"}',false);
set role authenticated;
update job_applications set status='shortlisted' where id='a9a9a9a9-a9a9-4a9a-8a9a-a9a9a9a9a9a9';
insert into messages (application_id,sender_role,sender_id,body) values ('a9a9a9a9-a9a9-4a9a-8a9a-a9a9a9a9a9a9','employer','33333333-3333-3333-3333-333333333333','Can we speak on Tuesday?');
reset role;
do $$ declare n int; begin
  select count(*) into n from notification_outbox where kind='status' and to_address='a@example.com';
  if n=1 then raise notice 'PASS N6 shortlisting emails the seeker'; else raise notice 'FAIL N6 %', n; end if;
  select count(*) into n from notification_outbox where kind='message' and to_address='a@example.com';
  if n=1 then raise notice 'PASS N7 employer reply emails the seeker'; else raise notice 'FAIL N7 %', n; end if;
end $$;

-- Digests: a daily alert gets one digest, and a second run the same day queues nothing
insert into job_alerts (user_id,email,keywords,frequency) values ('11111111-1111-1111-1111-111111111111','a@example.com','treasury','daily');
do $$ declare n int; before int; begin
  select count(*) into before from notification_outbox where kind='alert_digest';
  n := queue_alert_digests();
  if n=1 and (select count(*) from notification_outbox where kind='alert_digest')=before+1 then
    raise notice 'PASS N8 daily digest queued once';
  else raise notice 'FAIL N8 %', n; end if;
  n := queue_alert_digests();
  if n=0 then raise notice 'PASS N9 second run the same day sends nothing'; else raise notice 'FAIL N9 %', n; end if;
end $$;
do $$ declare n int; begin
  select count(*) into n from notification_outbox where kind='alert_digest' and body like '%CLB-%';
  if n>=1 then raise notice 'PASS N10 digest lists references'; else raise notice 'FAIL N10'; end if;
end $$;
