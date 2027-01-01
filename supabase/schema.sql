-- Safe to run more than once. Supabase: SQL Editor > New query > paste the CONTENTS of this file > Run.
--
-- Access model: no self-service. A student has one or two login emails (any provider), same password for both.
-- (Earlier note: no emails are sent.) An admin adds each student with an assigned password.
-- Sign-up only succeeds when the password typed matches the one on the class list (checked in the
-- database against the hash), so only the student who was given the password can create the login.

create extension if not exists pgcrypto with schema extensions;

create table if not exists public.admins (
  email            text primary key check (email = lower(email)),
  name             text not null,
  initial_password text            -- set by hand in SQL, never committed to the repo
);
alter table public.admins add column if not exists initial_password text;
-- Admin rows live in supabase/admin_seed.sql (git-ignored; this repo is public).

-- Co-teachers: can open every subject, but have no admin access and see no student data.
create table if not exists public.teachers (
  email    text primary key check (email = lower(email)),
  name     text not null,
  password text not null
);
alter table public.teachers enable row level security;

-- Schools (v8): a school licence covers some subjects at one tier, for a number of student seats, until an end date.
-- Its teachers add and remove their own students (up to the seat limit) and see only their own school's progress.
create table if not exists public.schools (
  id         text primary key check (id ~ '^[a-z0-9-]+$'),
  name       text not null,
  products   text[] not null default '{}',   -- any of: ig-econ, ig-cs, a-econ, a-cs
  tier       text not null default 'full' check (tier in ('free', 'basic', 'full', 'vip')),
  seats      int not null default 30 check (seats >= 0),
  expires_at timestamptz,                    -- null = no end date
  note       text,
  created_at timestamptz not null default now()
);
alter table public.schools add column if not exists kind text not null default 'school';  -- 'school' or 'tutor': a label for the admin list and pricing; access works the same
alter table public.schools drop constraint if exists schools_kind_check;
alter table public.schools add constraint schools_kind_check check (kind in ('school', 'tutor'));
-- v10: per-subject seats. per_subject=false keeps the old behaviour (seats = total students, each gets every subject).
-- per_subject=true: seats is the cap for each subject (seat_limits overrides it per subject) and a student only holds the subjects their teacher picked.
alter table public.schools add column if not exists per_subject boolean not null default false;
alter table public.schools add column if not exists seat_limits jsonb;
-- v13: what a licence gives its students. student_tier is the lesson tier for students (null = the licence tier); a Teacher plan
-- sets it to 'free', so students linked to a teacher open lessons through their own plan. student_tests lets linked students take
-- topic tests and assessments whatever their own tier.
alter table public.schools add column if not exists student_tier text;
alter table public.schools drop constraint if exists schools_student_tier_check;
alter table public.schools add constraint schools_student_tier_check check (student_tier is null or student_tier in ('free', 'basic', 'full', 'vip'));
alter table public.schools add column if not exists student_tests boolean not null default false;
alter table public.schools enable row level security;
create table if not exists public.school_teachers (
  email     text primary key check (email = lower(email)),
  school_id text not null references public.schools (id) on delete cascade,
  name      text not null,
  password  text not null
);
alter table public.school_teachers enable row level security;

create table if not exists public.profiles (
  email        text primary key check (email = lower(email)),
  name         text not null,
  subjects     text[] not null default '{}',   -- any of: ig-econ, ig-cs, a-econ, a-cs
  password     text not null default '',       -- assigned password, visible to admins only
  created_at   timestamptz not null default now(),
  signed_up_at timestamptz,
  last_seen    timestamptz
);
-- v3: any email address allowed, plus an optional second login email.
alter table public.profiles drop constraint if exists profiles_email_check;
alter table public.profiles drop constraint if exists profiles_email_lower;
alter table public.profiles add constraint profiles_email_lower check (email = lower(email));
alter table public.profiles add column if not exists email2 text;
alter table public.profiles drop constraint if exists profiles_email2_check;
alter table public.profiles add constraint profiles_email2_check check (email2 is null or (email2 = lower(email2) and email2 <> email));
create unique index if not exists profiles_email2_key on public.profiles (email2) where email2 is not null;
alter table public.profiles add column if not exists password text not null default '';
alter table public.profiles add column if not exists classes text[] not null default '{}';    -- ig1-cs, ig2-cs, a-cs, ig2-econ, a-econ
alter table public.profiles add column if not exists requested text[] not null default '{}';  -- subjects awaiting approval
alter table public.profiles add column if not exists school_id text references public.schools (id) on delete set null;  -- v8: seat on a school licence
alter table public.profiles add column if not exists reset_requested_at timestamptz;  -- a school student asked for a password reset; their teacher (or admin) clears it by resetting the login
alter table public.profiles add column if not exists school_subjects text[];
alter table public.profiles add column if not exists self_signup boolean not null default false;  -- v15: made their own free account on the sign-up form  -- v10: subjects held via the licence; null = all of the licence's subjects

create table if not exists public.progress (
  email   text not null check (email = lower(email)),
  slug    text not null,
  done_at timestamptz not null default now(),
  primary key (email, slug)
);

alter table public.admins   enable row level security;   -- no policies: clients never read it directly
alter table public.profiles enable row level security;
alter table public.progress enable row level security;

create or replace function public.is_admin() returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from admins where email = lower(auth.jwt() ->> 'email'))
$$;

-- The profile key (primary email) behind whichever login email is signed in.
create or replace function public.my_key() returns text
language sql stable security definer set search_path = public as $$
  select coalesce((select email from profiles
                    where email = lower(auth.jwt() ->> 'email') or email2 = lower(auth.jwt() ->> 'email') limit 1),
                  lower(auth.jwt() ->> 'email'))
$$;

create or replace function public.is_member() returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from admins   where email = lower(auth.jwt() ->> 'email'))
      or exists (select 1 from teachers where email = lower(auth.jwt() ->> 'email'))
      or exists (select 1 from school_teachers where email = lower(auth.jwt() ->> 'email'))
      or exists (select 1 from profiles where email = lower(auth.jwt() ->> 'email') or email2 = lower(auth.jwt() ->> 'email'))
$$;

drop policy if exists profiles_admin_all on public.profiles;
create policy profiles_admin_all on public.profiles
  for all using (is_admin()) with check (is_admin());

drop policy if exists teachers_admin_all on public.teachers;
create policy teachers_admin_all on public.teachers
  for all using (is_admin()) with check (is_admin());

drop policy if exists schools_admin_all on public.schools;
create policy schools_admin_all on public.schools for all using (is_admin()) with check (is_admin());
drop policy if exists school_teachers_admin_all on public.school_teachers;
create policy school_teachers_admin_all on public.school_teachers for all using (is_admin()) with check (is_admin());

-- The school of the signed-in school teacher (null for anyone else).
create or replace function public.my_school() returns text
language sql stable security definer set search_path = public as $$
  select school_id from school_teachers where email = lower(auth.jwt() ->> 'email')
$$;

-- The subjects a student holds through a licence: the ones their teacher picked (within the licence), or all of them if none were picked.
create or replace function public.school_student_subjects(_products text[], _picked text[]) returns text[]
language sql immutable as $$
  select case when _picked is null then _products
              else coalesce(array(select x from unnest(_picked) x where x = any (_products)), '{}'::text[]) end
$$;

-- Subjects and tier a student holds through their school's licence, while it is running.
create or replace function public.school_access(_email text) returns table (product text, tier text, expires_at timestamptz)
language sql stable security definer set search_path = public as $$
  select u, coalesce(s.student_tier, s.tier), s.expires_at from profiles p join schools s on s.id = p.school_id,
         unnest(school_student_subjects(s.products, p.school_subjects)) u
   where p.email = _email and (s.expires_at is null or s.expires_at > now())
$$;

-- A school can't hold more students than it has seats. Old-style licences cap total students; per-subject licences cap each subject.
create or replace function public.check_school_seats() returns trigger
language plpgsql security definer set search_path = public as $$
declare sc schools; cap int; n int; k text;
begin
  if new.school_id is null then return new; end if;
  select * into sc from schools where id = new.school_id;
  if not sc.per_subject then
    if tg_op = 'UPDATE' and new.school_id is not distinct from old.school_id then return new; end if;
    select count(*) into n from profiles where school_id = new.school_id and email <> new.email;
    if n >= sc.seats then raise exception 'All % seats on this licence are in use', sc.seats; end if;
    return new;
  end if;
  if tg_op = 'UPDATE' and new.school_id is not distinct from old.school_id and new.school_subjects is not distinct from old.school_subjects then return new; end if;
  foreach k in array school_student_subjects(sc.products, new.school_subjects) loop
    cap := coalesce((sc.seat_limits ->> k)::int, sc.seats);
    select count(*) into n from profiles q where q.school_id = new.school_id and q.email <> new.email
       and k = any (school_student_subjects(sc.products, q.school_subjects));
    if n >= cap then raise exception 'All % seats for % are in use', cap, k; end if;
  end loop;
  return new;
end $$;
drop trigger if exists check_school_seats on public.profiles;
create trigger check_school_seats before insert or update of school_id, school_subjects on public.profiles
  for each row execute function public.check_school_seats();

drop policy if exists progress_select on public.progress;
create policy progress_select on public.progress
  for select using (email = my_key() or is_admin());
drop policy if exists progress_insert on public.progress;
create policy progress_insert on public.progress
  for insert with check (email = my_key() and is_member());
drop policy if exists progress_delete on public.progress;
create policy progress_delete on public.progress
  for delete using (email = my_key());

-- No address may appear twice across primary/second emails, or collide with an admin.
create or replace function public.check_profile_emails() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if exists (select 1 from profiles where email <> new.email and (email = new.email or email2 = new.email))
     or exists (select 1 from admins where email = new.email)
     or exists (select 1 from teachers where email = new.email)
     or exists (select 1 from school_teachers where email = new.email) then
    raise exception 'Email % is already in use', new.email;
  end if;
  if new.email2 is not null and (
       exists (select 1 from profiles where email <> new.email and (email = new.email2 or email2 = new.email2))
       or exists (select 1 from profiles where email = new.email2)
       or exists (select 1 from admins where email = new.email2)
       or exists (select 1 from teachers where email = new.email2)
       or exists (select 1 from school_teachers where email = new.email2)) then
    raise exception 'Email % is already in use', new.email2;
  end if;
  return new;
end $$;
drop trigger if exists check_profile_emails on public.profiles;
create trigger check_profile_emails before insert or update of email, email2 on public.profiles
  for each row execute function public.check_profile_emails();

-- Sign-up gate: the password supplied must match the assigned one (admins: admins.initial_password).
create or replace function public.gate_signup() returns trigger
language plpgsql security definer set search_path = public, extensions as $$
declare a admins; p profiles;
begin
  select * into a from admins where email = lower(new.email);
  if found and a.initial_password is not null and a.initial_password <> ''
     and new.encrypted_password = crypt(a.initial_password, new.encrypted_password) then
    return new;
  end if;
  if exists (select 1 from teachers t where t.email = lower(new.email) and t.password <> ''
             and new.encrypted_password = crypt(t.password, new.encrypted_password)) then
    return new;
  end if;
  if exists (select 1 from school_teachers t where t.email = lower(new.email) and t.password <> ''
             and new.encrypted_password = crypt(t.password, new.encrypted_password)) then
    return new;
  end if;
  select * into p from profiles where email = lower(new.email) or email2 = lower(new.email);
  if found and p.password <> '' and new.encrypted_password = crypt(p.password, new.encrypted_password) then
    -- v15: a free account's own password is only needed for this check, so it is not kept on the profile.
    update profiles set signed_up_at = coalesce(signed_up_at, now()),
                        password = case when coalesce(p.self_signup, false) then '' else password end where email = p.email;
    return new;
  end if;
  raise exception 'Sign-up refused';
end $$;

drop trigger if exists gate_signup on auth.users;
create trigger gate_signup before insert on auth.users
  for each row execute function public.gate_signup();

-- Nobody can change their login email (stops a student re-pointing their account at an admin address).
create or replace function public.lock_email() returns trigger
language plpgsql as $$
begin
  if new.email is distinct from old.email then raise exception 'Email cannot be changed'; end if;
  return new;
end $$;

drop trigger if exists lock_email on auth.users;
create trigger lock_email before update of email on auth.users
  for each row execute function public.lock_email();

