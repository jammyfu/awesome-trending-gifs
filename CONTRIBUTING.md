# Contributing / 参与贡献

**English** · [简体中文](#简体中文)

1. Add or edit a row in `data/entries.json` (never hand-edit generated `README.md`, `README.zh-CN.md`, `README.zh-TW.md`, `README.ja.md`, `README.ko.md` or `docs/catalog*.md`).
2. Required fields: `id`, `title`, `source_url`, `author`, `media_type`, `categories`, `license`, `license_status`, `license_source`, `media_storage`, `heat`, `identified_as`, `verified_at`, `section`.
3. Default `media_storage` is `source_link_only`. Set `hosted` only when `license_status=clear` and redistribution is allowed; add the file plus a `data/public-media-rights.json` record (path, SHA-256, license, source URL).
4. Do not commit seed / hearing / flip-flop binaries. Do not bulk-import Giphy/Tenor. Do not copy showcases / gpt-image-gifs rows.
5. Localize titles and notes in `data/locales/` for all five languages. Traditional Chinese uses Taiwan terminology.
6. Run:

```bash
python3 tools/render_readme.py
python3 tools/verify.py
python3 tools/check_links.py
```

Open a pull request against `main`. Do not merge unless a maintainer asks. CI runs `verify.py` (and link check when the workflow enables it).

Local preview of **already reachable** media (Commons `File:` pages, direct `.gif` URLs) goes to gitignored `_local_media/` via `python3 tools/fetch_media.py --dry-run` then `python3 tools/fetch_media.py`. It never writes unknown / restrictive / unlicensed files into `assets/`. Do not commit `_local_media/`. See `tools/fetch_media.py` and [MEDIA_RIGHTS.md](MEDIA_RIGHTS.md).

## 简体中文

1. 在 `data/entries.json` 新增或修改（不要手改生成的 README / `docs/catalog*.md`）。
2. 每条必须有出处 URL、许可字段、`license_status`、`media_storage` 和带核实日期的热度说明。
3. 默认只留出处。只有许可清楚且允许再分发时才把文件放进 `assets/`，并写入 `data/public-media-rights.json`。
4. 禁止提交种子三张、听证剪辑、拖鞋猫成片；禁止 Giphy/Tenor 打包；禁止混入 AI 模型展示仓条目。
5. 五语描述写在 `data/locales/`。
6. 跑上面三条命令，全绿后开 PR；先不合 main。

维护者本地预览：`python3 tools/fetch_media.py` 把**可直链**的媒体放进 gitignore 的 `_local_media/`。禁止把许可不明／限制性成片写入 `assets/`，也不要把 `_local_media/` 提交进仓。详见 `tools/fetch_media.py` 与 [MEDIA_RIGHTS.md](MEDIA_RIGHTS.md)。
