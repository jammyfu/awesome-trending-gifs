# LONG_RUNNING_AUTONOMY.md

本文档面向定时任务、heartbeat automation、长任务自主开发代理。

## 唯一计划入口

- `CURRENT_PLAN.md`

## 每次唤醒后的固定顺序

1. 读取 `AGENTS.md`、`PROJECT_BRIEF.md`、`MASTER_PLAN.md`、`CURRENT_PLAN.md`、`MEDIA_RIGHTS.md`
2. 若需求或 inventory 有更新，先同步长期规划
3. 完成当前轮一个最小稳定闭环
4. 运行 `python3 tools/verify.py`（及网络允许时 `python3 tools/check_links.py`）
5. 更新 `docs/project-governance/WORKLOG.md`、`DECISIONS.md`、`CHANGELOG.md`
6. 若当前轮完成，运行 `python3 tools/next_plan.py`
7. 开 PR，**不要合并 main**，不要改仓库可见性

## 长任务自主开发规则

- 不创建并行计划入口
- 不跳过验证直接宣称完成
- 不偏离当前阶段主线
- 不托管 denylist 成片
- 收集不创造发布授权
- 不运行会向 main 推送内容提交的 workflow
- 此仓必须保持 public；禁止 `gh repo create` 再建仓