-- Who am I? Returns null if the signed-in user is not on the roster.
create or replace function public.whoami() returns json
language plpgsql security definer set search_path = public as $$
declare e text := lower(auth.jwt() ->> 'email'); a admins; p profiles; st school_teachers; sc schools; live boolean;
begin
  if e is null then return null; end if;
  select * into a from admins where email = e;
  if found then
    return json_build_object('email', e, 'name', a.name, 'is_admin', true,
                             'plan_view', 'admin', 'subjects', array['ig-econ','ig-cs','a-econ','a-cs'], 'requested', array[]::text[]);
  end if;
  if exists (select 1 from teachers where email = e) then
    return json_build_object('email', e, 'name', (select name from teachers where email = e), 'is_admin', false, 'is_teacher', true,
                             'plan_view', 'none', 'subjects', array['ig-econ','ig-cs','a-econ','a-cs'], 'requested', array[]::text[]);
  end if;
  -- School teachers count as teachers (they preview assessments, don't submit them) but only for their licence's subjects and tier.
  select * into st from school_teachers where email = e;
  if found then
    select * into sc from schools where id = st.school_id;
    live := sc.expires_at is null or sc.expires_at > now();
    return json_build_object('email', e, 'name', st.name, 'is_admin', false, 'is_teacher', true, 'is_school_teacher', true, 'plan_view', 'licence',
                             'school', json_build_object('id', sc.id, 'name', sc.name, 'kind', sc.kind, 'products', sc.products, 'tier', sc.tier,
                                                         'seats', sc.seats, 'student_tier', sc.student_tier, 'per_subject', sc.per_subject, 'seat_limits', sc.seat_limits, 'expires_at', sc.expires_at, 'active', live),
                             'subjects', case when live then sc.products else '{}'::text[] end, 'requested', array[]::text[],
                             'entitlements', coalesce((select json_agg(json_build_object('product', u, 'plan', 'school', 'tier', sc.tier, 'expires_at', sc.expires_at))
                                                         from unnest(case when live then sc.products else '{}'::text[] end) u), '[]'::json));
  end if;
  update profiles set last_seen = now() where email = e or email2 = e returning * into p;
  if not found then return null; end if;
  return json_build_object('email', p.email, 'email2', p.email2, 'login', e, 'name', p.name, 'is_admin', false,
                           'subjects', effective_subjects(p.email), 'requested', p.requested, 'paywall', paywall_on(),
                           -- v12: students placed by a school or tutor who pays for them have no plan page; everyone else does
                           -- v13: a Teacher plan's students (student_tier 'free') buy their own lessons, so they keep the plan page
                           'plan_view', case when p.school_id is not null
                                              and coalesce((select student_tier from schools where id = p.school_id), '') <> 'free'
                                              and not exists (select 1 from entitlements where email = p.email and source = 'payment' and is_active(starts_at, expires_at))
                                             then 'managed' else 'individual' end,
                           'school', (select name from schools where id = p.school_id),
                           'teacher_link', (select student_tier = 'free' from schools where id = p.school_id),   -- v13: joined a Teacher plan with a code; they can leave
                           'entitlements', coalesce((select json_agg(x) from (
                               select json_build_object('product', product, 'plan', plan, 'tier', tier, 'expires_at', expires_at, 'source', source) x
                                 from entitlements where email = p.email and is_active(starts_at, expires_at)
                               union all
                               select json_build_object('product', product, 'plan', 'school', 'tier', tier, 'expires_at', expires_at, 'source', 'school')
                                 from school_access(p.email)) q), '[]'::json));
end $$;

-- Admin: every progress row in one JSON value (avoids the 1000-row API cap).
create or replace function public.admin_progress() returns json
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'Admins only'; end if;
  return coalesce((select json_agg(json_build_object('email', email, 'slug', slug, 'done_at', done_at)) from progress), '[]'::json);
end $$;

-- Creates a ready-to-use, already-confirmed login directly (no sign-up, no email, no Confirm-email setting).
-- Internal: not callable from the website. Used by the admin functions below and by the bootstrap line at the end.
create or replace function public._create_login(_email text, _password text) returns void
language plpgsql security definer set search_path = public, extensions, auth as $$
declare uid uuid := gen_random_uuid(); e text := lower(_email);
begin
  -- A leftover login for this address (an earlier test, a deleted profile) would otherwise keep its old password.
  if exists (select 1 from auth.users where email = e) then
    update auth.users set encrypted_password = crypt(_password, gen_salt('bf')),
        email_confirmed_at = coalesce(email_confirmed_at, now()), updated_at = now() where email = e;
    return;
  end if;
  insert into auth.users (instance_id, id, aud, role, email, encrypted_password, email_confirmed_at,
      raw_app_meta_data, raw_user_meta_data, created_at, updated_at,
      confirmation_token, recovery_token, email_change_token_new, email_change,
      email_change_token_current, phone_change, phone_change_token, reauthentication_token)
  values ('00000000-0000-0000-0000-000000000000', uid, 'authenticated', 'authenticated', e,
      crypt(_password, gen_salt('bf')), now(),
      '{"provider":"email","providers":["email"]}', '{}', now(), now(), '', '', '', '', '', '', '', '');
  insert into auth.identities (id, user_id, provider_id, identity_data, provider, last_sign_in_at, created_at, updated_at)
  values (gen_random_uuid(), uid, uid::text,
      jsonb_build_object('sub', uid::text, 'email', e, 'email_verified', true, 'phone_verified', false),
      'email', now(), now(), now());
  update profiles set signed_up_at = coalesce(signed_up_at, now()) where email = e or email2 = e;
end $$;
revoke all on function public._create_login(text, text) from public, anon, authenticated;

-- Admin: create the login for a student already on the list, using the password on the list.
create or replace function public.admin_create_login(target text) returns void
language plpgsql security definer set search_path = public as $$
declare pw text;
begin
  if not is_admin() then raise exception 'Admins only'; end if;
  select password into pw from profiles where email = lower(target) or email2 = lower(target);
  if pw is null or pw = '' then raise exception 'No password set for %', target; end if;
  perform _create_login(target, pw);
end $$;

-- Admin: recreate a student's login(s) with the password currently on the list (keeps their progress).
create or replace function public.admin_reset_login(target text) returns void
language plpgsql security definer set search_path = public, auth as $$
declare p profiles;
begin
  if not is_admin() then raise exception 'Admins only'; end if;
  target := lower(target);
  if exists (select 1 from admins where email = target) then raise exception 'Cannot reset an admin'; end if;
  select * into p from profiles where email = target;
  if not found or p.password = '' then raise exception 'No password set for %', target; end if;
  delete from auth.users where email = p.email or email = p.email2;
  perform _create_login(p.email, p.password);
  if p.email2 is not null then perform _create_login(p.email2, p.password); end if;
  update profiles set reset_requested_at = null where email = p.email;
end $$;

-- Admin: set, change or remove a student's second login email.
create or replace function public.admin_set_email2(target text, new_email2 text) returns void
language plpgsql security definer set search_path = public, auth as $$
declare p profiles; n text := nullif(lower(trim(coalesce(new_email2, ''))), '');
begin
  if not is_admin() then raise exception 'Admins only'; end if;
  select * into p from profiles where email = lower(target);
  if not found then raise exception 'No such student'; end if;
  if p.email2 is not null then delete from auth.users where email = p.email2; end if;
  update profiles set email2 = n where email = p.email;
  if n is not null then
    if p.password = '' then raise exception 'No password set for %', target; end if;
    perform _create_login(n, p.password);
  end if;
end $$;

-- Student: change password. Applies to both of their login emails so they stay in step.
create or replace function public.set_my_password(new_password text) returns void
language plpgsql security definer set search_path = public, extensions, auth as $$
declare e text := lower(auth.jwt() ->> 'email'); k text; e2 text;
begin
  if e is null then raise exception 'Not signed in'; end if;
  if length(new_password) < 8 then raise exception 'Password must be at least 8 characters'; end if;
  k := my_key();
  select email2 into e2 from profiles where email = k;
  update auth.users set encrypted_password = crypt(new_password, gen_salt('bf')), updated_at = now()
   where email = e or email = k or (e2 is not null and email = e2);
end $$;

-- Anyone, not signed in: route a "forgot password" request. A student on a school licence is flagged for their
-- teacher to reset (they hold the assigned password); everyone else uses the emailed reset link the client sends.
-- The reply never reveals which kind an email is, nor whether it exists.
create or replace function public.request_password_reset(_email text) returns json
language plpgsql security definer set search_path = public as $$
declare e text := lower(trim(coalesce(_email, ''))); p profiles;
begin
  if e <> '' then
    select * into p from profiles where email = e or email2 = e;
    if found and p.school_id is not null then
      update profiles set reset_requested_at = now() where email = p.email;
      return json_build_object('email_reset', false);  -- their teacher handles it
    end if;
  end if;
  return json_build_object('email_reset', true);  -- self-service email link
end $$;

-- Admin: add a co-teacher with their own login (generated password is passed in from the admin panel).
create or replace function public.admin_add_teacher(t_name text, t_email text, t_password text) returns void
language plpgsql security definer set search_path = public as $$
declare e text := lower(trim(t_email));
begin
  if not is_admin() then raise exception 'Admins only'; end if;
  if length(t_password) < 8 then raise exception 'Password too short'; end if;
  if exists (select 1 from admins where email = e) or exists (select 1 from teachers where email = e)
     or exists (select 1 from school_teachers where email = e)
     or exists (select 1 from profiles where email = e or email2 = e) then
    raise exception 'Email % is already in use', e;
  end if;
  insert into teachers (email, name, password) values (e, trim(t_name), t_password);
  perform _create_login(e, t_password);
end $$;

create or replace function public.admin_remove_teacher(t_email text) returns void
language plpgsql security definer set search_path = public, auth as $$
declare e text := lower(t_email);
begin
  if not is_admin() then raise exception 'Admins only'; end if;
  delete from progress where email = e;
  delete from auth.users where email = e;
  delete from teachers where email = e;
end $$;

-- Student asks to join a subject; an admin approves or declines from the admin panel.
create or replace function public.request_subject(subject text) returns void
language plpgsql security definer set search_path = public as $$
declare e text := my_key();
begin
  if subject <> all (array['ig-econ','ig-cs','a-econ','a-cs']) then raise exception 'Unknown subject'; end if;
  update profiles set requested = array_append(requested, subject)
   where email = e and not (subject = any (subjects)) and not (subject = any (requested));
end $$;

create or replace function public.cancel_request(subject text) returns void
language plpgsql security definer set search_path = public as $$
begin
  update profiles set requested = array_remove(requested, subject) where email = my_key();
end $$;

-- ===================== Assessments (v4) =====================
-- Answer keys live in a table no client can read. Marking happens inside submit_assessment().
create table if not exists public.assessments (
  slug       text primary key,
  title      text not null,
  pass_pct   int  not null default 80,
  questions  jsonb not null,          -- full questions incl. answer keys, feedback
  updated_at timestamptz not null default now()
);
alter table public.assessments enable row level security;   -- no policies: unreadable from the website

create table if not exists public.assessment_attempts (
  id           bigint generated always as identity primary key,
  email        text not null,
  slug         text not null,
  answers      jsonb not null,
  score        int not null,
  max_score    int not null,
  pct          int not null,
  result       jsonb not null,
  submitted_at timestamptz not null default now(),
  reset_at     timestamptz            -- set when the teacher allows a retake; row stays as history
);
alter table public.assessment_attempts add column if not exists retake_requested_at timestamptz;
create unique index if not exists attempts_one_live on public.assessment_attempts (email, slug) where reset_at is null;
alter table public.assessment_attempts enable row level security;   -- reads only through the functions below

create or replace function public.has_assessment(_slug text) returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from assessments where slug = _slug)
$$;

-- Lessons with an assessment are completed by passing it (or by the teacher), not by self-marking.
drop policy if exists progress_insert on public.progress;
create policy progress_insert on public.progress
  for insert with check (email = my_key() and is_member() and not has_assessment(slug));
drop policy if exists progress_delete on public.progress;
create policy progress_delete on public.progress
  for delete using (email = my_key() and not has_assessment(slug));

-- Lowercase, strip punctuation, collapse spaces.
create or replace function public._norm(t text) returns text
language sql immutable as $$
  select trim(regexp_replace(regexp_replace(regexp_replace(lower(replace(coalesce(t, ''), chr(8722), '-')), '[^a-z0-9.% -]+', ' ', 'g'), '\.( |$)', ' ', 'g'), '\s+', ' ', 'g'))
$$;

-- Does the typed answer contain the phrase? A trailing * allows any word ending (opportunit* matches opportunity/opportunities).
create or replace function public._hit(typed text, alt text) returns boolean
language plpgsql immutable as $$
declare a text := public._norm(replace(alt, '*', '')); pat text;
begin
  if a = '' then return false; end if;
  pat := '(^| )' || regexp_replace(a, '([.%-])', '\\\1', 'g') || case when right(alt, 1) = '*' then '' else '( |$)' end;
  return public._norm(typed) ~ pat;
end $$;

create or replace function public._first_number(t text) returns numeric
language sql immutable as $$
  select (regexp_match(replace(replace(coalesce(t, ''), ',', ''), chr(8722), '-'), '-?\d+(?:\.\d+)?'))[1]::numeric
$$;

