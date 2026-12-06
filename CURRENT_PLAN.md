# CURRENT_PLAN.md

## Plan ID

PLAN-002

## Goal

把已核验加量与 README 原创头图并入现有目录，并剔除 11 秒视频行（仍走 PR #1，不合 main）。

## Current Focus

Catalog expansion + original hero identity art

## In Scope

- 合并 parent-verified 加量后 `include=true` 为 82（原 10 + 72 新收录；1 hosted + 71 source_link_only 新增）
- 保留原 10 条；禁下种子 / 听证 / 拖鞋猫成片；不收 denylist 与本波 rejected
- 仅托管 Commons CC0 `File:67_Meme_Performance_(6-7,_6_7).gif`（压缩、署名、源仍为 Commons 文件页）
- 头图 `docs/images/hero-trending-gifs.webp` 写入五语 README；提示词入库
- `python3 tools/verify.py` 全绿后推送到 `cursor/init-trending-gifs-catalog-bcd2`

## Out of Scope

- 不合入 main、不新开 PR、不改仓库可见性
- 不下载 Giphy / Tenor / Weibo 成片
- 不收 10 秒以上已拒绝短视频
- 不把未核的 584 万浏览写到猫小队条目上

## Tasks

- [x] 按现有 schema 导入加量；奶龙 / 双橘猫优先媒体源；猫小队热度 467,234
- [x] 托管并压缩 67 meme CC0 GIF，写入 `public-media-rights.json`
- [x] 接入原创头图与 Codex CLI 0.162.1 / gpt-6.1-sol / 2026-12-07 提示词出处
- [x] 剔除 `x-oluwayeml-upright-alley-rats-sticker`（~11s video），记入 `data/excluded.json`
- [x] `render_readme.py` 生成五语 README / catalog；`verify.py` 通过
- [x] 五语版权／收录声明 + `tools/fetch_media.py`（本地缓存，不改 hosted 集合）

## Verification

- `python3 tools/render_readme.py`
- `python3 tools/verify.py`
- `python3 tools/check_links.py`（网络允许时）

## Next Candidates

- 继续按 timed-collection playbook 巡检（另开或更新 PR，不合 main）
- 复查已 hosted Commons 文件页许可是否仍为当时 SPDX
