-- AI Champions Brainstorm: response storage (version 2: brainstorm list + time buckets)
-- One row per idea. The public survey page can only INSERT; nobody can read
-- responses with the public (anon) key. Review happens in the Supabase
-- dashboard or SQL editor (project members only).

create extension if not exists pgcrypto;

create table if not exists public.idea_submissions (
  id                uuid primary key default gen_random_uuid(),
  created_at        timestamptz not null default now(),

  survey            text not null check (survey in ('precon-pm','fabrication','detailing','engineering')),
  respondent_group  text not null check (respondent_group in (
                      'Preconstruction','Project Management','Both or other',
                      'Fabrication','Detailing','Engineering')),
  respondent_name   text not null check (char_length(btrim(respondent_name)) between 1 and 120),
  respondent_role   text not null check (char_length(btrim(respondent_role)) between 1 and 120),

  -- the idea, as typed or dictated
  idea_text         text not null check (char_length(btrim(idea_text)) between 1 and 500),
  -- how much time it eats up in a typical week (from the drag-and-drop sort)
  time_bucket       text not null check (time_bucket in (
                      '5+ hrs/week','2 to 5 hrs/week','30 min to 2 hrs/week','Under 30 min/week','Not sure')),
  -- optional quick details
  process_scope     text check (process_scope in ('The whole process','A specific part')),
  process_part      text check (char_length(process_part) <= 500),
  better_future     text check (char_length(better_future) <= 2000),
  -- asked once per submission (yes / not right now), copied onto each idea
  help_interest     text not null check (help_interest in ('Yes, I''d like to help','Not right now')),
  -- what this person wants to do on this specific idea: Lead, Test, or nothing
  help_role         text check (help_role in ('Lead','Test')),
  constraint help_needs_interest check (help_role is null or help_interest <> 'Not right now'),

  client_session    uuid,           -- same browser across visits
  batch_id          uuid,           -- ideas sent together
  idea_order        int check (idea_order between 1 and 500),

  -- round two working columns (filled in by reviewers, never by the form)
  round2_category   text,
  round2_status     text not null default 'New' check (round2_status in (
                      'New','Duplicate','Combined','Shortlisted','Selected','Parked')),
  round2_champion   text,
  round2_notes      text,

  constraint group_matches_survey check (
    (survey = 'precon-pm'   and respondent_group in ('Preconstruction','Project Management','Both or other')) or
    (survey = 'fabrication' and respondent_group = 'Fabrication') or
    (survey = 'detailing'   and respondent_group = 'Detailing') or
    (survey = 'engineering' and respondent_group = 'Engineering')
  )
);

create index if not exists idea_submissions_group_idx on public.idea_submissions (respondent_group, time_bucket);
create index if not exists idea_submissions_created_idx on public.idea_submissions (created_at);

alter table public.idea_submissions enable row level security;

drop policy if exists "survey page can submit ideas" on public.idea_submissions;
create policy "survey page can submit ideas"
  on public.idea_submissions for insert to anon
  with check (round2_status = 'New' and round2_category is null and round2_champion is null and round2_notes is null);

revoke all on public.idea_submissions from anon, authenticated;
grant insert (
  survey, respondent_group, respondent_name, respondent_role, idea_text, time_bucket,
  process_scope, process_part, better_future, help_interest, help_role, client_session, batch_id, idea_order
) on public.idea_submissions to anon;

-- Round two: every idea by group, biggest time sinks first.
create or replace view public.round2_ideas_by_group with (security_invoker = on) as
select
  respondent_group as "Group",
  time_bucket      as "Time per week",
  idea_text        as "Idea",
  respondent_name  as "Submitted by",
  respondent_role  as "Role",
  process_scope    as "Whole or part",
  process_part     as "Which part",
  better_future    as "What better looks like",
  coalesce(help_role,'') as "Volunteer on this idea",
  round2_category  as "Category",
  round2_status    as "Round 2 status",
  round2_champion  as "Champion",
  round2_notes     as "Notes",
  created_at       as "Submitted at",
  id
from public.idea_submissions
order by respondent_group,
  array_position(array['5+ hrs/week','2 to 5 hrs/week','30 min to 2 hrs/week','Under 30 min/week','Not sure'], time_bucket),
  respondent_name, idea_order;

create or replace view public.round2_counts with (security_invoker = on) as
select respondent_group, time_bucket, count(*) as ideas,
       count(*) filter (where help_role = 'Lead') as with_lead,
       count(*) filter (where help_role = 'Test') as with_tester
from public.idea_submissions
group by respondent_group, time_bucket
order by respondent_group, time_bucket;

revoke all on public.round2_ideas_by_group, public.round2_counts from anon, authenticated;