-- Mark one question. Returns marks gained.
create or replace function public._mark(q jsonb, typed text) returns int
language plpgsql immutable as $$
declare t text := q ->> 'type'; got int := 0; g jsonb; alt jsonb; n numeric;
begin
  if typed is null or btrim(typed) = '' then return 0; end if;
  if t = 'mcq' then
    return case when btrim(typed) = (q ->> 'ans') then coalesce((q ->> 'marks')::int, 1) else 0 end;
  elsif t = 'num' then
    n := public._first_number(typed);
    if n is not null and q ->> 'abs' = 'true' then n := abs(n); end if;
    if n is not null and abs(n - (q ->> 'ans')::numeric) <= coalesce((q ->> 'tol')::numeric, 0) then
      return coalesce((q ->> 'marks')::int, 1);
    end if;
    return 0;
  else
    for g in select * from jsonb_array_elements(q -> 'groups') loop
      for alt in select * from jsonb_array_elements(g) loop
        if public._hit(typed, alt #>> '{}') then got := got + 1; exit; end if;
      end loop;
    end loop;
    return least(got, coalesce((q ->> 'marks')::int, jsonb_array_length(q -> 'groups')));
  end if;
end $$;

-- Questions without keys or feedback, plus this student's live attempt (with feedback) if they have one.
create or replace function public.get_assessment(_slug text) returns json
language plpgsql security definer set search_path = public as $$
declare a assessments; att assessment_attempts; e text := my_key(); jwt_e text := lower(auth.jwt() ->> 'email');
begin
  if not is_member() then raise exception 'Sign in first'; end if;
  select * into a from assessments where slug = _slug;
  if not found then return null; end if;
  -- Assessments (with their model answers) are a Full-tier feature. Staff preview them; students need Full on the subject.
  if not (exists (select 1 from admins where email = jwt_e) or exists (select 1 from teachers where email = jwt_e)
          or exists (select 1 from school_teachers where email = jwt_e))
     and not can_assess(e, (select courses from artifact_courses where slug = _slug)) then
    return json_build_object('slug', a.slug, 'title', a.title, 'locked', 'full');
  end if;
  select * into att from assessment_attempts where email = e and slug = _slug and reset_at is null;
  return json_build_object(
    'slug', a.slug, 'title', a.title, 'pass', a.pass_pct,
    'questions', (select json_agg(jsonb_build_object('id', q ->> 'id', 'type', q ->> 'type', 'q', q ->> 'q',
                    'opts', q -> 'opts', 'code', q ->> 'code', 'marks', coalesce((q ->> 'marks')::int, 1), 'topic', q ->> 'topic', 'hint', q ->> 'hint'))
                  from jsonb_array_elements(a.questions) q),
    'attempt', case when att.id is null then null else json_build_object('answers', att.answers, 'score', att.score, 'max', att.max_score,
                    'pct', att.pct, 'result', att.result, 'at', att.submitted_at, 'requested', att.retake_requested_at) end);
end $$;

-- One attempt only. Marks, stores, auto-completes the lesson at/above the pass mark, returns the full feedback.
create or replace function public.submit_assessment(_slug text, _answers jsonb) returns json
language plpgsql security definer set search_path = public as $$
declare a assessments; e text := my_key(); q jsonb; typed text; got int; tot int := 0; sc int := 0;
        items jsonb := '[]'::jsonb; p int; weak text[] := '{}'; res jsonb;
begin
  if not is_member() then raise exception 'Sign in first'; end if;
  if exists (select 1 from admins where email = lower(auth.jwt() ->> 'email'))
     or exists (select 1 from teachers where email = lower(auth.jwt() ->> 'email'))
     or exists (select 1 from school_teachers where email = lower(auth.jwt() ->> 'email')) then
    raise exception 'Teacher accounts preview the assessment but do not submit it';
  end if;
  select * into a from assessments where slug = _slug;
  if not found then raise exception 'No assessment for this lesson'; end if;
  if not can_assess(e, (select courses from artifact_courses where slug = _slug)) then
    raise exception 'Assessments are part of the Full plan. Upgrade your access to submit.';
  end if;
  if exists (select 1 from assessment_attempts where email = e and slug = _slug and reset_at is null) then
    raise exception 'Already submitted. Ask your teacher to reset it for a retake.';
  end if;
  for q in select * from jsonb_array_elements(a.questions) loop
    typed := _answers ->> (q ->> 'id');
    got := _mark(q, typed);
    tot := tot + coalesce((q ->> 'marks')::int, case when q ->> 'type' = 'text' then jsonb_array_length(q -> 'groups') else 1 end);
    sc := sc + got;
    items := items || jsonb_build_array(jsonb_build_object('id', q ->> 'id', 'got', got,
        'max', coalesce((q ->> 'marks')::int, case when q ->> 'type' = 'text' then jsonb_array_length(q -> 'groups') else 1 end),
        'q', q ->> 'q', 'code', q ->> 'code', 'typed', case when q ->> 'type' = 'mcq' and typed ~ '^[0-9]+$' then q -> 'opts' ->> typed::int else typed end, 'model', q ->> 'model', 'feedback', case when got >= coalesce((q ->> 'marks')::int, 1) then q ->> 'ok'
                         when got > 0 and q ? 'fb_part' then q ->> 'fb_part' else q ->> 'fb' end,
        'topic', q ->> 'topic'));
  end loop;
  p := case when tot = 0 then 0 else round(100.0 * sc / tot) end;
  res := jsonb_build_object('items', items);
  insert into assessment_attempts (email, slug, answers, score, max_score, pct, result) values (e, _slug, _answers, sc, tot, p, res);
  if p >= a.pass_pct then
    insert into progress (email, slug) values (e, _slug) on conflict do nothing;
  end if;
  return json_build_object('score', sc, 'max', tot, 'pct', p, 'pass', a.pass_pct, 'result', res);
end $$;

-- Student: my own scores (slug, pct, when).
create or replace function public.my_attempts() returns json
language sql stable security definer set search_path = public as $$
  select coalesce(json_agg(json_build_object('slug', slug, 'pct', pct, 'score', score, 'max', max_score, 'at', submitted_at) order by submitted_at desc), '[]'::json)
  from assessment_attempts where email = my_key() and reset_at is null
$$;

-- Student: after passing, start a fresh attempt for practice. The pass stays recorded (lesson stays complete); the old attempt is kept as history.
create or replace function public.retake_assessment(_slug text) returns void
language plpgsql security definer set search_path = public as $$
declare e text := my_key(); pass int;
begin
  select pass_pct into pass from assessments where slug = _slug;
  update assessment_attempts set reset_at = now()
   where email = e and slug = _slug and reset_at is null and pct >= coalesce(pass, 80);
  if not found then raise exception 'You can retake an assessment once you have passed it. Otherwise ask your teacher.'; end if;
end $$;

-- Student: ask the teacher for a retake after not passing.
create or replace function public.request_retake(_slug text) returns void
language plpgsql security definer set search_path = public as $$
declare e text := my_key(); pass int;
begin
  select pass_pct into pass from assessments where slug = _slug;
  update assessment_attempts set retake_requested_at = now()
   where email = e and slug = _slug and reset_at is null and pct < coalesce(pass, 80) and retake_requested_at is null;
  if not found then raise exception 'No retake request is needed or one is already waiting.'; end if;
end $$;

create or replace function public.admin_decline_retake(_id bigint) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'Admins only'; end if;
  update assessment_attempts set retake_requested_at = null where id = _id;
end $$;

-- Admin: counts for the navbar bell.
create or replace function public.admin_notifications() returns json
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then return json_build_object('approvals', 0, 'retakes', 0, 'resets', 0); end if;
  return json_build_object(
    'approvals', (select coalesce(sum(cardinality(requested)), 0) from profiles),
    'retakes', (select count(*) from assessment_attempts where retake_requested_at is not null and reset_at is null),
    'resets', (select count(*) from profiles where reset_requested_at is not null));
end $$;

-- Admin: every attempt (history included) with its feedback.
create or replace function public.admin_attempts() returns json
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'Admins only'; end if;
  return coalesce((select json_agg(json_build_object('id', id, 'email', email, 'slug', slug, 'score', score, 'max', max_score, 'pct', pct,
            'result', result, 'at', submitted_at, 'reset_at', reset_at, 'requested_at', retake_requested_at) order by submitted_at desc) from assessment_attempts), '[]'::json);
end $$;

-- Admin: allow a retake (the old attempt stays as history).
create or replace function public.admin_reset_attempt(_id bigint) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'Admins only'; end if;
  update assessment_attempts set reset_at = now() where id = _id and reset_at is null;
end $$;

-- Admin: mark a lesson done / not done for a student, whatever their score.
create or replace function public.admin_set_done(_email text, _slug text, _done boolean) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'Admins only'; end if;
  if _done then insert into progress (email, slug) values (lower(_email), _slug) on conflict do nothing;
  else delete from progress where email = lower(_email) and slug = _slug; end if;
end $$;

create or replace function public.admin_delete_student(target text) returns void
language plpgsql security definer set search_path = public, auth as $$
begin
  if not is_admin() then raise exception 'Admins only'; end if;
  target := lower(target);
  delete from progress where email = target;
  delete from assessment_attempts where email = target;
  delete from entitlements where email = target;
  delete from auth.users where email = target or email = (select email2 from profiles where email = target);
  delete from profiles where email = target;
end $$;

-- Chapter review vs additional resource (or hidden = deleted), set by an admin from the site. Overrides the default in site_data.py.
create table if not exists public.artifact_roles (
  slug       text primary key,
  role       text not null check (role in ('review', 'resource')),
  updated_at timestamptz not null default now()
);
alter table public.artifact_roles drop constraint if exists artifact_roles_role_check;
alter table public.artifact_roles add constraint artifact_roles_role_check check (role in ('review', 'resource', 'hidden'));
alter table public.artifact_roles enable row level security;
drop policy if exists artifact_roles_read on public.artifact_roles;
create policy artifact_roles_read on public.artifact_roles for select using (true);
drop policy if exists artifact_roles_admin on public.artifact_roles;
create policy artifact_roles_admin on public.artifact_roles
  for all using (is_admin()) with check (is_admin());

-- Landing page sign-up list: anyone can add themselves; only admins can read or change it.
create table if not exists public.waitlist (
  id         bigserial primary key,
  email      text not null check (email ~* '^[^@\s]+@[^@\s]+\.[^@\s]+$' and length(email) <= 254),
  name       text check (length(name) <= 120),
  role       text check (role in ('student', 'parent', 'teacher')),
  subjects   text[] not null default '{}',
  created_at timestamptz not null default now()
);
create unique index if not exists waitlist_email_key on public.waitlist (lower(email));
alter table public.waitlist enable row level security;
drop policy if exists waitlist_insert on public.waitlist;
create policy waitlist_insert on public.waitlist for insert to anon, authenticated with check (true);
drop policy if exists waitlist_admin on public.waitlist;
create policy waitlist_admin on public.waitlist
  for all using (is_admin()) with check (is_admin());

-- ===================== Entitlements (v5) =====================
-- Who may open which course. The site reads whoami().subjects, so the front end never changes:
--   paywall off (today): subjects = the list an admin sets on the profile, plus any active entitlements.
--   paywall on (later):  subjects = active entitlements only. Subjects set on a profile are mirrored into
--                        entitlements (source 'manual') by a trigger, so flipping the switch locks nobody out.
-- 'school-all' unlocks all four subjects (school licence). Seasonal or annual passes are entitlements with an expires_at.
create table if not exists public.settings (
  key   text primary key,
  value text not null
);
alter table public.settings enable row level security;   -- no policies: read through paywall_on(), changed through admin_set_paywall()
insert into public.settings (key, value) values ('paywall_enabled', 'false') on conflict (key) do nothing;

create table if not exists public.products (
  id          text primary key,                 -- ig-econ, ig-cs, a-econ, a-cs, school-all
  title       text not null,
  level       text,
  subject     text,
  price_cents integer,                          -- set when pricing is decided; null for now
  currency    text not null default 'USD',
  active      boolean not null default true
);
insert into public.products (id, title, level, subject) values
  ('ig-econ', 'IGCSE Economics (0455)', 'IGCSE', 'Economics'),
  ('ig-cs', 'IGCSE Computer Science (0478)', 'IGCSE', 'Computer Science'),
  ('a-econ', 'A-Level Economics (9708)', 'A-Level', 'Economics'),
  ('a-cs', 'A-Level Computer Science (9618)', 'A-Level', 'Computer Science'),
  ('school-all', 'School licence: all four syllabuses', null, null)
on conflict (id) do nothing;
alter table public.products enable row level security;
drop policy if exists products_read on public.products;
create policy products_read on public.products for select using (true);
drop policy if exists products_admin on public.products;
create policy products_admin on public.products for all using (is_admin()) with check (is_admin());

create table if not exists public.entitlements (
  email      text not null check (email = lower(email)),
  product    text not null references public.products (id),
  source     text not null default 'manual' check (source in ('manual', 'payment', 'school')),
  plan       text not null default 'free' check (plan in ('free', 'annual', 'seasonal', 'school')),
  tier       text not null default 'full' check (tier in ('free', 'basic', 'full', 'vip')),  -- depth of access; 'full' is the historical default
  org        text,                              -- school name for school licences
  starts_at  timestamptz not null default now(),
  expires_at timestamptz,                       -- null = no expiry
  note       text,
  created_at timestamptz not null default now(),
  primary key (email, product)
);
alter table public.entitlements enable row level security;
-- v14: one row per source, so a gift (manual) and a Paddle payment for the same subject sit side by side. Access takes the
-- best active row, and a renewal rewrites only the payment row, never a gift.
do $$ begin
  if (select array_agg(a.attname::text order by a.attname) from pg_constraint c
        join pg_attribute a on a.attrelid = c.conrelid and a.attnum = any (c.conkey)
       where c.conname = 'entitlements_pkey' and c.conrelid = 'public.entitlements'::regclass) <> array['email', 'product', 'source'] then
    alter table public.entitlements drop constraint entitlements_pkey;
    alter table public.entitlements add constraint entitlements_pkey primary key (email, product, source);
  end if;
end $$;
alter table public.entitlements add column if not exists tier text not null default 'full';  -- for tables created before v7
alter table public.entitlements drop constraint if exists entitlements_tier_check;
alter table public.entitlements add constraint entitlements_tier_check check (tier in ('free', 'basic', 'full', 'vip'));
drop policy if exists entitlements_select on public.entitlements;
create policy entitlements_select on public.entitlements for select using (email = my_key() or is_admin());
drop policy if exists entitlements_admin on public.entitlements;
create policy entitlements_admin on public.entitlements for all using (is_admin()) with check (is_admin());

create or replace function public.is_active(_starts timestamptz, _expires timestamptz) returns boolean
language sql stable as $$ select _starts <= now() and (_expires is null or _expires > now()) $$;

-- Access tiers are an ordered ladder: free < basic < full < vip. A lesson names the lowest tier that opens it
-- (artifact_courses.min_tier); a student clears it when they hold that subject at an equal or higher tier.
create or replace function public.tier_rank(_tier text) returns int
language sql immutable as $$
  select case _tier when 'free' then 0 when 'basic' then 1 when 'full' then 2 when 'vip' then 3 else -1 end
$$;

-- Does this student hold one of _courses at _min tier or higher? Mirrors artifact_key's tier gate, including its
-- fallback: a student with the subject but no matching entitlement (legacy / paywall-off) counts as 'full'.
create or replace function public.tier_at_least(_email text, _courses text[], _min text) returns boolean
language sql stable security definer set search_path = public as $$
  select coalesce(max(r), tier_rank('full')) >= tier_rank(_min) from (
    select tier_rank(ent.tier) r
      from profiles p
      join entitlements ent on ent.email = p.email and is_active(ent.starts_at, ent.expires_at)
                           and (ent.product = any (_courses) or ent.product = 'school-all')
     where (p.email = _email or p.email2 = _email)
    union all
    select tier_rank(sa.tier) from profiles p, school_access(p.email) sa
     where (p.email = _email or p.email2 = _email) and sa.product = any (_courses)) z
$$;

-- v13: may this student take topic tests and assessments for one of _courses? Full tier on the subject, or a live licence
-- with student_tests (a Teacher plan) that covers it.
create or replace function public.can_assess(_email text, _courses text[]) returns boolean
language sql stable security definer set search_path = public as $$
  select tier_at_least(_email, _courses, 'full') or exists (
    select 1 from profiles p join schools s on s.id = p.school_id
     where (p.email = _email or p.email2 = _email) and s.student_tests and (s.expires_at is null or s.expires_at > now())
       and school_student_subjects(s.products, p.school_subjects) && _courses)
$$;

create or replace function public.paywall_on() returns boolean
language sql stable security definer set search_path = public as $$
  select coalesce((select value = 'true' from settings where key = 'paywall_enabled'), false)
$$;

create or replace function public.effective_subjects(_email text) returns text[]
language sql stable security definer set search_path = public as $$
  select coalesce(array_agg(distinct s order by s), '{}') from (
    select unnest(case when p.product = 'school-all' then array['ig-econ','ig-cs','a-econ','a-cs'] else array[p.product] end) as s
      from entitlements p where p.email = _email and is_active(p.starts_at, p.expires_at)
    union
    select unnest(subjects) from profiles where email = _email and not paywall_on()
    union
    select product from school_access(_email)
  ) x
$$;

-- Keep entitlements in step with the subjects an admin sets on a profile.
create or replace function public.sync_subject_entitlements() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  insert into entitlements (email, product, source, plan)
    select new.email, s, 'manual', 'free' from unnest(new.subjects) s
     where s in (select id from products) on conflict (email, product, source) do nothing;
  delete from entitlements
   where email = new.email and source = 'manual' and product = any (array['ig-econ','ig-cs','a-econ','a-cs'])
     and product <> all (new.subjects);
  return new;
end $$;
drop trigger if exists sync_subject_entitlements on public.profiles;
create trigger sync_subject_entitlements after insert or update of subjects on public.profiles
  for each row execute function public.sync_subject_entitlements();

-- One-off backfill for students who already have subjects.
insert into public.entitlements (email, product, source, plan)
  select p.email, s, 'manual', 'free' from public.profiles p, unnest(p.subjects) s
   where s in (select id from public.products) on conflict (email, product, source) do nothing;

-- Admin: switch the paywall. Refuses to turn it on while any student with subjects has no active entitlement for one of them.
create or replace function public.admin_set_paywall(on_ boolean) returns void
language plpgsql security definer set search_path = public as $$
declare n int;
begin
  if not is_admin() then raise exception 'Admins only'; end if;
  if on_ then
    select count(*) into n from profiles p, unnest(p.subjects) s
     where not exists (select 1 from entitlements e where e.email = p.email and is_active(e.starts_at, e.expires_at)
                         and (e.product = s or e.product = 'school-all'));
    if n > 0 then raise exception '% subject allocation(s) have no active entitlement; see admin_paywall_check()', n; end if;
  end if;
  insert into settings (key, value) values ('paywall_enabled', on_::text)
    on conflict (key) do update set value = excluded.value;
end $$;

-- Admin: who would lose a subject if the paywall were switched on now?
create or replace function public.admin_paywall_check() returns json
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'Admins only'; end if;
  return json_build_object('paywall', paywall_on(), 'would_lose', coalesce((
    select json_agg(json_build_object('email', p.email, 'subject', s)) from profiles p, unnest(p.subjects) s
     where not exists (select 1 from entitlements e where e.email = p.email and is_active(e.starts_at, e.expires_at)
                         and (e.product = s or e.product = 'school-all'))), '[]'::json));
end $$;

-- Admin: give someone a product (annual or seasonal pass, school licence). Replaces any existing row for that product.
create or replace function public.admin_grant(target text, _product text, _plan text default 'annual',
                                              _expires timestamptz default null, _org text default null, _note text default null,
                                              _tier text default 'full')
returns void language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'Admins only'; end if;
  if not exists (select 1 from profiles where email = lower(target)) then raise exception 'No such student'; end if;
  insert into entitlements (email, product, source, plan, tier, org, expires_at, note)
    values (lower(target), _product, case when _plan = 'school' then 'school' else 'payment' end, _plan, _tier, _org, _expires, _note)
    on conflict (email, product, source) do update
      set plan = excluded.plan, tier = excluded.tier, org = excluded.org, starts_at = now(), expires_at = excluded.expires_at, note = excluded.note;
end $$;

create or replace function public.admin_revoke(target text, _product text) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'Admins only'; end if;
  delete from entitlements where email = lower(target) and product = _product;
end $$;

-- ===================== Locked lessons (v6) =====================
-- Lesson files are published encrypted. The key for a lesson is derived from a master secret held only in
-- settings ('gate_master', set by running supabase/gate_secret.sql once) and is handed out only to admins,
-- co-teachers and members whose subjects (see effective_subjects) include one of the lesson's courses.
-- supabase/artifact_access_seed.sql, written by build.py, lists each locked lesson and its courses.
create table if not exists public.artifact_courses (
  slug     text primary key,
  courses  text[] not null,
  min_tier text not null default 'full'   -- lowest tier that opens this lesson; 'full' is the historical default
);
alter table public.artifact_courses enable row level security;   -- no policies: read only inside artifact_key()
alter table public.artifact_courses add column if not exists min_tier text not null default 'full';  -- for tables created before v7
alter table public.artifact_courses drop constraint if exists artifact_courses_min_tier_check;
alter table public.artifact_courses add constraint artifact_courses_min_tier_check check (min_tier in ('free', 'basic', 'full', 'vip'));

create or replace function public.artifact_key(_slug text) returns text
language plpgsql stable security definer set search_path = public, extensions as $$
declare e text := lower(auth.jwt() ->> 'email'); c text[]; m text; mt text; trank int; staff boolean;
        base text := regexp_replace(_slug, ':full$', '');
begin
  if e is null then return null; end if;
  select value into m from settings where key = 'gate_master';
  if m is null then return null; end if;
  -- Admins and co-teachers can open any lesson, even one not yet listed in artifact_courses.
  staff := exists (select 1 from admins where email = e) or exists (select 1 from teachers where email = e);
  if not staff then
    select courses, min_tier into c, mt from artifact_courses where slug = base;
    if c is null then return null; end if;
    -- '<slug>:full' is the key for a lesson's Practise / Exam / Tips panels: it needs the Full tier whatever the lesson's own tier.
    if base <> _slug and tier_rank(mt) < tier_rank('full') then mt := 'full'; end if;
    -- School teachers open their licence's subjects at their licence's tier while it runs.
    if exists (select 1 from school_teachers where email = e) then
      if not exists (select 1 from school_teachers t join schools s on s.id = t.school_id
                      where t.email = e and s.products && c and tier_rank(s.tier) >= tier_rank(mt)
                        and (s.expires_at is null or s.expires_at > now())) then
        return null;
      end if;
      return encode(hmac(convert_to('artifact:' || _slug, 'utf8'), convert_to(m, 'utf8'), 'sha256'), 'base64');
    end if;
    -- Subject gate (unchanged): the student must hold one of the lesson's subjects.
    if not exists (select 1 from profiles p where (p.email = e or p.email2 = e) and effective_subjects(p.email) && c) then
      return null;
    end if;
    -- Tier gate: the highest tier they hold on one of this lesson's products (school-all and school licences count) must reach min_tier.
    -- A student with the subject but no matching entitlement row (legacy / paywall-off) is treated as 'full', so nobody loses access.
    select coalesce(max(r), tier_rank('full')) into trank from (
      select tier_rank(ent.tier) r
        from profiles p
        join entitlements ent on ent.email = p.email and is_active(ent.starts_at, ent.expires_at)
                             and (ent.product = any (c) or ent.product = 'school-all')
       where (p.email = e or p.email2 = e)
      union all
      select tier_rank(sa.tier) from profiles p, school_access(p.email) sa
       where (p.email = e or p.email2 = e) and sa.product = any (c)) z;
    if trank < tier_rank(mt) then return null; end if;
  end if;
  return encode(hmac(convert_to('artifact:' || _slug, 'utf8'), convert_to(m, 'utf8'), 'sha256'), 'base64');
end $$;

-- ===================== Schools (v8) =====================
-- Admins edit schools directly (RLS). Teacher logins and anything a school teacher does go through these functions.
create or replace function public.admin_add_school_teacher(_school text, t_name text, t_email text, t_password text) returns void
language plpgsql security definer set search_path = public as $$
declare e text := lower(trim(t_email));
begin
  if not is_admin() then raise exception 'Admins only'; end if;
  if length(t_password) < 8 then raise exception 'Password too short'; end if;
  if exists (select 1 from admins where email = e) or exists (select 1 from teachers where email = e)
     or exists (select 1 from school_teachers where email = e)
     or exists (select 1 from profiles where email = e or email2 = e) then
    raise exception 'Email % is already in use', e;
  end if;
  insert into school_teachers (email, school_id, name, password) values (e, _school, trim(t_name), t_password);
  perform _create_login(e, t_password);
end $$;

create or replace function public.admin_remove_school_teacher(t_email text) returns void
language plpgsql security definer set search_path = public, auth as $$
declare e text := lower(t_email);
begin
  if not is_admin() then raise exception 'Admins only'; end if;
  delete from auth.users where email = e;
  delete from school_teachers where email = e;
end $$;

-- Admin: delete a school and its teacher logins. Its students stay on the site, with no school.
create or replace function public.admin_delete_school(_school text) returns void
language plpgsql security definer set search_path = public, auth as $$
begin
  if not is_admin() then raise exception 'Admins only'; end if;
  delete from auth.users where email in (select email from school_teachers where school_id = _school);
  delete from schools where id = _school;
end $$;

-- School teacher: their students, progress and live assessment scores.
create or replace function public.school_dashboard() returns json
language plpgsql security definer set search_path = public as $$
declare sid text := my_school();
begin
  if sid is null then raise exception 'Licence teachers only'; end if;
  return json_build_object(
    'students', coalesce((select json_agg(json_build_object('email', email, 'email2', email2, 'name', name, 'password', password,
                            'signed_up_at', signed_up_at, 'last_seen', last_seen, 'school_subjects', school_subjects, 'reset_requested_at', reset_requested_at) order by name) from profiles where school_id = sid), '[]'::json),
    'progress', coalesce((select json_agg(json_build_object('email', g.email, 'slug', g.slug, 'done_at', g.done_at))
                            from progress g join profiles p on p.email = g.email where p.school_id = sid), '[]'::json),
    'attempts', coalesce((select json_agg(json_build_object('email', a.email, 'slug', a.slug, 'pct', a.pct, 'score', a.score, 'max', a.max_score, 'at', a.submitted_at)
                            order by a.submitted_at desc)
                            from assessment_attempts a join profiles p on p.email = a.email where p.school_id = sid and a.reset_at is null), '[]'::json));
end $$;

-- School teacher: add a student to their school (seat limit is checked by check_school_seats).
-- A student who left a school keeps their login and progress and can be added back.
drop function if exists public.school_add_student(text, text, text, text);
create or replace function public.school_add_student(_name text, _email text, _email2 text, _password text, _subjects text[] default null) returns void
language plpgsql security definer set search_path = public as $$
declare sid text := my_school(); e text := lower(trim(_email)); e2 text := nullif(lower(trim(coalesce(_email2, ''))), ''); p profiles; sc schools; picked text[];
begin
  if sid is null then raise exception 'Licence teachers only'; end if;
  if length(_password) < 8 then raise exception 'Password too short'; end if;
  select * into sc from schools where id = sid;
  if sc.expires_at <= now() then raise exception 'This licence has ended'; end if;
  picked := case when sc.per_subject and _subjects is not null then school_student_subjects(sc.products, _subjects) else null end;
  if sc.per_subject and picked is not null and cardinality(picked) = 0 then raise exception 'Choose at least one subject'; end if;
  select * into p from profiles where email = e;
  if found then
    if p.school_id = sid then return; end if;
    if p.school_id is not null or cardinality(p.subjects) > 0 then raise exception 'Email % is already in use', e; end if;
    update profiles set school_id = sid, name = trim(_name), school_subjects = picked where email = e;
    return;
  end if;
  insert into profiles (email, email2, name, password, school_id, school_subjects) values (e, e2, trim(_name), _password, sid, picked);
  perform _create_login(e, _password);
  if e2 is not null then perform _create_login(e2, _password); end if;
end $$;

-- School teacher: change which of the licence's subjects a student takes (seat limits are checked per subject).
create or replace function public.school_set_student_subjects(_email text, _subjects text[]) returns void
language plpgsql security definer set search_path = public as $$
declare sid text := my_school(); sc schools; picked text[];
begin
  if sid is null then raise exception 'Licence teachers only'; end if;
  select * into sc from schools where id = sid;
  if not sc.per_subject then raise exception 'This licence gives every student every subject'; end if;
  picked := school_student_subjects(sc.products, _subjects);
  if cardinality(picked) = 0 then raise exception 'Choose at least one subject'; end if;
  update profiles set school_subjects = picked where email = lower(_email) and school_id = sid;
  if not found then raise exception 'No such student'; end if;
end $$;

-- School teacher: take a student off the licence (frees the seat; their login and progress are kept).
create or replace function public.school_remove_student(_email text) returns void
language plpgsql security definer set search_path = public as $$
declare sid text := my_school();
begin
  if sid is null then raise exception 'Licence teachers only'; end if;
  update profiles set school_id = null, school_subjects = null where email = lower(_email) and school_id = sid;
end $$;

-- School teacher: recreate a student's login(s) with the listed password, or with _password (v13: students who joined with a
-- class code chose their own, which is never listed, so a reset gives them a new one).
drop function if exists public.school_reset_login(text);
create or replace function public.school_reset_login(_email text, _password text default null) returns void
language plpgsql security definer set search_path = public, auth as $$
declare sid text := my_school(); p profiles;
begin
  if sid is null then raise exception 'Licence teachers only'; end if;
  if _password is not null then
    if length(_password) < 8 then raise exception 'Password too short'; end if;
    update profiles set password = _password where email = lower(_email) and school_id = sid;
  end if;
  select * into p from profiles where email = lower(_email) and school_id = sid;
  if not found or p.password = '' then raise exception 'No such student'; end if;
  delete from auth.users where email = p.email or email = p.email2;
  perform _create_login(p.email, p.password);
  if p.email2 is not null then perform _create_login(p.email2, p.password); end if;
  update profiles set reset_requested_at = null where email = p.email;
