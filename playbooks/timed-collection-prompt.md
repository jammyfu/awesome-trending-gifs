# Timed collection prompt / 定时收集提示词

Reusable agent prompt for a daily trending/reaction GIF intake. Copy the block below into a scheduled agent.

Cadence: about **11:00 Beijing time** (offset a few minutes from `awesome-game-assets` if both run). Open a PR when there is accepted new content. **Do not merge. Do not push collection commits to `main`.** Do not add a GitHub Action that publishes collection commits.

Parameters: `WINDOW_HOURS` default **48** (use **24** on a sudden meme spike). `APPLY_TO_REPO` default **false**.

Workspace: the current git checkout of `jammyfu/awesome-trending-gifs`.

```markdown
# Timed task: Awesome Trending GIFs scout

## Role and goal
You curate `jammyfu/awesome-trending-gifs`.
This round: find public **reaction / meme GIFs** from the last {{WINDOW_HOURS|default 48}} hours.
Record checkable heat (likes / bookmarks / views + source + observed_at). Prefer X/public posts with a stable URL.

Parameters:
- WINDOW_HOURS = {{WINDOW_HOURS|default 48}}
- APPLY_TO_REPO = {{APPLY_TO_REPO|default false}}

## 0. Required reading
1. `AGENTS.md`
2. `MEDIA_RIGHTS.md`
3. `data/entries.json`
4. `data/public-media-rights.json`
5. `WARNING.md`
6. This playbook

Use `python3` / `sys.executable`. Never bare `python` from PATH.

## 1. Baseline (dedupe)
Deduplicate against every existing `id`, `source_url`, and `work_family`. Same clip at two resolutions = one family; list the higher-heat post first.

## 2. Search
Public X posts, known meme roundups, Wikimedia Commons only when the file page states a redistribution license.
Window: last 24–48 hours unless the item is a clear-license **template** (label it as not current heat).

## 3. Hard reject
- Giphy / Tenor / Weibo bulk packs
- Rows that belong in `awesome-ai-model-showcases` / `collections/gpt-image-gifs`
- Dead links, invented heat, unverifiable authors stated as fact
- Hosting files when `license_status` is unknown or restrictive
- Downloading Passenger0522 seed GIFs, JudithTheHR flip-flop media, or Jensen Huang hearing/news clips

## 4. Keep
Drop junk. Validate licenses on the live page. Default `media_storage=source_link_only`.
Host only if clear + redistribution allowed + `public-media-rights.json` evidence.

## 5. Output
### Artifact 1 — briefing table
`rank | suggested id | title | source URL | heat (metric, time) | license_status | storage | why`

### Artifact 2 — candidate JSON objects
Only fields already used in `data/entries.json`. Include `media_storage: "source_link_only"` unless hosting evidence is attached.

## 6. APPLY_TO_REPO (only when a human set true)
1. Merge accepted objects into `data/entries.json`.
2. `python3 tools/render_readme.py`
3. `python3 tools/verify.py`
4. `python3 tools/check_links.py` if network is allowed
5. Open a PR against `main`. Do **not** merge, force-push, or auto-merge.
```

## Operator notes

- Collection never loosens `MEDIA_RIGHTS.md`.
- Commons templates are allowed as examples but must not be presented as this week’s viral posts.
- CI may run `verify.py` on the PR; it must stay green.
