#!/bin/sh
# Runs the v16 can_assess from schema.sql against throwaway tables in a temporary local Postgres.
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
awk '/^-- ========== v16:/{on=1} on' "$here/schema.sql"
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
SQL
} | psql -h "$tmp" -U postgres -d postgres -v ON_ERROR_STOP=1 -q
