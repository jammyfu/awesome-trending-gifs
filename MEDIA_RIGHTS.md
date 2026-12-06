# Media rights and redistribution

**Catalog text / structure / generated tables:** [CC0-1.0](LICENSE).  
**Python tools under `tools/`:** [MIT](tools/LICENSE).  
**Third-party GIF/video media:** keep their own licenses. CC0 on this directory does **not** relicense those files.

## Default: source link only

A like count, screenshot, download, “I found this”, or this repository existing is **not** an author grant. Timed collection does **not** create a publication grant.

Until a work has specific evidence that **covers redistribution**, the catalog lists a source URL and does not embed or commit the file.

Default field: `media_storage=source_link_only`.

## When a file may be hosted

A file may live under `assets/` only when **all** of the following are true:

1. `license_status=clear` on the catalog row
2. The live license page allows redistribution (CC0 or a Creative Commons license that permits copying, with required notices kept)
3. Evidence is recorded in [`data/public-media-rights.json`](data/public-media-rights.json): exact `path`, SHA-256, license, license URL, source URL, credit, review date
4. The row is **not** on the hard denylist below

A changed file needs a new review and hash. Do not refresh hashes just to make CI pass.

## Hard denylist (never host the bytes)

These stay `source_link_only`. Do not download or commit the binaries:

| Cluster | Why | Catalog rows |
| --- | --- | --- |
| Passenger0522 seed GIFs (2026-12-06 “最近比较火的gif图片”) | Unclear authorship and/or news-hearing clip | `seed-jensen-huang-smirk-hearing`, `seed-orange-judgmental-cat`, `seed-tabby-paw-at-camera` |
| Jensen Huang hearing / news reaction clips | Television / congressional hearing footage; news clip ≠ redistributable meme | `x-airdropalchemis-jensen-hearing-gif` and the seed smirk row (one work family) |
| JudithTheHR orange cat + blue flip-flop | Spreader post says “I found”; original photographer not verified | `x-judith-orange-flipflop-cat` |
| そんなの関係ねぇ！ (Asanagi / 小島よしお gag) | Commons file page claims CC0, but publicity / performance neighboring rights are uncertain | `commons-asanagi-sonnano-kankei-ne` |

News-hearing originals are not treated as clear-license reaction stickers. Official identification stills and raw hearing tape are out of scope for hosting.

## Neighboring-rights caveat: そんなの関係ねぇ！

Wikimedia Commons file [That_has_nothing_to_do_with_it_2025-06-26.gif](https://commons.wikimedia.org/wiki/File:That_has_nothing_to_do_with_it_2025-06-26.gif) is tagged CC0 by uploader Asanagi (2025-06-26). This catalog still keeps **source_link_only**:

- The image depicts a trademark gag associated with comedian 小島よしお (Yoshio Kojima).
- A CC0 tag on a derivative file does not by itself prove clearance of publicity, portrait, or performance neighboring rights.
- Listing the Commons page is not a claim that every underlying right is waived.

See the row notes in `data/entries.json`.

## Hosted files in this revision (re-verified 2026-12-06; 67-meme added 2026-12-07)

Live Wikimedia Commons file pages were fetched on 2026-12-06 before hosting:

| File | Commons page | License on the live file page | Notes |
| --- | --- | --- | --- |
| `assets/gifs/right-click-and-save-as-guy.gif` | [Right-Click and Save as Guy.gif](https://commons.wikimedia.org/wiki/File:Right-Click_and_Save_as_Guy.gif) | **CC0-1.0** | Author Xcopy; keep author + Commons link + CC0 notice. Template, not this week’s viral heat. |
| `assets/gifs/open-access-meme.gif` | [Open_access_meme.gif](https://commons.wikimedia.org/wiki/File:Open_access_meme.gif) | **CC0-1.0** | Georg Reimer; minor improvements Thomas Shafee. Keep attribution. Template, not this week’s viral heat. |
| `assets/gifs/animated-asd-laugh-icon-4.gif` | [Animated_asd_laugh_icon_4.gif](https://commons.wikimedia.org/wiki/File:Animated_asd_laugh_icon_4.gif) | **CC0-1.0** (`{{self\|cc-zero}}`) | Pierpao; 22×23 two-frame icon. May be hosted but **de-emphasized** on the homepage (not a featured trending GIF). |
| `assets/gifs/animated-awesome-face-smiley.gif` | [Animated_Awesome_Face_smiley.gif](https://commons.wikimedia.org/wiki/File:Animated_Awesome_Face_smiley.gif) | **CC-BY-SA-4.0** (`{{self\|cc-by-sa-4.0}}` on `action=raw`) | Oneillge2029 after East718 / 718smiley. Host **only** with attribution and share-alike notice. Not CC0; not the directory’s CC0. |
| `assets/gifs/67-meme-performance.gif` | [67_Meme_Performance_(6-7,_6_7).gif](https://commons.wikimedia.org/wiki/File:67_Meme_Performance_(6-7,_6_7).gif) | **CC0-1.0** (`{{Cc-zero}}` on `action=raw`, 2026-12-07) | Author Kpubkalanami; upload conversion JPlot. Original 360×640 / 3.01 MB; catalog copy compressed to 270×480 / 939 KB. Keep Commons file page as the source. 2026 67-meme gesture clip, listed with redistributable examples (not an X ranking). |

License texts retained: [CC0-1.0](docs/licenses/CC0-1.0.txt), [CC-BY-SA-4.0](docs/licenses/CC-BY-SA-4.0.txt).

## Copyright / collection notice

- Copyright in third-party GIFs and clips remains with the original authors, uploaders, and rights holders.
- This repository is a **public information catalog**: titles, source links, dated heat notes, and license status. The directory text is [CC0-1.0](LICENSE); that **does not** cover third-party media.
- Unlicensed / unknown / restrictive media stay `source_link_only` and are **not** stored in this repo. A disclaimer is not a license and does not authorize redistribution.
- Only media with a **verified clear redistribution license** may be hosted under `assets/` and shown as files in the tables, with credit and the license link (`data/public-media-rights.json`).

中文：第三方 GIF／剪辑的版权仍属于原作者、上传者和权利人。本仓是公开信息目录（标题、出处、热度备注、许可状态）。目录文本为 CC0，**不**覆盖第三方媒体。未授权／不明／限制性媒体只留出处，不把成片写入本仓。免责声明不是许可，也不构成再分发授权。只有核实过、允许再分发的清楚许可才可托管在 `assets/` 并在表中展示文件。

## Maintainer-local fetch (`tools/fetch_media.py`)

Maintainers may run `python3 tools/fetch_media.py` (see the module docstring) to copy **reachable direct media** into gitignored `_local_media/`. That cache is not a license, must not be committed, and must not be used to promote `source_link_only` rows to `hosted`. The tool refuses Giphy / Tenor / Weibo packs, X status pages, and the hard denylist (including Asanagi「そんなの関係ねぇ」). `--refresh-hosted` re-downloads already-hosted clear-license Commons files into the local cache; `--overwrite-hosted` is required before it may replace `assets/` bytes.

## Collection does not loosen this policy

See [playbooks/timed-collection-prompt.md](playbooks/timed-collection-prompt.md).

- Do not bulk-download from Giphy, Tenor, or similar packs.
- Do not import `awesome-ai-model-showcases` / `collections/gpt-image-gifs` items.
- Harvesting a thumbnail is not permission to embed.

If you own material listed here and have a rights concern, open a GitHub Issue for review or removal.
