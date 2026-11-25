-- =====================================================================
-- Behaviour checks for 013_member_ledger.sql
-- Run on a scratch database after 001 to 004 and 013.
-- Prints one PASS or FAIL line per check.
-- =====================================================================

do $$
declare
  n int;
  rls boolean;
begin
  -- 1. Table exists with row level security on.
  select relrowsecurity into rls from pg_class where oid = 'public.member_ledger'::regclass;
  if rls then raise notice 'PASS rls is enabled on member_ledger';
  else raise notice 'FAIL rls is not enabled on member_ledger'; end if;

  -- 2. Three owner policies exist and none is for anon.
  select count(*) into n from pg_policies
   where schemaname = 'public' and tablename = 'member_ledger'
     and roles @> array['authenticated']::name[];
  if n = 3 then raise notice 'PASS three owner policies for authenticated';
  else raise notice 'FAIL expected 3 owner policies, found %', n; end if;

  select count(*) into n from pg_policies
   where schemaname = 'public' and tablename = 'member_ledger'
     and roles @> array['anon']::name[];
  if n = 0 then raise notice 'PASS no policy for anon';
  else raise notice 'FAIL anon has % policy(ies) on member_ledger', n; end if;

  -- 3. Anon has no table privileges.
  if not has_table_privilege('anon', 'public.member_ledger', 'select')
     and not has_table_privilege('anon', 'public.member_ledger', 'insert')
     and not has_table_privilege('anon', 'public.member_ledger', 'update')
  then raise notice 'PASS anon has no privileges on member_ledger';
  else raise notice 'FAIL anon has privileges on member_ledger'; end if;

  -- 4. Authenticated cannot delete.
  if not has_table_privilege('authenticated', 'public.member_ledger', 'delete')
  then raise notice 'PASS authenticated cannot delete member_ledger rows';
  else raise notice 'FAIL authenticated can delete member_ledger rows'; end if;

  -- 5. Non-object data is refused.
  begin
    insert into public.member_ledger (user_id, data)
    values ('00000000-0000-0000-0000-000000000001', '[1,2,3]'::jsonb);
    raise notice 'FAIL a non-object data value was accepted';
  exception when check_violation then
    raise notice 'PASS non-object data is refused';
  end;
end
$$;