end $$;

-- Bootstrap: create the admin logins from admins.initial_password.
select public._create_login(email, initial_password) from public.admins where initial_password is not null and initial_password <> '';

select a.email, (a.initial_password is not null) as has_password, exists (select 1 from auth.users u where u.email = a.email) as login_exists
from public.admins a;

-- ===================== Contact form (v9) =====================
-- Anyone can send a message from /contact/; only admins can read or change them.
create table if not exists public.contact_messages (
  id         bigserial primary key,
  name       text not null check (length(name) between 1 and 120),
  email      text not null check (email ~* '^[^@\s]+@[^@\s]+\.[^@\s]+$' and length(email) <= 254),
  role       text check (role in ('student', 'parent', 'teacher', 'school', 'tutor')),
  org        text check (length(org) <= 160),
  topic      text check (topic in ('password', 'subjects', 'school', 'billing', 'other')),
  message    text not null check (length(message) between 1 and 4000),
  handled    boolean not null default false,
  created_at timestamptz not null default now()
);
alter table public.contact_messages enable row level security;
drop policy if exists contact_insert on public.contact_messages;
create policy contact_insert on public.contact_messages for insert to anon, authenticated with check (true);
drop policy if exists contact_admin on public.contact_messages;
create policy contact_admin on public.contact_messages for all using (is_admin()) with check (is_admin());

-- ===================== Payments (v11, Paddle) =====================
-- The paddle-webhook edge function (supabase/functions/paddle-webhook) writes these with the service role.
-- paddle_prices maps each Paddle price id to what it grants; build.py writes supabase/paddle_prices_seed.sql from site_data.PADDLE.
alter table public.entitlements drop constraint if exists entitlements_plan_check;
alter table public.entitlements add constraint entitlements_plan_check check (plan in ('free', 'annual', 'monthly', 'seasonal', 'school'));

create table if not exists public.paddle_prices (
  price_id text primary key,
  product  text references public.products (id),   -- Teacher Pro: null = all courses; single subject = its IGCSE course id
  tier     text not null check (tier in ('basic', 'full', 'vip')),
  period   text not null check (period in ('m', 'y')),
  kind     text not null default 'student' check (kind in ('student', 'teacher'))
);
alter table public.paddle_prices enable row level security;
drop policy if exists paddle_prices_admin on public.paddle_prices;
create policy paddle_prices_admin on public.paddle_prices for all using (is_admin()) with check (is_admin());

-- Every sale and refund, one row per Paddle transaction. needs_setup = paid but not auto-fulfilled (Teacher, unknown price).
create table if not exists public.payments (
  txn_id      text primary key,
  email       text not null,
  customer_id text,
  price_id    text,
  product     text,
  tier        text,
  amount      text,
  currency    text,
  status      text not null default 'granted' check (status in ('granted', 'needs_setup', 'refunded')),
  note        text,
  created_at  timestamptz not null default now()
);
alter table public.payments enable row level security;
drop policy if exists payments_admin on public.payments;
create policy payments_admin on public.payments for all using (is_admin()) with check (is_admin());

