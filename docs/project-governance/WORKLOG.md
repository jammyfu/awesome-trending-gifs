# WORKLOG.md

## 2026-12-19（北京时间）

- Daily intake: added `x-hardestgifs-mogging-for-food` (136,444 views, sort 404) and `x-hardestgifs-white-cat-wire-basket` (49,773 views, sort 565). Both `source_link_only` / license unknown; no files hosted. Catalog now 86 include=true (5 hosted, 81 source_link_only). Deduped against main and open PRs #4–#11. Do not merge until a human asks.
- Skipped gifsbut hamster-balloon (52k, gifbin/MEMECENTER watermarks, 306×222 recirculation) in favor of the cleaner basket-cat clip; catincrisis treat-tube GIF (27k) not needed. Commons hosted file pages not re-hosted; no dead-link or mis-hosting corrections.

## 2026-12-07（北京时间）

- Daily intake: added `x-shinypotato-tempura-cat` (11,473,970 views, sort 115) and `x-fyillit-long-hair-stare-reaction` (112,496 views, sort 425). Both `source_link_only` / license unknown; no files hosted. Catalog now 84 include=true (5 hosted, 79 source_link_only). Do not merge until a human asks.
- Merged parent-verified 73 includes into `data/entries.json` on PR #1 (`cursor/init-trending-gifs-catalog-bcd2`). Did not re-add denylist / seed / already-catalog rows.
- Nailong source URL prefers `susuxiuxi/2126541847132880917` while keeping the heat post; two orange cats media origin is `poorpela/2124676619461931160`. Cat-squad views recorded as 467,234 (creativematt), not the unverified 5.84M.
- Hosted Commons CC0 `67_Meme_Performance_(6-7,_6_7).gif` after live `{{Cc-zero}}` check; compressed 360×640 / 3.01 MB → 270×480 / 939 KB. Recorded hash in `data/public-media-rights.json`.
- Added original hero `docs/images/hero-trending-gifs.webp` (1600×640 WebP) and prompt provenance (`Codex CLI 0.162.1`, `gpt-6.1-sol`, 2026-12-07). Wired through `tools/render_readme.py`.
- Added bilingual copyright / collection notice to five README locales, MEDIA_RIGHTS.md, and `tools/fetch_media.py` (gitignored `_local_media/`; never promotes source_link_only to hosted). Asanagi row stays source_link_only; five Commons hosted files unchanged.
- Dropped `x-oluwayeml-upright-alley-rats-sticker` from include tables: X API `media_key` 13_2120394184460775424, type=video, duration_ms=11033. Recorded in `data/excluded.json` with reason “11-second video, not a GIF”. Judith seed row left unchanged. Catalog now 82 include=true (5 hosted, 77 source_link_only).
- Next: push to the existing PR branch; do not merge.

## 2026-12-06

- Initialized the already-public `jammyfu/awesome-trending-gifs` repo from the CoderSkills `multi-project-program-management` standard file set (no `--create-private-repo`; no `gh repo create`).
- Adapted the skeleton to a collection catalog: `data/entries.json` source of truth, generated five-language READMEs, `tools/verify.py` / `check_links.py` / `render_readme.py`.
- Re-verified Wikimedia Commons file pages. Hosted four clear-redistribution GIFs. Kept seed / hearing / flip-flop / そんなの関係ねぇ bytes out of the tree.
- Imported 10 `include=true` inventory rows. Clustered Jensen Huang hearing posts (AirdropAlchemis first).
- Verification: `python3 tools/verify.py` (recorded after the render pass in this same revision).
- Next: open PR to `main`, do not merge.

## 2026-12-06 (review follow-up)

- Escape `|` in generated table cells so Commons `{{self|cc-by-sa-4.0}}` notes stay in one column.
- Catalog files under `docs/` now use `../` for repo-root assets, README, LICENSE, and MEDIA_RIGHTS; language nav stays in-directory (`catalog*.md`).

## 2026-12-07 (Beijing) · Local ZIP reconciliation

- Checked 67/82 exact catalog ID and source URL pairs; 15 entries had no ZIP member. No archive, private CSV, or additional media was committed.
- Compared hosted bytes to the rights manifest. Four copies matched exactly; the fifth was the documented full-resolution 67 Meme source. The smaller public copy remains unchanged.
- Added the offline matcher, an automated test and a maintainer command. Offline verification passed (19 tests); the network checker found no errors across 82 URLs.
