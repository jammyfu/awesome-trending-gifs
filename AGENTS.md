# AGENTS.md

## Working Rules

- `CURRENT_PLAN.md` is the only current execution entry point.
- `MASTER_PLAN.md` stores the long-term roadmap and stage decomposition.
- `TODO_BACKLOG.md` stores candidate work not in the current iteration.
- `data/entries.json` is the single source of truth. Never hand-edit generated README/catalog files (`README.md`, `README.zh-CN.md`, `README.zh-TW.md`, `README.ja.md`, `README.ko.md`, `docs/catalog*.md`, `llms.txt`); run `python3 tools/render_readme.py`.
- Keep English, Simplified Chinese, Traditional Chinese (Taiwan), Japanese and Korean visitor READMEs synchronized. Entry titles and notes live in `data/locales/`. Use natural Taiwan terminology (專案、儲存庫、授權條款), not mechanical character conversion.
- Default `media_storage=source_link_only`. Host a file under `assets/` only when `license_status=clear` **and** the license allows redistribution. Record exact path, SHA-256, license, and source URL in `data/public-media-rights.json`.
- Never download or commit the Passenger0522 seed GIFs, the JudithTheHR flip-flop clip, or any Jensen Huang hearing/news clip. Those rows stay `source_link_only`.
- Do not bulk-download from Giphy/Tenor. Do not mix in `awesome-ai-model-showcases` / `collections/gpt-image-gifs` items.
- Zero telemetry: no analytics, trackers, counters or visitor badges.
- Always run `python3 tools/verify.py` (offline, uses `sys.executable`) before claiming completion. Also run `python3 tools/check_links.py` when network is available.
- Changes go through a pull request; do not push collection commits to `main`. Do not merge unless a human asks. When the current plan is done, run `python3 tools/next_plan.py`.