-- ========== Topic tests ==========
-- Short end-of-chapter checks: 10 MCQ (server-marked) plus written questions the student self-marks against the
-- mark points. Unlimited attempts; every finalised attempt is kept for the progress tracker.
-- Test ids are the chapter path, e.g. 'a-econ/as/s2-2'; the first segment is the course used for the tier check.
create table if not exists public.topic_tests (
  id         text primary key,
  title      text not null,
  questions  jsonb not null,          -- full questions incl. answer keys, mark points, model answers
  updated_at timestamptz not null default now()
);
alter table public.topic_tests enable row level security;   -- no policies: unreadable from the website

create table if not exists public.test_attempts (
  id            bigint generated always as identity primary key,
  email         text not null,
  test_id       text not null,
  answers       jsonb not null,
  mcq_score     int not null,
  mcq_max       int not null,
  written_score int,                  -- null until the student has self-marked
  written_max   int not null,
  score         int,
  max_score     int not null,
  pct           int,
  result        jsonb,
  submitted_at  timestamptz not null default now(),
  finalized_at  timestamptz           -- set when self-marking is saved; unfinished rows are not charted
);
create index if not exists test_attempts_email on public.test_attempts (email, test_id);
alter table public.test_attempts enable row level security;   -- reads only through the functions below

create or replace function public._is_staff() returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from admins where email = lower(auth.jwt() ->> 'email'))
      or exists (select 1 from teachers where email = lower(auth.jwt() ->> 'email'))
      or exists (select 1 from school_teachers where email = lower(auth.jwt() ->> 'email'))
$$;

create or replace function public._test_max(_qs jsonb, _type text) returns int
language sql immutable as $$
  select coalesce(sum(coalesce((q ->> 'marks')::int, 1)), 0)::int from jsonb_array_elements(_qs) q
   where (_type = 'mcq') = (q ->> 'type' = 'mcq')
$$;

-- Questions without keys, plus the student's attempt history for this test and any attempt waiting to be self-marked.
create or replace function public.get_topic_test(_id text) returns json
language plpgsql security definer set search_path = public as $$
declare t topic_tests; e text := my_key(); open_att test_attempts;
begin
  if not is_member() then raise exception 'Sign in first'; end if;
  select * into t from topic_tests where id = _id;
  if not found then return null; end if;
  if not _is_staff() and not can_assess(e, array[split_part(_id, '/', 1)]) then
    return json_build_object('id', t.id, 'title', t.title, 'locked', 'full');
  end if;
  select * into open_att from test_attempts where email = e and test_id = _id and finalized_at is null order by id desc limit 1;
  return json_build_object(
    'id', t.id, 'title', t.title,
    'questions', (select json_agg(jsonb_build_object('id', q ->> 'id', 'type', q ->> 'type', 'q', q ->> 'q', 'context', q ->> 'context',
                    'opts', q -> 'opts', 'code', q ->> 'code', 'marks', coalesce((q ->> 'marks')::int, 1), 'topic', q ->> 'topic', 'hint', q ->> 'hint'))
                  from jsonb_array_elements(t.questions) q),
    'tries', (select count(*) from test_attempts where email = e and test_id = _id and finalized_at is not null),
    'best', (select max(pct) from test_attempts where email = e and test_id = _id and finalized_at is not null),
    'pending', case when open_att.id is null then null else open_att.id end);
end $$;

-- What the student sees after submitting: MCQ results, plus each written question with its mark points and model answer.
create or replace function public._test_review(_attempt bigint) returns json
language plpgsql security definer set search_path = public as $$
declare a test_attempts; t topic_tests; q jsonb; typed text; got int; items jsonb := '[]'::jsonb; wr jsonb := '[]'::jsonb;
begin
  select * into a from test_attempts where id = _attempt;
  select * into t from topic_tests where id = a.test_id;
  for q in select * from jsonb_array_elements(t.questions) loop
    typed := a.answers ->> (q ->> 'id');
    if q ->> 'type' = 'mcq' then
      got := _mark(q, typed);
      items := items || jsonb_build_array(jsonb_build_object('id', q ->> 'id', 'got', got, 'max', 1, 'q', q ->> 'q', 'code', q ->> 'code',
        'typed', case when typed ~ '^[0-9]+$' then q -> 'opts' ->> typed::int else null end,
        'model', q -> 'opts' ->> (q ->> 'ans')::int,
        'feedback', case when got >= 1 then q ->> 'ok' else q ->> 'fb' end, 'topic', q ->> 'topic'));
    else
      wr := wr || jsonb_build_array(jsonb_build_object('id', q ->> 'id', 'q', q ->> 'q', 'context', q ->> 'context', 'marks', (q ->> 'marks')::int,
        'typed', coalesce(typed, ''), 'points', q -> 'points', 'model', q ->> 'model', 'tips', q ->> 'tips', 'topic', q ->> 'topic'));
    end if;
  end loop;
  return json_build_object('attempt', a.id, 'test', a.test_id, 'title', t.title, 'mcq_score', a.mcq_score, 'mcq_max', a.mcq_max,
                           'written_max', a.written_max, 'mcq', items, 'written', wr);
end $$;

create or replace function public.submit_topic_test(_id text, _answers jsonb) returns json
language plpgsql security definer set search_path = public as $$
declare t topic_tests; e text := my_key(); q jsonb; ms int := 0; aid bigint;
begin
  if not is_member() then raise exception 'Sign in first'; end if;
  if _is_staff() then raise exception 'Teacher accounts preview the test but do not submit it'; end if;
  select * into t from topic_tests where id = _id;
  if not found then raise exception 'No test for this chapter'; end if;
  if not can_assess(e, array[split_part(_id, '/', 1)]) then
    raise exception 'Topic tests are part of the Full plan. Upgrade your access to submit.';
  end if;
  for q in select * from jsonb_array_elements(t.questions) loop
    if q ->> 'type' = 'mcq' then ms := ms + _mark(q, _answers ->> (q ->> 'id')); end if;
  end loop;
  insert into test_attempts (email, test_id, answers, mcq_score, mcq_max, written_max, max_score)
    values (e, _id, _answers, ms, _test_max(t.questions, 'mcq'), _test_max(t.questions, 'written'),
            _test_max(t.questions, 'mcq') + _test_max(t.questions, 'written')) returning id into aid;
  return _test_review(aid);
end $$;

-- Pick up an attempt that was submitted but not yet self-marked.
create or replace function public.resume_topic_test(_attempt bigint) returns json
language plpgsql security definer set search_path = public as $$
begin
  if not exists (select 1 from test_attempts where id = _attempt and email = my_key() and finalized_at is null) then
    raise exception 'Attempt not found';
  end if;
  return _test_review(_attempt);
end $$;

-- Student: a finished attempt in full, for looking back at.
create or replace function public.my_test_attempt(_attempt bigint) returns json
language plpgsql security definer set search_path = public as $$
declare a test_attempts; r json;
begin
  select * into a from test_attempts where id = _attempt and email = my_key() and finalized_at is not null;
  if not found then raise exception 'Attempt not found'; end if;
  r := _test_review(_attempt);
  return json_build_object('review', r, 'score', a.score, 'max', a.max_score, 'pct', a.pct, 'written', a.written_score, 'written_max', a.written_max,
                           'mcq', a.mcq_score, 'mcq_max', a.mcq_max, 'at', a.finalized_at, 'ticks', a.result -> 'written');
end $$;

