-- =====================================================================
-- Résumé file storage (Supabase Storage). Supabase-specific: this file only
-- runs on Supabase. On another host, use that host's object storage and keep
-- the same path rule: <user id>/<file name>.
-- Run after 004_notifications.sql. Safe to run more than once.
-- =====================================================================

insert into storage.buckets (id, name, public, file_size_limit)
values ('resumes', 'resumes', false, 5242880)   -- 5 MB
on conflict (id) do nothing;

-- Each signed-in seeker may write, read, replace and delete only files in their own folder.
drop policy if exists "resume owner read" on storage.objects;
create policy "resume owner read" on storage.objects
  for select to authenticated
  using (bucket_id = 'resumes'
         and (storage.foldername(name))[1] = public.app_current_user_id()::text);

drop policy if exists "resume owner write" on storage.objects;
create policy "resume owner write" on storage.objects
  for insert to authenticated
  with check (bucket_id = 'resumes'
              and (storage.foldername(name))[1] = public.app_current_user_id()::text);

drop policy if exists "resume owner replace" on storage.objects;
create policy "resume owner replace" on storage.objects
  for update to authenticated
  using (bucket_id = 'resumes'
         and (storage.foldername(name))[1] = public.app_current_user_id()::text)
  with check (bucket_id = 'resumes'
              and (storage.foldername(name))[1] = public.app_current_user_id()::text);

drop policy if exists "resume owner delete" on storage.objects;
create policy "resume owner delete" on storage.objects
  for delete to authenticated
  using (bucket_id = 'resumes'
         and (storage.foldername(name))[1] = public.app_current_user_id()::text);
