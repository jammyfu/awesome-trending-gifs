# MASTER_PLAN.md

## 总目标

把 `awesome-trending-gifs` 建成一份可信、可持续维护的热门 / 反应 GIF 公开目录：每条有出处、热度快照与许可状态；目录文本 CC0；第三方媒体权属分层。

## 当前阶段

Phase 2: Daily collection loop（首轮加量已进入 PR #1，`include=true` 82 条，不合 main）

## 阶段路线

### Phase 1: Foundations
- 标准项目循环文件集（`CURRENT_PLAN.md` 为唯一执行入口）
- `data/entries.json` 真源；五语 README / catalog 由表生成
- `MEDIA_RIGHTS.md` + `data/public-media-rights.json`；默认 `source_link_only`
- 离线 `tools/verify.py` + 联网 `tools/check_links.py` + CI（verify；link check 在网络允许时）
- 首批 10 条；零种子 / 听证 / 拖鞋猫成片入库

### Phase 2: Daily collection loop
- 按 `playbooks/timed-collection-prompt.md` 每日约 11:00（北京时间）巡检
- 去重（作品簇）、去垃圾、死链、实核 `license_status`
- 合格新内容开 PR，先不合 main

### Phase 3: Hardening
- 扩分类与热度可比快照
- 社区投稿模板；许可复审节奏

## 当前阶段重点

- 合格新条目进入现有 PR，不合 main
- 默认只留出处；新 hosted 必须有 `public-media-rights.json`
- 头图与提示词出处保持可核

## 当前阶段的完成定义

- PR #1 仍对 main 打开且不合入
- `python3 tools/verify.py` 通过
- 仓库保持 public

## 下一次评审应回答的问题

- 下一轮 24–48h 窗里有哪些可核热度的新反应 GIF
- 哪些 Commons / 明确授权条目可以升级为 hosted
