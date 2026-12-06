# DECISIONS.md

## 2026-12-07

### Expansion stays on PR #1

- New rows land on `cursor/init-trending-gifs-catalog-bcd2`. Do not open a second PR. Do not merge.

### Preferred media origin vs heat post

- When the heat post has no attachment (奶龙) or is a sticker-spread post (two orange cats), `source_url` is the media origin; heat numbers stay on the verified heat post.

### Cat-squad heat

- Use the independently verified 467,234 views on `creativematt/2124795292654407845`. Do not copy the unverified 5.84M from a same-scene spreader post.

## 2026-12-06

### Public catalog, not a private archive

- Repository stays public. Do not flip visibility. Do not open a second repo.

### License split

- Directory / docs / generated tables: CC0-1.0 (aligned with `awesome-game-assets`).
- `tools/`: MIT (`tools/LICENSE`).
- Third-party media: own licenses. CC0 does not relicense GIFs.

### Hosting bar

- Default `source_link_only`.
- Host only when `license_status=clear` and redistribution is allowed, with `data/public-media-rights.json` evidence.
- Asanagi「そんなの関係ねぇ！」stays source_link_only despite a Commons CC0 tag (neighboring-rights caveat).
- Animated Awesome Face hosted only after confirming `{{self|cc-by-sa-4.0}}` on the live file page (`action=raw`).

### Work families

- Two Jensen Huang hearing GIF rows are one family. Higher-heat `x-airdropalchemis-jensen-hearing-gif` is listed first. No file.

### Collection automation

- Playbook lives in-repo. No GitHub Action that pushes collection commits to `main`.
