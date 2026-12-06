# CURRENT_PLAN.md

## Plan ID

PLAN-001

## Goal

初始化公开整理仓：用 CoderSkills 骨架 + 对照仓体例落地首批 10 条 GIF 目录，分层许可，开 PR 到 main（不合入）。

## Current Focus

Project bootstrap and first catalog

## In Scope

- 标准文件集与 `continuous-project-loop` 入口
- `data/entries.json` 导入 10 条 `include=true` 行
- LICENSE / MEDIA_RIGHTS 分层；仅 clear 可再分发文件进 `assets/`
- 五语 README 生成脚本 + CI `verify.py`
- `playbooks/timed-collection-prompt.md`

## Out of Scope

- 不合入 main、不改仓库可见性、不新建第二个仓
- 不托管种子三张、听证剪辑、拖鞋猫成片
- 不从 Giphy/Tenor 批量下载
- 不添加会向 main 推送收集提交的 GitHub Action

## Tasks

- [x] 用 multi-project-program-management 标准文件集初始化（不传 `--create-private-repo`）
- [x] 适配整理仓体例（entries.json、生成 README、verify / check_links）
- [x] 现场复核 Commons 许可并仅托管允许再分发的文件
- [x] 导入 10 条；Jensen 听证归簇且高热帖在前
- [x] MEDIA_RIGHTS + public-media-rights.json + 禁下种子成片校验
- [x] 五语 README / playbook / CI；verify 通过后开 PR

## Verification

- `python3 tools/verify.py`
- `python3 tools/check_links.py`（网络允许时）

## Next Candidates

- 按 timed-collection playbook 做第一轮 24–48h 巡检（另开 PR）
- 视需要补 GitHub topics 复核与独立站点
