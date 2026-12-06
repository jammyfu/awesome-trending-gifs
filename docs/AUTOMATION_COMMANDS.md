# AUTOMATION_COMMANDS.md

## 当前唯一计划入口

- `CURRENT_PLAN.md`

## 统一验证命令

```bash
python3 tools/verify.py        # 离线：骨架、目录 JSON、托管白名单、禁下成片、生成文件、README 结构、单元测试
python3 tools/check_links.py   # 联网：来源 URL 可达（403/429 记警告）
```

使用 `sys.executable` / `python3`，不要依赖 PATH 上的裸 `python`。

## 重新生成 README

```bash
python3 tools/render_readme.py
python3 tools/render_readme.py --check
```

## 自动生成下一轮计划

```bash
python3 tools/next_plan.py           # 写入下一轮模板
python3 tools/next_plan.py --check   # 只检查 CURRENT_PLAN.md 格式
```

## 自动化代理推荐执行顺序

1. 读取 `CURRENT_PLAN.md` / `MASTER_PLAN.md` / `TODO_BACKLOG.md` / `docs/project-governance/WORKLOG.md` / `MEDIA_RIGHTS.md`
2. 完成当前轮最小闭环
3. 运行验证命令
4. 更新 `docs/project-governance/` 记录
5. 如果当前轮完成，运行 `python3 tools/next_plan.py`
6. 改动走 PR，不要把收集提交推到 `main`

## 本地 ZIP 对照 / Match a local media pack

```bash
python3 tools/match_local_pack.py ~/Downloads/trending-gifs-local-pack-2026-12-07.zip \
  --csv ~/Downloads/trending-gifs-local-pack-2026-12-07-matched.csv
```

工具离线核对目录 ID、压缩包索引里的原始链接和文件签名，只生成仓库外的 CSV，不解包、不联网、不改托管名单。日期为 2026-12-07 的包匹配到 82 条目录中的 67 条，另有 15 条在包里无文件。62 条只做本地对照，公开目录保留来源链接。已有的 5 条托管 GIF 中，4 条字节一致；67 Meme 的包内原版 SHA-1 与版权记录相符，公开仓保留已有压缩版。

The script matches each ZIP member by catalog ID and source URL, checks its file signature, and writes a CSV outside the checkout. It does not extract media, contact sources, or change which files are published. A match is not permission to redistribute.