-- The student ticks the mark points they earned; the server adds them up (capped at each question's marks).
create or replace function public.finalize_topic_test(_attempt bigint, _ticks jsonb) returns json
language plpgsql security definer set search_path = public as $$
declare a test_attempts; t topic_tests; q jsonb; p jsonb; i int; got int; ws int := 0; items jsonb := '[]'::jsonb; tot int; pc int;
begin
  select * into a from test_attempts where id = _attempt and email = my_key();
  if not found then raise exception 'Attempt not found'; end if;
  if a.finalized_at is not null then raise exception 'This attempt is already marked'; end if;
  select * into t from topic_tests where id = a.test_id;
  for q in select * from jsonb_array_elements(t.questions) loop
    if q ->> 'type' = 'mcq' then continue; end if;
    got := 0; i := 0;
    for p in select * from jsonb_array_elements(q -> 'points') loop
      if coalesce(_ticks -> (q ->> 'id'), '[]'::jsonb) @> to_jsonb(i) then got := got + coalesce((p ->> 'm')::int, 1); end if;
      i := i + 1;
    end loop;
    got := least(got, (q ->> 'marks')::int);
    ws := ws + got;
    items := items || jsonb_build_array(jsonb_build_object('id', q ->> 'id', 'got', got, 'max', (q ->> 'marks')::int,
      'topic', q ->> 'topic', 'ticks', coalesce(_ticks -> (q ->> 'id'), '[]'::jsonb)));
  end loop;
  tot := a.mcq_score + ws;
  pc := case when a.max_score = 0 then 0 else round(100.0 * tot / a.max_score) end;
  update test_attempts set written_score = ws, score = tot, pct = pc, result = jsonb_build_object('written', items), finalized_at = now() where id = _attempt;
  return json_build_object('score', tot, 'max', a.max_score, 'pct', pc, 'mcq', a.mcq_score, 'mcq_max', a.mcq_max, 'written', ws, 'written_max', a.written_max);
end $$;

-- Student: every finished attempt, oldest first, for the tracker and charts.
create or replace function public.my_test_attempts() returns json
language sql stable security definer set search_path = public as $$
  select coalesce(json_agg(json_build_object('id', a.id, 'test', a.test_id, 'title', t.title, 'course', split_part(a.test_id, '/', 1),
           'pct', a.pct, 'score', a.score, 'max', a.max_score, 'mcq', a.mcq_score, 'mcq_max', a.mcq_max,
           'written', a.written_score, 'written_max', a.written_max, 'at', a.finalized_at) order by a.finalized_at), '[]'::json)
  from test_attempts a join topic_tests t on t.id = a.test_id
  where a.email = my_key() and a.finalized_at is not null
$$;

-- Admin: everyone's finished attempts.
create or replace function public.admin_test_attempts() returns json
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'Admins only'; end if;
  return (select coalesce(json_agg(json_build_object('email', a.email, 'test', a.test_id, 'title', t.title, 'pct', a.pct, 'score', a.score,
            'max', a.max_score, 'at', a.finalized_at) order by a.finalized_at desc), '[]'::json)
          from test_attempts a join topic_tests t on t.id = a.test_id where a.finalized_at is not null);
end $$;

-- ========== v12: teacher dashboard, classes, mark schemes, plan page ==========
-- A teacher's own classes. A class belongs to one teacher at one school or tutor licence; its members are that licence's students.
create table if not exists public.teacher_classes (
  id            bigint generated always as identity primary key,
  school_id     text not null references public.schools (id) on delete cascade,
  teacher_email text not null check (teacher_email = lower(teacher_email)),
  name          text not null check (length(trim(name)) > 0),
  subject       text,                          -- optional: one of ig-econ, ig-cs, a-econ, a-cs
  created_at    timestamptz not null default now()
);
create table if not exists public.teacher_class_members (
  class_id bigint not null references public.teacher_classes (id) on delete cascade,
  email    text not null references public.profiles (email) on delete cascade on update cascade,
  primary key (class_id, email)
);
alter table public.teacher_classes enable row level security;          -- reads and writes only through the functions below
alter table public.teacher_class_members enable row level security;
drop policy if exists teacher_classes_admin on public.teacher_classes;
create policy teacher_classes_admin on public.teacher_classes for all using (is_admin()) with check (is_admin());
drop policy if exists teacher_class_members_admin on public.teacher_class_members;
create policy teacher_class_members_admin on public.teacher_class_members for all using (is_admin()) with check (is_admin());

-- School or tutor teacher: their own classes with member emails.
create or replace function public.teacher_classes() returns json
language plpgsql security definer set search_path = public as $$
declare sid text := my_school(); e text := lower(auth.jwt() ->> 'email');
begin
  if sid is null then raise exception 'Licence teachers only'; end if;
  return coalesce((select json_agg(json_build_object('id', c.id, 'name', c.name, 'subject', c.subject, 'code', c.join_code,
            'members', coalesce((select json_agg(m.email order by m.email) from teacher_class_members m where m.class_id = c.id), '[]'::json)) order by c.name)
          from teacher_classes c where c.school_id = sid and c.teacher_email = e), '[]'::json);
end $$;

-- Create (_id null) or update a class and replace its members. Members must be students of the teacher's own licence.
create or replace function public.teacher_save_class(_id bigint, _name text, _subject text, _members text[]) returns bigint
language plpgsql security definer set search_path = public as $$
declare sid text := my_school(); e text := lower(auth.jwt() ->> 'email'); cid bigint := _id;
begin
  if sid is null then raise exception 'Licence teachers only'; end if;
  if length(trim(coalesce(_name, ''))) = 0 then raise exception 'Give the class a name'; end if;
  if _subject is not null and _subject not in ('ig-econ', 'ig-cs', 'a-econ', 'a-cs') then raise exception 'Unknown subject'; end if;
  if cid is null then
    insert into teacher_classes (school_id, teacher_email, name, subject) values (sid, e, trim(_name), _subject) returning id into cid;
  else
    update teacher_classes set name = trim(_name), subject = _subject where id = cid and school_id = sid and teacher_email = e;
    if not found then raise exception 'Class not found'; end if;
  end if;
  delete from teacher_class_members where class_id = cid;
  insert into teacher_class_members (class_id, email)
    select distinct cid, p.email from profiles p where p.school_id = sid and p.email = any (select lower(x) from unnest(coalesce(_members, '{}'::text[])) x);
  return cid;
end $$;

create or replace function public.teacher_delete_class(_id bigint) returns void
language plpgsql security definer set search_path = public as $$
begin
  if my_school() is null then raise exception 'Licence teachers only'; end if;
  delete from class_taught where teacher_email = lower(auth.jwt() ->> 'email') and class_key = _id::text
    and exists (select 1 from teacher_classes where id = _id and school_id = my_school() and teacher_email = lower(auth.jwt() ->> 'email'));
  delete from teacher_classes where id = _id and school_id = my_school() and teacher_email = lower(auth.jwt() ->> 'email');
end $$;

-- School or tutor teacher: every finished topic test attempt by their students, oldest first.
create or replace function public.school_test_attempts() returns json
language plpgsql security definer set search_path = public as $$
declare sid text := my_school();
begin
  if sid is null then raise exception 'Licence teachers only'; end if;
  return coalesce((select json_agg(json_build_object('email', a.email, 'test', a.test_id, 'title', t.title, 'course', split_part(a.test_id, '/', 1),
            'pct', a.pct, 'score', a.score, 'max', a.max_score, 'mcq', a.mcq_score, 'mcq_max', a.mcq_max,
            'written', a.written_score, 'written_max', a.written_max, 'at', a.finalized_at) order by a.finalized_at)
          from test_attempts a join topic_tests t on t.id = a.test_id join profiles p on p.email = a.email
          where p.school_id = sid and a.finalized_at is not null), '[]'::json);
end $$;

-- Teachers: a topic test with its answer key, mark points and model answers. School and tutor teachers need a live licence
-- that covers the subject at Full tier; co-teachers and admins can open any test.
create or replace function public.staff_topic_test(_id text) returns json
language plpgsql security definer set search_path = public as $$
declare t topic_tests; st school_teachers; sc schools; c text := split_part(_id, '/', 1);
begin
  if not _is_staff() then raise exception 'Teachers only'; end if;
  select * into st from school_teachers where email = lower(auth.jwt() ->> 'email');
  if found then
    select * into sc from schools where id = st.school_id;
    if not (sc.expires_at is null or sc.expires_at > now()) or not (c = any (sc.products)) or tier_rank(sc.tier) < tier_rank('full') then
      return json_build_object('id', _id, 'locked', 'full');
    end if;
  end if;
  select * into t from topic_tests where id = _id;
  if not found then return null; end if;
  return json_build_object('id', t.id, 'title', t.title, 'questions', t.questions);
end $$;

-- Admin: the same view of attempts as school_test_attempts, for the admin's own classes.
-- (admin_test_attempts above already returns every student's attempts; no new function needed.)

-- Signed-in user: their own payments, newest first, for the plan page.
create or replace function public.my_payments() returns json
language sql stable security definer set search_path = public as $$
  select coalesce(json_agg(json_build_object('txn', p.txn_id, 'product', p.product, 'tier', p.tier, 'amount', p.amount, 'currency', p.currency,
           'status', p.status, 'at', p.created_at) order by p.created_at desc), '[]'::json)
  from payments p
  where p.email = lower(auth.jwt() ->> 'email') or p.email = my_key()
$$;

-- Teachers can mark an assessed lesson taught (students still complete those by passing the assessment).
drop policy if exists progress_insert on public.progress;
create policy progress_insert on public.progress
  for insert with check (email = my_key() and is_member() and (_is_staff() or not has_assessment(slug)));
drop policy if exists progress_delete on public.progress;
create policy progress_delete on public.progress
  for delete using (email = my_key() and (_is_staff() or not has_assessment(slug)));

-- Per-class "taught" ticks. class_key is a teacher_classes id (school and tutor teachers) or one of the admin's class groups
-- (ig1-cs, ig2-cs, ig2-econ, a-cs, a-econ). A teacher's own progress row stays as "taught to at least one class".
create table if not exists public.class_taught (
  teacher_email text not null check (teacher_email = lower(teacher_email)),
  class_key     text not null,
  slug          text not null,
  taught_at     timestamptz not null default now(),
  primary key (teacher_email, class_key, slug)
);
alter table public.class_taught enable row level security;   -- reads and writes only through the functions below
drop policy if exists class_taught_admin on public.class_taught;
create policy class_taught_admin on public.class_taught for all using (is_admin()) with check (is_admin());

create or replace function public.my_taught() returns json
language plpgsql security definer set search_path = public as $$
begin
  if not _is_staff() then raise exception 'Teachers only'; end if;
  return coalesce((select json_agg(json_build_object('class', class_key, 'slug', slug, 'at', taught_at))
                   from class_taught where teacher_email = lower(auth.jwt() ->> 'email')), '[]'::json);
end $$;

create or replace function public.set_taught(_class text, _slugs text[], _taught boolean) returns void
language plpgsql security definer set search_path = public as $$
declare e text := lower(auth.jwt() ->> 'email');
begin
  if not _is_staff() then raise exception 'Teachers only'; end if;
  if is_admin() then
    if _class not in ('ig1-cs', 'ig2-cs', 'ig2-econ', 'a-cs', 'a-econ') then raise exception 'Unknown class'; end if;
  elsif not exists (select 1 from teacher_classes where id::text = _class and school_id = my_school() and teacher_email = e) then
    raise exception 'Class not found';
  end if;
  if _taught then
    insert into class_taught (teacher_email, class_key, slug) select e, _class, x from unnest(_slugs) x on conflict do nothing;
  else
    delete from class_taught where teacher_email = e and class_key = _class and slug = any (_slugs);
  end if;
end $$;

-- ========== Reminders: a teacher nudges students to take an assessment or topic test ==========
-- Shown on the student's dashboard until they take the item or dismiss it. One reminder per teacher, student and item per day.
create table if not exists public.reminders (
  id            bigint generated always as identity primary key,
  student_email text not null references public.profiles (email) on delete cascade on update cascade,
  teacher_email text not null,
  teacher_name  text not null,
  kind          text not null check (kind in ('assessment', 'test')),
  item          text not null,                 -- artifact slug (assessment) or topic test id
  created_at    timestamptz not null default now(),
  dismissed_at  timestamptz
);
create index if not exists reminders_student on public.reminders (student_email) where dismissed_at is null;
alter table public.reminders enable row level security;   -- reads and writes only through the functions below
drop policy if exists reminders_admin on public.reminders;
create policy reminders_admin on public.reminders for all using (is_admin()) with check (is_admin());

create or replace function public._reminder_done(_email text, _kind text, _item text) returns boolean
language sql stable security definer set search_path = public as $$
  select case _kind
    when 'assessment' then exists (select 1 from assessment_attempts where email = _email and slug = _item and reset_at is null)
    else exists (select 1 from test_attempts where email = _email and test_id = _item and finalized_at is not null) end
$$;

-- Teacher or admin: remind students who have not taken the item yet. Returns how many reminders were sent.
create or replace function public.send_reminders(_emails text[], _kind text, _item text) returns int
language plpgsql security definer set search_path = public as $$
declare e text := lower(auth.jwt() ->> 'email'); sid text := my_school(); tname text; n int := 0; s text;
begin
  if not (is_admin() or sid is not null) then raise exception 'Teachers only'; end if;
  if _kind not in ('assessment', 'test') then raise exception 'Unknown kind'; end if;
  tname := coalesce((select name from admins where email = e), (select name from school_teachers where email = e), 'Your teacher');
  foreach s in array coalesce(_emails, '{}'::text[]) loop
    s := lower(s);
    continue when not exists (select 1 from profiles where email = s and (sid is null or school_id = sid));
    continue when _reminder_done(s, _kind, _item);
    continue when exists (select 1 from reminders where student_email = s and teacher_email = e and kind = _kind and item = _item and created_at > now() - interval '1 day');
    insert into reminders (student_email, teacher_email, teacher_name, kind, item) values (s, e, tname, _kind, _item);
    n := n + 1;
  end loop;
  return n;
end $$;

-- Teacher: reminders they sent in the last 30 days (latest per student and item), so the screen can say "reminded 2 days ago".
create or replace function public.my_sent_reminders() returns json
language plpgsql security definer set search_path = public as $$
begin
  if not _is_staff() then raise exception 'Teachers only'; end if;
  return coalesce((select json_agg(json_build_object('email', x.student_email, 'kind', x.kind, 'item', x.item, 'at', x.created_at))
    from (select distinct on (student_email, kind, item) student_email, kind, item, created_at from reminders
           where teacher_email = lower(auth.jwt() ->> 'email') and created_at > now() - interval '30 days'
           order by student_email, kind, item, created_at desc) x), '[]'::json);
end $$;

-- Student: open reminders for things they have not taken yet, newest first.
create or replace function public.my_reminders() returns json
language sql stable security definer set search_path = public as $$
  select coalesce(json_agg(json_build_object('id', x.id, 'kind', x.kind, 'item', x.item, 'teacher', x.teacher_name, 'at', x.created_at) order by x.created_at desc), '[]'::json)
  from (select distinct on (kind, item) id, kind, item, teacher_name, created_at from reminders
         where student_email = my_key() and dismissed_at is null and not _reminder_done(student_email, kind, item)
         order by kind, item, created_at desc) x
$$;

create or replace function public.dismiss_reminder(_id bigint) returns void
language sql security definer set search_path = public as $$
  update reminders r set dismissed_at = now()
   from reminders o where o.id = _id and o.student_email = my_key()
    and r.student_email = o.student_email and r.kind = o.kind and r.item = o.item and r.dismissed_at is null
$$;


-- ========== v13: class join codes, homework ==========
-- Join codes: a teacher shares a short code for a class. A new student signs up with it (choosing their own password, which
-- the teacher never sees); a student who already has an account enters it on their dashboard. Either way they join the
-- teacher's licence (seat limits apply) and the class.
alter table public.teacher_classes add column if not exists join_code text;
create unique index if not exists teacher_classes_join_code on public.teacher_classes (join_code) where join_code is not null;

create or replace function public._join_code() returns text
language plpgsql volatile security definer set search_path = public, extensions as $$
declare c text; b bytea;
begin
  loop
    b := gen_random_bytes(7);
    c := (select string_agg(substr('ABCDEFGHJKMNPQRSTUVWXYZ23456789', 1 + get_byte(b, i) % 31, 1), '') from generate_series(0, 6) i);
    exit when not exists (select 1 from teacher_classes where join_code = c);
  end loop;
  return c;
end $$;

create or replace function public._code_class(_code text) returns public.teacher_classes
language sql stable security definer set search_path = public as $$
  select * from teacher_classes where join_code = upper(regexp_replace(coalesce(_code, ''), '[^A-Za-z0-9]', '', 'g'))
$$;

-- Teacher: the class's code. _action 'get' makes one if there is none, 'new' replaces it (the old one stops working), 'off' removes it.
create or replace function public.teacher_class_code(_id bigint, _action text default 'get') returns text
language plpgsql security definer set search_path = public as $$
declare c teacher_classes;
begin
  select * into c from teacher_classes where id = _id and school_id = my_school() and teacher_email = lower(auth.jwt() ->> 'email');
  if not found then raise exception 'Class not found'; end if;
  if _action = 'off' then update teacher_classes set join_code = null where id = _id; return null; end if;
  if _action = 'new' or c.join_code is null then
    c.join_code := _join_code();
    update teacher_classes set join_code = c.join_code where id = _id;
  end if;
  return c.join_code;
end $$;

-- Anyone: what a code joins, so the join page can show it before signing up. Null if the code is unknown.
create or replace function public.join_preview(_code text) returns json
language plpgsql stable security definer set search_path = public as $$
declare c teacher_classes; sc schools;
begin
  c := _code_class(_code);
  if c.id is null then return null; end if;
  select * into sc from schools where id = c.school_id;
  return json_build_object('class', c.name, 'subject', c.subject, 'teacher', (select name from school_teachers where email = c.teacher_email),
                           'open', sc.expires_at is null or sc.expires_at > now());
end $$;

-- Put a student in a code's class and on its licence. Subjects: the class subject is added to what they hold there
-- (a class with no subject gives the licence's subjects).
create or replace function public._join_class(_c public.teacher_classes, _email text) returns void
language plpgsql security definer set search_path = public as $$
declare p profiles; sc schools; subs text[];
begin
  select * into sc from schools where id = _c.school_id;
  if sc.expires_at is not null and sc.expires_at <= now() then raise exception 'This class is not taking new students right now. Ask your teacher.'; end if;
  select * into p from profiles where email = _email;
  if p.school_id is not null and p.school_id <> _c.school_id then
    raise exception 'You are already linked to %. Ask that teacher to remove you first.', (select name from schools where id = p.school_id);
  end if;
  subs := case when _c.subject is null then null
               when p.school_id is null then array[_c.subject]
               when p.school_subjects is null then null
               else array(select distinct x from unnest(p.school_subjects || _c.subject) x order by x) end;
  update profiles set school_id = _c.school_id, school_subjects = subs where email = _email;
  insert into teacher_class_members (class_id, email) values (_c.id, _email) on conflict do nothing;
end $$;

-- Anyone: make a student account with a class code. The student's own password is never stored for the teacher to see.
create or replace function public.join_signup(_code text, _name text, _email text, _password text) returns json
language plpgsql security definer set search_path = public as $$
declare c teacher_classes; e text := lower(trim(coalesce(_email, '')));
begin
  c := _code_class(_code);
  if c.id is null then raise exception 'That class code was not found. Check it with your teacher.'; end if;
  if length(trim(coalesce(_name, ''))) = 0 then raise exception 'Enter your name'; end if;
  if e !~ '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$' then raise exception 'Enter a valid email address'; end if;
  if length(coalesce(_password, '')) < 8 then raise exception 'Choose a password of at least 8 characters'; end if;
  if exists (select 1 from admins where email = e) or exists (select 1 from teachers where email = e)
     or exists (select 1 from school_teachers where email = e) or exists (select 1 from profiles where email = e or email2 = e) then
    raise exception 'This email already has an account. Sign in, then enter the class code on your dashboard.';
  end if;
  insert into profiles (email, name, password) values (e, left(trim(_name), 80), _password);
  perform _join_class(c, e);
  perform _create_login(e, _password);
  update profiles set password = '' where email = e;
  return json_build_object('class', c.name);
end $$;

-- Signed-in student: join a class with its code.
create or replace function public.join_class(_code text) returns json
language plpgsql security definer set search_path = public as $$
declare c teacher_classes; e text := my_key();
begin
  if e is null or not exists (select 1 from profiles where email = e) then raise exception 'Sign in first'; end if;
  if _is_staff() then raise exception 'Teacher accounts cannot join a class'; end if;
  c := _code_class(_code);
  if c.id is null then raise exception 'That class code was not found. Check it with your teacher.'; end if;
  perform _join_class(c, e);
  return json_build_object('class', c.name, 'teacher', (select name from school_teachers where email = c.teacher_email));
end $$;

-- Signed-in student: leave the teacher they joined with a code (Teacher plans only; a school's students are managed by the school).
create or replace function public.leave_teacher() returns void
language plpgsql security definer set search_path = public as $$
declare e text := my_key(); sid text;
begin
  select p.school_id into sid from profiles p join schools s on s.id = p.school_id where p.email = e and s.student_tier = 'free';
  if sid is null then raise exception 'Nothing to leave'; end if;
  delete from teacher_class_members m using teacher_classes c where c.id = m.class_id and c.school_id = sid and m.email = e;
  update profiles set school_id = null, school_subjects = null where email = e;
end $$;

revoke all on function public._join_code() from public, anon, authenticated;
revoke all on function public._code_class(text) from public, anon, authenticated;
revoke all on function public._join_class(public.teacher_classes, text) from public, anon, authenticated;

-- Homework: a teacher sets lessons, topic tests and assessments for a class, due on a date. Each student gets a row, so one
-- student can have their own deadline or be excused (absent, joined late) without changing the class's. Completion is not
-- stored: a lesson counts when it is complete, a test or assessment when it has been taken.
create table if not exists public.homework (
  id            bigint generated always as identity primary key,
  teacher_email text not null check (teacher_email = lower(teacher_email)),
  school_id     text references public.schools (id) on delete cascade,   -- null for the admin's own groups
  class_key     text,                     -- teacher_classes id or an admin group; null = picked students only
  title         text not null check (length(trim(title)) > 0),
  note          text,
  items         jsonb not null default '[]'::jsonb,   -- [{"k": "lesson" | "test" | "assessment", "id": slug or test id}]
  due_at        timestamptz not null,
  created_at    timestamptz not null default now()
);
create table if not exists public.homework_students (
  homework_id bigint not null references public.homework (id) on delete cascade,
  email       text not null references public.profiles (email) on delete cascade on update cascade,
  due_at      timestamptz,                -- this student's own deadline; null = the homework's
  excused     boolean not null default false,
  nudged_at   timestamptz,                -- last reminder from the teacher
  primary key (homework_id, email)
);
create index if not exists homework_students_email on public.homework_students (email);
create index if not exists homework_teacher on public.homework (teacher_email);
alter table public.homework enable row level security;            -- reads and writes only through the functions below
alter table public.homework_students enable row level security;
drop policy if exists homework_admin on public.homework;
create policy homework_admin on public.homework for all using (is_admin()) with check (is_admin());
drop policy if exists homework_students_admin on public.homework_students;
create policy homework_students_admin on public.homework_students for all using (is_admin()) with check (is_admin());

-- Teacher or admin: everything they have set, with each student's row.
create or replace function public.teacher_homework() returns json
language plpgsql security definer set search_path = public as $$
declare e text := lower(auth.jwt() ->> 'email');
begin
  if not (is_admin() or my_school() is not null) then raise exception 'Teachers only'; end if;
  return coalesce((select json_agg(json_build_object('id', h.id, 'class', h.class_key, 'title', h.title, 'note', h.note, 'items', h.items,
            'due', h.due_at, 'at', h.created_at,
            'students', coalesce((select json_agg(json_build_object('email', s.email, 'due', s.due_at, 'excused', s.excused, 'nudged', s.nudged_at))
                                    from homework_students s where s.homework_id = h.id), '[]'::json)) order by h.due_at desc)
          from homework h where h.teacher_email = e and (h.school_id is not distinct from my_school())), '[]'::json);
end $$;

-- Create (_id null) or update homework. _students is the full list it is set for; students dropped from the list lose it,
-- the rest keep their own deadlines and excusals.
create or replace function public.teacher_save_homework(_id bigint, _class text, _title text, _note text, _items jsonb, _due timestamptz, _students text[]) returns bigint
language plpgsql security definer set search_path = public as $$
declare e text := lower(auth.jwt() ->> 'email'); sid text := my_school(); hid bigint := _id; who text[];
begin
  if not (is_admin() or sid is not null) then raise exception 'Teachers only'; end if;
  if length(trim(coalesce(_title, ''))) = 0 then raise exception 'Give the homework a title'; end if;
  if _due is null then raise exception 'Choose a due date'; end if;
  if jsonb_typeof(_items) <> 'array' or jsonb_array_length(_items) = 0 then raise exception 'Add at least one lesson, test or assessment'; end if;
  if jsonb_array_length(_items) > 30 then raise exception 'Too many items: 30 at most'; end if;
  if exists (select 1 from jsonb_array_elements(_items) x where not (x ->> 'k' in ('lesson', 'test', 'assessment')) or coalesce(x ->> 'id', '') = '') then
    raise exception 'Unknown homework item';
  end if;
  if _class is not null and not (
       (is_admin() and _class in ('ig1-cs', 'ig2-cs', 'ig2-econ', 'a-cs', 'a-econ'))
    or exists (select 1 from teacher_classes where id::text = _class and school_id = sid and teacher_email = e)) then
    raise exception 'Class not found';
  end if;
  who := array(select distinct p.email from profiles p where p.email = any (select lower(x) from unnest(coalesce(_students, '{}'::text[])) x)
                 and (case when sid is null then is_admin() else p.school_id = sid end));
  if cardinality(who) = 0 then raise exception 'Choose at least one student'; end if;
  if hid is null then
    insert into homework (teacher_email, school_id, class_key, title, note, items, due_at)
      values (e, sid, _class, trim(_title), nullif(trim(coalesce(_note, '')), ''), _items, _due) returning id into hid;
  else
    update homework set class_key = _class, title = trim(_title), note = nullif(trim(coalesce(_note, '')), ''), items = _items, due_at = _due
     where id = hid and teacher_email = e;
    if not found then raise exception 'Homework not found'; end if;
    delete from homework_students where homework_id = hid and not (email = any (who));
  end if;
  insert into homework_students (homework_id, email) select hid, x from unnest(who) x on conflict do nothing;
  return hid;
end $$;

-- Teacher: one student's deadline (null = the class deadline) and whether they are excused.
create or replace function public.teacher_homework_student(_id bigint, _email text, _due timestamptz, _excused boolean) returns void
language plpgsql security definer set search_path = public as $$
begin
  update homework_students s set due_at = _due, excused = coalesce(_excused, false)
    from homework h where h.id = s.homework_id and h.id = _id and h.teacher_email = lower(auth.jwt() ->> 'email') and s.email = lower(_email);
  if not found then raise exception 'Not found'; end if;
end $$;

-- Teacher: flag the homework on these students' dashboards as a reminder. Returns how many were reminded.
create or replace function public.teacher_nudge_homework(_id bigint, _emails text[]) returns int
language plpgsql security definer set search_path = public as $$
declare n int;
begin
  update homework_students s set nudged_at = now()
    from homework h where h.id = s.homework_id and h.id = _id and h.teacher_email = lower(auth.jwt() ->> 'email')
     and s.email = any (select lower(x) from unnest(_emails) x) and not s.excused;
  get diagnostics n = row_count;
  return n;
end $$;

create or replace function public.teacher_delete_homework(_id bigint) returns void
language sql security definer set search_path = public as $$
  delete from homework where id = _id and teacher_email = lower(auth.jwt() ->> 'email')
$$;

-- Student: homework set for them (not excused) that was due in the last 60 days or is still to come, soonest first.
create or replace function public.my_homework() returns json
language sql stable security definer set search_path = public as $$
  select coalesce(json_agg(json_build_object('id', h.id, 'title', h.title, 'note', h.note, 'items', h.items, 'due', coalesce(s.due_at, h.due_at),
           'at', h.created_at, 'nudged', s.nudged_at,
           'teacher', coalesce((select name from school_teachers where email = h.teacher_email), (select name from admins where email = h.teacher_email), 'Your teacher'))
           order by coalesce(s.due_at, h.due_at)), '[]'::json)
  from homework_students s join homework h on h.id = s.homework_id
  where s.email = my_key() and not s.excused and coalesce(s.due_at, h.due_at) > now() - interval '60 days'
    and (h.school_id is null or h.school_id = (select school_id from profiles where email = my_key()))
$$;

-- Teacher plans bought before v13 had no student seats. Give them the Teacher plan's student terms (only rows still on 0 seats).
update public.schools set student_tier = 'free', student_tests = true, seats = 60
 where kind = 'tutor' and seats = 0 and note like 'Paddle %';


-- ========== v14: gifts, managed from the admin Access panel ==========
-- A gift is a manual entitlement: any subject (or All-Access, product 'school-all') at a tier, optionally until a date.
-- It never touches Paddle and nobody is charged. Ticked subjects on a profile are gifts too, so the two stay in step.
create or replace function public.admin_set_gift(_email text, _product text, _tier text, _expires timestamptz default null, _note text default null) returns void
language plpgsql security definer set search_path = public as $$
declare e text := lower(_email);
begin
  if not is_admin() then raise exception 'Admins only'; end if;
  if not exists (select 1 from profiles where email = e) then raise exception 'No such student'; end if;
  if not exists (select 1 from products where id = _product) then raise exception 'Unknown product'; end if;
  if _tier not in ('basic', 'full', 'vip') then raise exception 'Unknown tier'; end if;
  if _product in ('ig-econ', 'ig-cs', 'a-econ', 'a-cs') then
    update profiles set subjects = array(select distinct x from unnest(subjects || _product) x order by x) where email = e and not (_product = any (subjects));
  end if;
  insert into entitlements (email, product, source, plan, tier, expires_at, note)
    values (e, _product, 'manual', 'free', _tier, _expires, nullif(trim(coalesce(_note, '')), ''))
    on conflict (email, product, source) do update
      set tier = excluded.tier, expires_at = excluded.expires_at, note = excluded.note, starts_at = least(entitlements.starts_at, now());
end $$;

create or replace function public.admin_remove_gift(_email text, _product text) returns void
language plpgsql security definer set search_path = public as $$
declare e text := lower(_email);
begin
  if not is_admin() then raise exception 'Admins only'; end if;
  update profiles set subjects = array_remove(subjects, _product) where email = e and _product = any (subjects);
  delete from entitlements where email = e and product = _product and source = 'manual';
end $$;


-- ========== v15: free accounts from the sign-up form ==========
-- Anyone can make a free account: free sample lessons, saved progress, and a class code later if they get one.
-- This puts them on the roster; the page then calls Supabase sign-up, gate_signup lets it through (and drops the
-- password from the profile), and Supabase emails a confirmation link before they can sign in.
-- An unconfirmed free account can be claimed again, so nobody can squat an address they do not own.
create or replace function public.free_signup(_name text, _email text, _password text) returns void
language plpgsql security definer set search_path = public, auth as $$
declare e text := lower(trim(coalesce(_email, ''))); p profiles;
begin
  if length(trim(coalesce(_name, ''))) = 0 then raise exception 'Enter your name'; end if;
  if e !~ '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$' then raise exception 'Enter a valid email address'; end if;
  if length(coalesce(_password, '')) < 8 then raise exception 'Choose a password of at least 8 characters'; end if;
  if exists (select 1 from admins where email = e) or exists (select 1 from teachers where email = e) or exists (select 1 from school_teachers where email = e) then
    raise exception 'This email already has an account. Sign in, or use Forgot your password.';
  end if;
  select * into p from profiles where email = e or email2 = e;
  if found then
    if not p.self_signup or p.email <> e or exists (select 1 from auth.users where email = e and email_confirmed_at is not null) then
      raise exception 'This email already has an account. Sign in, or use Forgot your password.';
    end if;
    delete from auth.users where email = e;   -- unconfirmed: start again with the new details
    update profiles set name = left(trim(_name), 80), password = _password where email = e;
    return;
  end if;
  insert into profiles (email, name, password, self_signup) values (e, left(trim(_name), 80), _password, true);
end $$;


-- ========== v16: free student places follow the class ==========
-- A student on a Teacher Pro licence (student_tests) may take topic tests and assessments only for the courses of the
-- classes they are in. A class with no subject ("Mixed or not set") opens every course on the licence. Homework set to
-- them always opens its own course, so set work can never be locked. Students with their own Full access are unaffected.
-- Last in the file because it reads the class and homework tables; it replaces the v13 can_assess above.
create or replace function public.can_assess(_email text, _courses text[]) returns boolean
language sql stable security definer set search_path = public as $$
  select tier_at_least(_email, _courses, 'full') or exists (
    select 1 from profiles p join schools s on s.id = p.school_id,
           unnest(case when s.per_subject then school_student_subjects(s.products, p.school_subjects) else s.products end) c
     where (p.email = _email or p.email2 = _email) and s.student_tests and (s.expires_at is null or s.expires_at > now())
       and c = any (_courses)
       and (exists (select 1 from teacher_class_members m join teacher_classes tc on tc.id = m.class_id
                     where m.email = p.email and tc.school_id = s.id and (tc.subject is null or tc.subject = c))
         or exists (select 1 from homework_students hs join homework h on h.id = hs.homework_id,
                           jsonb_array_elements(h.items) i
                     where hs.email = p.email and not hs.excused and h.school_id = s.id
                       and ((i ->> 'k' = 'test' and split_part(i ->> 'id', '/', 1) = c)
                         or (i ->> 'k' = 'assessment'
                             and exists (select 1 from artifact_courses ac where ac.slug = i ->> 'id' and c = any (ac.courses)))))))
$$;


-- ========== v17: access-check helpers are internal ==========
-- These take any email address and answer what that person can open, so outside callers must not run them. Only our own
-- SECURITY DEFINER functions use them (they run as the owner, so this does not affect them). No policy or view calls them.
revoke execute on function public.can_assess(text, text[]) from public, anon, authenticated;
revoke execute on function public.tier_at_least(text, text[], text) from public, anon, authenticated;
revoke execute on function public.school_access(text) from public, anon, authenticated;
revoke execute on function public.effective_subjects(text) from public, anon, authenticated;
revoke execute on function public._reminder_done(text, text, text) from public, anon, authenticated;


-- ========== v18: flag listed passwords that no longer work ==========
-- Admin only. Returns students whose password on the list does not open one of their logins (usually because they changed
-- it themselves). It returns email addresses only: no password or hash leaves the database.
create or replace function public.admin_stale_passwords() returns setof text
language plpgsql security definer set search_path = public, extensions, auth as $$
begin
  if is_admin() is not true then raise exception 'Admins only'; end if;
  return query
    select p.email from profiles p
     where coalesce(p.password, '') <> ''
       and exists (select 1 from auth.users u where lower(u.email) in (p.email, p.email2)
                    and u.encrypted_password <> crypt(p.password, u.encrypted_password));
end $$;
revoke execute on function public.admin_stale_passwords() from public, anon;
grant execute on function public.admin_stale_passwords() to authenticated;


-- ========== v19: the same flag for licence teachers and tutors ==========
-- Their own students only, matching the passwords school_dashboard already shows them. Emails only come back.
create or replace function public.school_stale_passwords() returns setof text
language plpgsql security definer set search_path = public, extensions, auth as $$
declare sid text := my_school();
begin
  if sid is null then raise exception 'Licence teachers only'; end if;
  return query
    select p.email from profiles p
     where p.school_id = sid and coalesce(p.password, '') <> ''
       and exists (select 1 from auth.users u where lower(u.email) in (p.email, p.email2)
                    and u.encrypted_password <> crypt(p.password, u.encrypted_password));
end $$;
revoke execute on function public.school_stale_passwords() from public, anon;
grant execute on function public.school_stale_passwords() to authenticated;

-- ========== v20: teaching order per group ==========
-- The units of the group's subject in the order its teacher wants to teach them; null or empty = syllabus order.
alter table public.teacher_classes add column if not exists teach_order text[];

create or replace function public.teacher_classes() returns json
language plpgsql security definer set search_path = public as $$
declare sid text := my_school(); e text := lower(auth.jwt() ->> 'email');
begin
  if sid is null then raise exception 'Licence teachers only'; end if;
  return coalesce((select json_agg(json_build_object('id', c.id, 'name', c.name, 'subject', c.subject, 'code', c.join_code,
            'order', coalesce(to_json(c.teach_order), '[]'::json),
            'members', coalesce((select json_agg(m.email order by m.email) from teacher_class_members m where m.class_id = c.id), '[]'::json)) order by c.name)
          from teacher_classes c where c.school_id = sid and c.teacher_email = e), '[]'::json);
end $$;

create or replace function public.teacher_set_order(_id bigint, _order text[]) returns void
language plpgsql security definer set search_path = public as $$
declare sid text := my_school(); e text := lower(auth.jwt() ->> 'email');
begin
  if sid is null then raise exception 'Licence teachers only'; end if;
  update teacher_classes set teach_order = case when coalesce(cardinality(_order), 0) = 0 then null else _order end
   where id = _id and school_id = sid and teacher_email = e;
  if not found then raise exception 'Group not found'; end if;
end $$;
revoke execute on function public.teacher_set_order(bigint, text[]) from public, anon;
grant execute on function public.teacher_set_order(bigint, text[]) to authenticated;


-- ========== v17: where free sign-ups came from ==========
-- The site remembers the campaign tag (utm_source, utm_medium, utm_campaign) and the referring site from a visitor's
-- first visit, and free_signup saves them on the profile. Admins read a summary with admin_signup_sources.
alter table public.profiles add column if not exists utm_source    text check (length(utm_source) <= 60);
alter table public.profiles add column if not exists utm_medium    text check (length(utm_medium) <= 60);
alter table public.profiles add column if not exists utm_campaign  text check (length(utm_campaign) <= 60);
alter table public.profiles add column if not exists first_referrer text check (length(first_referrer) <= 120);
alter table public.profiles add column if not exists first_landing  text check (length(first_landing) <= 160);

drop function if exists public.free_signup(text, text, text);
create or replace function public.free_signup(_name text, _email text, _password text, _attr jsonb default null) returns void
language plpgsql security definer set search_path = public, auth as $$
declare
  e text := lower(trim(coalesce(_email, ''))); p profiles;
  s text := nullif(left(lower(trim(coalesce(_attr ->> 's', ''))), 60), '');
  m text := nullif(left(lower(trim(coalesce(_attr ->> 'm', ''))), 60), '');
  c text := nullif(left(lower(trim(coalesce(_attr ->> 'c', ''))), 60), '');
  r text := nullif(left(lower(trim(coalesce(_attr ->> 'r', ''))), 120), '');
  l text := nullif(left(trim(coalesce(_attr ->> 'l', '')), 160), '');
begin
  if length(trim(coalesce(_name, ''))) = 0 then raise exception 'Enter your name'; end if;
  if e !~ '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$' then raise exception 'Enter a valid email address'; end if;
  if length(coalesce(_password, '')) < 8 then raise exception 'Choose a password of at least 8 characters'; end if;
  if exists (select 1 from admins where email = e) or exists (select 1 from teachers where email = e) or exists (select 1 from school_teachers where email = e) then
    raise exception 'This email already has an account. Sign in, or use Forgot your password.';
  end if;
  select * into p from profiles where email = e or email2 = e;
  if found then
    if not p.self_signup or p.email <> e or exists (select 1 from auth.users where email = e and email_confirmed_at is not null) then
      raise exception 'This email already has an account. Sign in, or use Forgot your password.';
    end if;
    delete from auth.users where email = e;   -- unconfirmed: start again with the new details
    update profiles set name = left(trim(_name), 80), password = _password,
           utm_source = s, utm_medium = m, utm_campaign = c, first_referrer = r, first_landing = l where email = e;
    return;
  end if;
  insert into profiles (email, name, password, self_signup, utm_source, utm_medium, utm_campaign, first_referrer, first_landing)
  values (e, left(trim(_name), 80), _password, true, s, m, c, r, l);
end $$;

-- Free sign-ups by source over the last _days days. Source is the campaign tag, else the referring site, else "direct".
create or replace function public.admin_signup_sources(_days int default 90)
returns table (source text, medium text, campaign text, signups bigint)
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'Admins only'; end if;
  return query
    select coalesce(p.utm_source, case when p.first_referrer is not null then 'site: ' || p.first_referrer end, 'direct'),
           coalesce(p.utm_medium, ''), coalesce(p.utm_campaign, ''), count(*)
      from profiles p
     where p.self_signup and p.created_at >= now() - make_interval(days => greatest(1, least(coalesce(_days, 90), 3650)))
     group by 1, 2, 3
     order by 4 desc, 1;
end $$;
revoke execute on function public.admin_signup_sources(int) from public, anon;
grant execute on function public.admin_signup_sources(int) to authenticated;


-- ========== v21: the admin's own teaching order per group ==========
-- Same idea as a school teacher's "Teaching order" (v20 teach_order), for the admin dashboard's fixed groups
-- (ig1-cs, ig2-cs, ig2-econ, a-cs, a-econ). One row per group; units not listed follow in syllabus order.
create table if not exists public.admin_teach_order (
  group_id    text primary key check (group_id in ('ig1-cs', 'ig2-cs', 'ig2-econ', 'a-cs', 'a-econ')),
  teach_order text[],
  updated_at  timestamptz not null default now()
);
alter table public.admin_teach_order enable row level security;
drop policy if exists admin_teach_order_all on public.admin_teach_order;
create policy admin_teach_order_all on public.admin_teach_order for all using (is_admin()) with check (is_admin());
grant select, insert, update, delete on public.admin_teach_order to authenticated;


-- ========== v22: daily tip answers (points and weekly quests on the student dashboard) ==========
-- One row per account per day on which a tip question was answered.
create table if not exists public.tip_answers (
  email text not null check (email = lower(email)),
  day   date not null,
  primary key (email, day)
);
alter table public.tip_answers enable row level security;
drop policy if exists tip_answers_select on public.tip_answers;
create policy tip_answers_select on public.tip_answers for select using (email = my_key());
drop policy if exists tip_answers_insert on public.tip_answers;
-- only around today, so past days cannot be filled in (a day either side covers time zones)
create policy tip_answers_insert on public.tip_answers for insert
  with check (email = my_key() and day between current_date - 1 and current_date + 1);
grant select, insert on public.tip_answers to authenticated;
-- removing an account removes its rows
create or replace function public._drop_tip_answers() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  delete from tip_answers where email = old.email;
  return old;
end $$;
drop trigger if exists profiles_drop_tip_answers on public.profiles;
create trigger profiles_drop_tip_answers after delete on public.profiles for each row execute function public._drop_tip_answers();


-- ========== v23: referrals, and gamification actions that follow the account between devices ==========
-- One row per account. code is the account's own referral code; referred_by is the code of whoever invited them.
create table if not exists public.referrals (
  email       text primary key check (email = lower(email)),
  code        text not null unique,
  referred_by text,
  shared_at   timestamptz,           -- the "Spread the word" badge
  created_at  timestamptz not null default now()
);
-- One reward per referred account, written by the payment webhook when they first pay.
create table if not exists public.referral_rewards (
  referred    text primary key check (referred = lower(referred)),
  referrer    text not null,
  txn_id      text not null,
  kind        text not null default 'pending' check (kind in ('pending', 'code', 'extended', 'cancelled')),
  code        text,
  discount_id text,
  created_at  timestamptz not null default now()
);
alter table public.referrals enable row level security;        -- no policies: read through referral_me only
alter table public.referral_rewards enable row level security; -- no policies: written by the webhook

create or replace function public.referral_me(_code text default null) returns json
language plpgsql security definer set search_path = public as $$
declare e text := my_key(); r referrals; c text := upper(trim(coalesce(_code, auth.jwt() -> 'user_metadata' ->> 'ref', '')));
begin
  if e is null then raise exception 'Sign in first'; end if;
  insert into referrals (email, code) values (e, upper(substr(replace(gen_random_uuid()::text, '-', ''), 1, 8)))
    on conflict (email) do nothing;
  select * into r from referrals where email = e;
  -- an invite only counts for a new account that has never paid
  if r.referred_by is null and c <> ''
     and exists (select 1 from referrals where code = c and email <> e)
     and not exists (select 1 from payments where email = e)
     and not exists (select 1 from profiles where email = e and created_at < now() - interval '30 days') then
    update referrals set referred_by = c where email = e;
  end if;
  return json_build_object('code', r.code, 'shared', r.shared_at is not null,
    'rewards', coalesce((select json_agg(json_build_object('kind', kind, 'code', code, 'at', created_at) order by created_at desc)
                           from referral_rewards where referrer = e and kind in ('code', 'extended')), '[]'::json));
end $$;

create or replace function public.mark_shared() returns void
language plpgsql security definer set search_path = public as $$
begin
  perform referral_me();
  update referrals set shared_at = coalesce(shared_at, now()) where email = my_key();
end $$;
revoke all on function public.referral_me(text) from public, anon;
revoke all on function public.mark_shared() from public, anon;
grant execute on function public.referral_me(text) to authenticated;
grant execute on function public.mark_shared() to authenticated;

-- removing an account removes its referral row
create or replace function public._drop_referrals() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  delete from referrals where email = old.email;
  return old;
end $$;
drop trigger if exists profiles_drop_referrals on public.profiles;
create trigger profiles_drop_referrals after delete on public.profiles for each row execute function public._drop_referrals();


-- ========== v24: monthly newsletter (opt-in only) ==========
create table if not exists public.newsletter_subs (
  email     text primary key check (email = lower(email)),
  token     uuid not null unique default gen_random_uuid(),  -- the unsubscribe link
  joined_at timestamptz not null default now(),
  left_at   timestamptz
);
create table if not exists public.newsletter_issues (
  id         bigserial primary key,
  subject    text not null check (length(subject) between 1 and 200),
  body       text not null check (length(body) <= 20000),
  created_at timestamptz not null default now(),
  sent_at    timestamptz
);
create table if not exists public.newsletter_sends (
  issue_id bigint not null references public.newsletter_issues (id) on delete cascade,
  email    text not null,
  sent_at  timestamptz not null default now(),
  primary key (issue_id, email)
);
alter table public.newsletter_subs   enable row level security;  -- no policies: functions below only
alter table public.newsletter_sends  enable row level security;
alter table public.newsletter_issues enable row level security;
drop policy if exists newsletter_issues_admin on public.newsletter_issues;
create policy newsletter_issues_admin on public.newsletter_issues for all using (is_admin()) with check (is_admin());
grant select, insert, update on public.newsletter_issues to authenticated;
grant usage on sequence public.newsletter_issues_id_seq to authenticated;

-- The news form and the sign-up tick box. Someone who unsubscribed stays unsubscribed: only they can rejoin, signed in.
create or replace function public.news_join(_email text, _role text default null) returns void
language plpgsql security definer set search_path = public as $$
declare e text := lower(trim(coalesce(_email, '')));
begin
  if e !~ '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$' or length(e) > 254 then raise exception 'Enter a valid email address'; end if;
  insert into waitlist (email, role) values (e, case when _role in ('student', 'parent', 'teacher') then _role end) on conflict do nothing;
  insert into newsletter_subs (email) values (e) on conflict (email) do nothing;
end $$;
-- The signed-in account's own tick box, keyed on the address they sign in with.
create or replace function public.news_me() returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from newsletter_subs where email = lower(auth.jwt() ->> 'email') and left_at is null)
$$;
create or replace function public.news_set(_on boolean) returns void
language plpgsql security definer set search_path = public as $$
declare e text := lower(auth.jwt() ->> 'email');
begin
  if e is null then raise exception 'Sign in first'; end if;
  if _on then
    insert into newsletter_subs (email) values (e) on conflict (email) do update set left_at = null, joined_at = now();
  else
    update newsletter_subs set left_at = now() where email = e and left_at is null;
  end if;
end $$;
create or replace function public.news_leave(_token uuid) returns void
language sql security definer set search_path = public as $$
  update newsletter_subs set left_at = coalesce(left_at, now()) where token = _token
$$;
create or replace function public.admin_news_count(_issue bigint) returns json
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'Admin only'; end if;
  return (select json_build_object('subscribers', count(*),
            'waiting', count(*) filter (where not exists (select 1 from newsletter_sends x where x.issue_id = _issue and x.email = s.email)))
          from newsletter_subs s where left_at is null);
end $$;
-- Marks the next batch as sent and returns it, so two clicks cannot email anyone twice. Send function only.
create or replace function public.news_claim(_issue bigint, _n int) returns table (email text, token uuid)
language sql security definer set search_path = public as $$
  with due as (
    select s.email, s.token from newsletter_subs s
    where s.left_at is null and not exists (select 1 from newsletter_sends x where x.issue_id = _issue and x.email = s.email)
    order by s.joined_at limit _n
  ), claimed as (
    insert into newsletter_sends (issue_id, email) select _issue, due.email from due on conflict do nothing returning newsletter_sends.email
  )
  select due.email, due.token from due join claimed using (email)
$$;
revoke all on function public.news_claim(bigint, int) from public, anon, authenticated;
grant execute on function public.news_claim(bigint, int) to service_role;
revoke all on function public.news_set(boolean), public.news_me(), public.admin_news_count(bigint) from public, anon;
grant execute on function public.news_set(boolean), public.news_me(), public.admin_news_count(bigint) to authenticated;
grant execute on function public.news_join(text, text), public.news_leave(uuid) to anon, authenticated;

create or replace function public._drop_newsletter() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  delete from newsletter_subs where email = old.email;
  return old;
end $$;
drop trigger if exists profiles_drop_newsletter on public.profiles;
create trigger profiles_drop_newsletter after delete on public.profiles for each row execute function public._drop_newsletter();

-- anyone already on the launch-news list agreed to news and offers
insert into public.newsletter_subs (email) select lower(email) from public.waitlist on conflict do nothing;

-- first draft, to edit on the Newsletter page
insert into public.newsletter_issues (subject, body)
select 'What''s new on Ascendant: January', $news$Happy new year. Here is what has changed on Ascendant and one idea to try this month.

## What's new
- A daily tip when you sign in, matched to your subjects, with a quick question to check yourself.
- Points, levels, streaks, badges and three weekly quests on the student dashboard.
- Refer a friend: when someone joins through your link and pays for a plan, you get one month free.
- New printable checklists and posters for A-Level Economics.

## Try this month
Pick one topic you found hard before the break. Write what you remember on a blank page first, then open the lesson and fill the gaps in another colour. The second colour could show you what to revise next.

## Coming up
May and June exams may feel far off, but one topic a week from now could leave time for past papers in April.

[Open Ascendant](https://ascendant.academy/)$news$
where not exists (select 1 from public.newsletter_issues);


-- ========== v25: personal progress in the newsletter, which the account can switch off ==========
alter table public.newsletter_subs add column if not exists personal boolean not null default true;
create or replace function public.news_personal() returns boolean
language sql stable security definer set search_path = public as $$
  select coalesce((select personal from newsletter_subs where email = lower(auth.jwt() ->> 'email')), true)
$$;
create or replace function public.news_set_personal(_on boolean) returns void
language plpgsql security definer set search_path = public as $$
begin
  update newsletter_subs set personal = _on where email = lower(auth.jwt() ->> 'email');
end $$;
revoke all on function public.news_personal(), public.news_set_personal(boolean) from public, anon;
grant execute on function public.news_personal(), public.news_set_personal(boolean) to authenticated;
