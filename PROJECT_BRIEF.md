# PROJECT_BRIEF.md

## 项目名称

- 仓库名：`awesome-trending-gifs`（公开仓；用户明确要求公开，禁止改私有）
- 展示名：`Awesome Trending GIFs`

## 一句话定义

Curated trending & reaction GIFs with source links, heat notes, and clear redistribution rules — directory CC0; third-party media keep their own licenses.

## 为什么要做

- 热门反应 GIF 传播快、权属乱：需要一份可核出处、热度与再分发边界的公开目录。
- 与 `jammyfu/awesome-game-assets`（素材目录）和 `jammyfu/awesome-ai-model-showcases`（模型成片）主题分离：本仓只收互联网反应 / 梗图 GIF，不收 AI 模型展示成片。

## 需求依据

- 开仓方案与首批清单（核实日 2026-12-06，北京时间）
- CoderSkills `multi-project-program-management` 骨架 + `continuous-project-loop` 文件约定
- 对照仓：`awesome-game-assets`（`data/entries.json` 真源、生成 README、`verify.py` / `check_links.py`）、`awesome-ai-model-showcases`（`MEDIA_RIGHTS.md`、默认 `source_link_only`、定时收集 playbook）

## 首期目标

- 导入 inventory 中 `include=true` 的 10 条
- 热门反应条目靠前；「当前热度、只留出处」与「许可清楚的可再分发样板」分开
- Commons 可再分发文件仅在现场复核许可后托管；种子三张、听证剪辑、拖鞋猫成片、小島よしお梗邻接权不确定条一律不托管成片
- 访客 README 至少中英；本仓同时提供生成脚本与五语 README
- `python3 tools/verify.py` 在 PR 上必须通过；开 PR 不合入 main

## 非首期范围

- 不从 Giphy / Tenor / 微博批量打包
- 不与 `awesome-ai-model-showcases` / `gpt-image-gifs` 混条目
- 不写会把收集提交推进 main 的 GitHub Action
- 不创建第二个仓库，不改可见性

## 统一执行文件约定

- `CURRENT_PLAN.md`：唯一当前执行入口
- `MASTER_PLAN.md`：长期路线与阶段拆解
- `TODO_BACKLOG.md`：候选任务池
- `docs/project-governance/WORKLOG.md`：每轮执行记录
