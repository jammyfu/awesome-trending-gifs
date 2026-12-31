# WORKLOG.md

## 2026-12-31（北京时间）

- Daily intake: added `x-hardestgifs-spiderman-gym-train` (191,108 views, sort 395, 2026-12-30, animated_gif ~6.30s), `x-hardestgifs-kitchen-counter-cats` (130,955 views, sort 405, 2026-12-29), `x-tmurkem-jhene-aiko-he-belongs` (124,301 views, sort 415, 2026-12-29, music-video clip, restrictive), and `x-hardestgifs-pear-box-kitten` (30,438 views, sort 635, 2026-12-30). Three unknown + one restrictive; all `source_link_only`; no files hosted. Catalog now 88 include=true (5 hosted, 83 source_link_only). Deduped against main and open PRs #4–#13. Do not merge until a human asks.
- Heat from independent api.fxtwitter.com snapshots of each exact post (Beijing 2026-12-31T11:35+08:00). ffprobe: gym Spider-Man 6.30s/63f/720×974; kitchen cats 2.17s/65f/720×1280; Jhené Aiko MV 1.68s/24f/800×800; pear-box kitten 2.79s/67f/720×720. All under the 10s hard reject. X API get_posts_by_ids unavailable (credits depleted). No dead-link or mis-hosting corrections this round.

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
