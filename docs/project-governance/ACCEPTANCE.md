# ACCEPTANCE.md

## Phase 1 验收

- 标准项目文件已创建（`CURRENT_PLAN.md` 为唯一执行入口）
- 10 条 `include=true` 目录行已导入
- 树内无种子三张 / 听证剪辑 / 拖鞋猫成片
- LICENSE + MEDIA_RIGHTS 分层正确
- `python3 tools/verify.py` 通过
- 已对 `main` 打开 PR，且未合并
- 仓库仍为 public

## Phase 2 验收

- 定时收集 playbook 可执行；合格内容以 PR 进入，不合 main
- 新增 hosted 文件均有 `public-media-rights.json` 证据
- 2026-12-07 加量后剔除 11 秒视频：`include=true` 合计 82（原 10 + 72 新收录；5 hosted + 77 source_link_only）；头图已接入；仍不合 main
