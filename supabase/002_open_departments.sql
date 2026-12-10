-- Allow new departments without a database change.
-- 001 only accepted the first four surveys and their groups. The survey page now decides
-- which departments exist; the database just checks the values are sensible.
alter table public.idea_submissions drop constraint if exists idea_submissions_survey_check;
alter table public.idea_submissions drop constraint if exists idea_submissions_respondent_group_check;
alter table public.idea_submissions drop constraint if exists group_matches_survey;
alter table public.idea_submissions add constraint survey_key_format check (survey ~ '^[a-z0-9]+(-[a-z0-9]+)*$' and char_length(survey) <= 40);
alter table public.idea_submissions add constraint respondent_group_length check (char_length(btrim(respondent_group)) between 1 and 80);
