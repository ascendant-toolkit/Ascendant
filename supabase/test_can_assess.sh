#!/bin/sh
# Runs the v16 can_assess, v17 revokes and v18/v19 stale-password checks from schema.sql against throwaway tables in a temporary local Postgres.
# Usage: sh supabase/test_can_assess.sh
set -e
here=$(cd "$(dirname "$0")" && pwd)
tmp=$(mktemp -d)
trap 'pg_ctl -D "$tmp/db" -m immediate stop >/dev/null 2>&1; rm -rf "$tmp"' EXIT
export LC_ALL=C
initdb -D "$tmp/db" -U postgres --locale=C -E UTF8 >/dev/null
pg_ctl -D "$tmp/db" -o "-k $tmp -h ''" -l "$tmp/log" -w start >/dev/null
{
cat <<'SQL'
create table schools (id text primary key, products text[], student_tests boolean, per_subject boolean default false, expires_at timestamptz);
create table profiles (email text primary key, email2 text, school_id text, school_subjects text[]);
create table teacher_classes (id int primary key, school_id text, subject text);
create table teacher_class_members (class_id int, email text);
create table homework (id int primary key, school_id text, items jsonb);
create table homework_students (homework_id int, email text, excused boolean default false);
create table artifact_courses (slug text primary key, courses text[]);
create function tier_at_least(_e text, _c text[], _t text) returns boolean language sql as $$ select _e = 'paid' $$;
create function school_student_subjects(_products text[], _picked text[]) returns text[] language sql immutable as $$
  select case when _picked is null then _products else array(select x from unnest(_picked) x where x = any (_products)) end $$;
SQL
awk '/^-- ========== v1[7-9]:/{on=0} /^-- ========== v16:/{on=1} on' "$here/schema.sql"
cat <<'SQL'
insert into schools values ('t', array['ig-econ','ig-cs','a-econ','a-cs'], true, false, null),
                           ('single', array['ig-econ','a-econ'], true, false, null),
                           ('ended', array['ig-econ'], true, false, now() - interval '1 day');
insert into profiles (email, school_id, school_subjects) values
  ('econ', 't', array['ig-econ']), ('moved', 't', array['ig-econ']), ('mixed', 't', null), ('noclass', 't', null),
  ('hw', 't', null), ('excused', 't', null), ('one', 'single', null), ('old', 'ended', null), ('paid', null, null);
insert into teacher_classes values (1, 't', 'ig-econ'), (2, 't', 'a-cs'), (3, 't', null), (4, 'single', null), (5, 'ended', null);
insert into teacher_class_members values (1, 'econ'), (2, 'moved'), (3, 'mixed'), (4, 'one'), (5, 'old');
insert into homework values (1, 't', '[{"k":"test","id":"a-econ/1"},{"k":"assessment","id":"quiz"},{"k":"lesson","id":"x"}]');
insert into homework_students values (1, 'hw', false), (1, 'excused', true);
insert into artifact_courses values ('quiz', array['ig-cs']), ('x', array['a-cs']);
create temp table cases (email text, course text, want boolean);
insert into cases values
  ('econ','ig-econ',true), ('econ','a-econ',false), ('econ','ig-cs',false),
  ('moved','a-cs',true), ('moved','ig-econ',false),
  ('mixed','ig-econ',true), ('mixed','a-cs',true),
  ('noclass','ig-econ',false),
  ('hw','a-econ',true), ('hw','ig-cs',true), ('hw','a-cs',false), ('hw','ig-econ',false),
  ('excused','a-econ',false),
  ('one','a-econ',true), ('one','ig-cs',false),
  ('old','ig-econ',false),
  ('paid','a-cs',true);
do $$
declare bad text;
begin
  select string_agg(email || ' ' || course || ' expected ' || want, '; ') into bad from cases
   where can_assess(email, array[course]) is distinct from want;
  if bad is not null then raise exception 'FAILED: %', bad; end if;
  raise notice 'all % cases passed', (select count(*) from cases);
end $$;

-- v17: outsiders lose the helpers, while a SECURITY DEFINER function that uses one still works for them.
create role anon; create role authenticated;
create function school_access(_e text) returns text language sql as $$ select 'x' $$;
create function effective_subjects(_e text) returns text language sql as $$ select 'x' $$;
create function _reminder_done(a text, b text, c text) returns boolean language sql as $$ select true $$;
create function site_call() returns boolean language sql security definer set search_path = public as $$ select can_assess('paid', array['a-cs']) $$;
SQL
awk '/^-- ========== v1[89]:/{on=0} /^-- ========== v17:/{on=1} on' "$here/schema.sql"
cat <<'SQL'
do $$
declare r text; f text; n int := 0;
begin
  foreach r in array array['anon', 'authenticated'] loop
    foreach f in array array['can_assess(text,text[])', 'tier_at_least(text,text[],text)', 'school_access(text)',
                             'effective_subjects(text)', '_reminder_done(text,text,text)'] loop
      if has_function_privilege(r, f, 'execute') then raise exception 'FAILED: % can still run %', r, f; end if;
      n := n + 1;
    end loop;
  end loop;
  raise notice 'all % revokes hold', n;
end $$;
set role anon;
do $$ begin
  if not site_call() then raise exception 'FAILED: site function broke'; end if;
  begin
    perform can_assess('paid', array['a-cs']);
    raise exception 'FAILED: direct call allowed';
  exception when insufficient_privilege then raise notice 'direct call refused, site function works';
  end;
end $$;
reset role;

-- v18: only listed passwords that fail against a login are reported, and only to the admin.
create extension pgcrypto;
create schema auth;
create table auth.users (email text, encrypted_password text);
alter table profiles add column password text;
create function is_admin() returns boolean language sql as $$ select current_setting('test.admin', true) = 'yes' $$;
SQL
cat <<'SQL'
create function my_school() returns text language sql as $$ select nullif(current_setting('test.school', true), '') $$;
SQL
awk '/^-- ========== v([2-9][0-9]):/{on=0} /^-- ========== v18:/{on=1} on' "$here/schema.sql"
cat <<'SQL'
insert into profiles (email, email2, password) values
  ('same@x', null, 'listed-one'), ('changed@x', null, 'listed-two'), ('second@x', 'parent@x', 'listed-three'),
  ('nologin@x', null, 'listed-four'), ('own@x', null, '');
insert into auth.users values ('same@x', crypt('listed-one', gen_salt('bf'))), ('changed@x', crypt('their-own', gen_salt('bf'))),
  ('second@x', crypt('listed-three', gen_salt('bf'))), ('parent@x', crypt('parent-own', gen_salt('bf'))), ('own@x', crypt('abc', gen_salt('bf')));
do $$
declare got text;
begin
  begin
    perform admin_stale_passwords();
    raise exception 'FAILED: non-admin allowed';
  exception when raise_exception then if sqlerrm <> 'Admins only' then raise; end if;
  end;
  perform set_config('test.admin', 'yes', false);
  select string_agg(e, ',' order by e) into got from admin_stale_passwords() e;
  if got is distinct from 'changed@x,second@x' then raise exception 'FAILED: got %', got; end if;
  if has_function_privilege('anon', 'admin_stale_passwords()', 'execute') then raise exception 'FAILED: anon can run it'; end if;
  raise notice 'stale password check passed';

  begin
    perform school_stale_passwords();
    raise exception 'FAILED: non-teacher allowed';
  exception when raise_exception then if sqlerrm <> 'Licence teachers only' then raise; end if;
  end;
  update profiles set school_id = 'mine' where email = 'changed@x';
  update profiles set school_id = 'theirs' where email = 'second@x';
  perform set_config('test.school', 'mine', false);
  select string_agg(e, ',' order by e) into got from school_stale_passwords() e;
  if got is distinct from 'changed@x' then raise exception 'FAILED: teacher got %', got; end if;
  if has_function_privilege('anon', 'school_stale_passwords()', 'execute') then raise exception 'FAILED: anon can run teacher check'; end if;
  raise notice 'teacher stale password check passed';
end $$;
SQL
} | psql -h "$tmp" -U postgres -d postgres -v ON_ERROR_STOP=1 -q
