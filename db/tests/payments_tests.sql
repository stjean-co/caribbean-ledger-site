-- Behaviour tests for 006_payments.sql. Run on a scratch database after 001 to 004 and 006.
\set ON_ERROR_STOP 0
create or replace function pg_temp.check(label text, ok boolean) returns void language plpgsql as $$
begin
  raise notice '% %', case when ok then 'PASS' else 'FAIL' end, label;
end $$;

insert into public.subscriptions (user_id, plan, status, provider, current_period_end)
values ('11111111-1111-1111-1111-111111111111','plus','active','manual', now() + interval '30 days')
on conflict (user_id) do nothing;
insert into public.subscriptions (user_id, plan, status, provider, current_period_end)
values ('22222222-2222-2222-2222-222222222222','premium','active','manual', now() - interval '1 day')
on conflict (user_id) do nothing;
insert into public.subscriptions (user_id, plan, status, provider)
values ('33333333-3333-3333-3333-333333333333','pro','canceled','manual')
on conflict (user_id) do nothing;

-- Member A: active Plus, period not ended
set role authenticated;
select set_config('request.jwt.claims', '{"sub":"11111111-1111-1111-1111-111111111111","role":"authenticated"}', false);
select pg_temp.check('A (active plus) sees plus', public.app_current_plan() = 'plus');
select pg_temp.check('A sees exactly one own subscription row',
  (select count(*) from public.subscriptions) = 1);
do $$ begin
  begin
    insert into public.subscriptions (user_id, plan) values ('44444444-4444-4444-4444-444444444444','pro');
    raise notice 'FAIL A inserted a subscription';
  exception when insufficient_privilege then
    raise notice 'PASS A insert is refused';
  end;
end $$;
do $$ begin
  begin
    update public.subscriptions set plan = 'pro';
    raise notice 'FAIL A updated own plan';
  exception when insufficient_privilege then
    raise notice 'PASS A cannot upgrade own plan';
  end;
end $$;

-- Member B: active row whose period has ended, so Free
select set_config('request.jwt.claims', '{"sub":"22222222-2222-2222-2222-222222222222","role":"authenticated"}', false);
select pg_temp.check('B (expired premium) is free', public.app_current_plan() = 'free');

-- Member C: canceled, so Free
select set_config('request.jwt.claims', '{"sub":"33333333-3333-3333-3333-333333333333","role":"authenticated"}', false);
select pg_temp.check('C (canceled pro) is free', public.app_current_plan() = 'free');

-- A new member with no row, so Free
select set_config('request.jwt.claims', '{"sub":"55555555-5555-5555-5555-555555555555","role":"authenticated"}', false);
select pg_temp.check('new member with no row is free', public.app_current_plan() = 'free');

-- Signed out, so Free
reset role;
set role anon;
select set_config('request.jwt.claims', '', false);
do $$ begin
  begin
    perform 1 from public.subscriptions limit 1;
    raise notice 'FAIL anon can read subscriptions';
  exception when insufficient_privilege then
    raise notice 'PASS anon cannot read subscriptions';
  end;
end $$;
reset role;

-- A subscription that is active with no period end counts as active
insert into public.subscriptions (user_id, plan, status, provider)
values ('66666666-6666-6666-6666-666666666666','premium','active','manual')
on conflict (user_id) do nothing;
set role authenticated;
select set_config('request.jwt.claims', '{"sub":"66666666-6666-6666-6666-666666666666","role":"authenticated"}', false);
select pg_temp.check('active with no period end counts as premium', public.app_current_plan() = 'premium');
reset role;
