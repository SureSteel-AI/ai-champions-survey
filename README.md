# AI Champions Brainstorm

A guided, voice-friendly survey that collects automation ideas from each Sure Steel department for the AI Champions program. One self-contained page (`index.html`) that saves responses to Supabase.

## How it works

1. **Intro:** a one-minute narrated intro with captions (same for every department).
2. **Department:** the person picks their department, or arrives on a department link such as `#/fabrication`.
3. **About you:** name and role (and group, for departments that have sub-groups).
4. **Your ideas:** they list as many ideas as they like, typed or dictated.
5. **Sort:** they drag each idea into a time bucket (a day or more a week, half a day, an hour or two, a few minutes, not sure).
6. **Details (optional):** whole process or a specific part, and what better would look like.
7. **Send:** they can volunteer to **Lead** or **Test** each idea, then send.

The assistant (a pulsing orb with the Sure Steel badge) speaks one short line the first time each screen loads. "Voice off" in the header mutes it; tapping the orb replays the line.

Each idea is saved as one database row, so ideas can be sorted by department and time for round two.

## Links

- Survey home: the site root
- Department links: add `#/precon-pm`, `#/fabrication`, `#/detailing` or `#/engineering` to the end of the URL

## Files

| Path | What it is |
|---|---|
| `index.html` | The built, live survey page (what GitHub Pages serves) |
| `src/template.html` | The page source: content, screens, styles |
| `build.py` | Builds the page from the template, brand fonts, logo, audio and `config.json` |
| `config.json` | Supabase URL, public (publishable) key, optional close date |
| `assets/intro.mp3`, `assets/intro-cues.json` | Intro recording and caption timings |
| `assets/voice/*.mp3`, `assets/voice-lines.json` | One short clip per screen, and their wording |
| `assets/raw/` | Original ElevenLabs recordings |
| `tools/split_voice.py` | Cuts a single recording of the screen lines into per-screen clips |
| `supabase/*.sql` | Database schema, applied in order |
| `ELEVENLABS-SCRIPT.md` | Voice scripts and ElevenLabs settings (voice: Lauren) |

## Adding a department

No database change is needed.

1. In `src/template.html`, add an entry to `SURVEYS` (copy an existing one) and add its key to `ORDER`. The key becomes the link, for example `"safety"` gives `#/safety`.
   - `name`: shown on the department button and in the header
   - `words`: how the department is named in a sentence
   - `group`: the group saved with each idea (or `groupQuestion` with a list, to ask)
   - `examples`: idea starters shown on the list screen
2. Rebuild and publish (below).

The intro and screen recordings don't name departments, so they work for any new one.

## Building and publishing

```
python3 build.py <path to sure-steel-brand/references>
cp dist/index.html index.html
```

The brand folder (fonts and logo) comes from the Sure Steel brand skill. Commit and push `index.html`; GitHub Pages updates within a minute or two.

For a local test copy that saves nowhere, set `"preview": true` in `config.json` before building (and set it back before publishing). Ideas then stay in the browser, with a banner to view or reset them.

## Close date

Optional. Leave `closeDate` as `null` and the survey stays open and never mentions a date. Set it (for example `"2027-01-15"`) and the page closes itself after that day.

## Responses

Supabase project `ai-champions-survey` in the Sure Steel, Inc. org.

- `idea_submissions`: one row per idea. The public page can only add rows; it cannot read, change or delete them.
- `round2_ideas_by_group`: every idea by group, biggest time sinks first, with who volunteered to lead or test.
- `round2_counts`: idea counts per group and time bucket, with lead and tester counts.

Review in the Supabase dashboard (Table Editor or SQL Editor). The `round2_*` columns (category, status, champion, notes) are for reviewers.

## Voice

To change what the assistant says, edit the text in `assets/voice-lines.json` (screens) or `INTRO_LINES` in `src/template.html` (intro), record it in ElevenLabs as described in `ELEVENLABS-SCRIPT.md`, then:

```
python3 tools/split_voice.py path/to/screen-lines.mp3   # screen clips
```

For a new intro, replace `assets/intro.mp3` and delete `assets/intro-cues.json`; the build re-times the captions from the pauses (check the times it writes).
