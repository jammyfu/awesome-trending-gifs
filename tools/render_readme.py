#!/usr/bin/env python3
"""Render five-language README/catalog files from data/*.json.

Usage:
  python3 tools/render_readme.py          # write files
  python3 tools/render_readme.py --check  # fail if files are out of date
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from common import ROOT, catalog_entries, load_entries, load_locale, load_prompts

LANGS = (
    ("en", "English", "README.md", "docs/catalog.md"),
    ("zh", "简体中文", "README.zh-CN.md", "docs/catalog.zh-CN.md"),
    ("zh-TW", "繁體中文", "README.zh-TW.md", "docs/catalog.zh-TW.md"),
    ("ja", "日本語", "README.ja.md", "docs/catalog.ja.md"),
    ("ko", "한국어", "README.ko.md", "docs/catalog.ko.md"),
)

README_STEM = {
    "en": "README.md",
    "zh": "README.zh-CN.md",
    "zh-TW": "README.zh-TW.md",
    "ja": "README.ja.md",
    "ko": "README.ko.md",
}

CATALOG_STEM = {
    "en": "catalog.md",
    "zh": "catalog.zh-CN.md",
    "zh-TW": "catalog.zh-TW.md",
    "ja": "catalog.ja.md",
    "ko": "catalog.ko.md",
}


def language_nav(current: str, *, catalog: bool = False) -> str:
    parts = []
    for code, label, readme, catalog_path in LANGS:
        target = CATALOG_STEM[code] if catalog else readme
        if code == current:
            parts.append(f"**{label}**")
        else:
            parts.append(f"[{label}]({target})")
    return " · ".join(parts)


def repo_href(path: str, from_docs: bool) -> str:
    if path.startswith(("http://", "https://", "#", "mailto:", "/")):
        return path
    if from_docs and not path.startswith("../"):
        return f"../{path}"
    return path


def relocate_markup(text: str, from_docs: bool) -> str:
    """Rewrite root-relative Markdown links and img src for files under docs/."""
    if not from_docs:
        return text

    def md_link(match: re.Match[str]) -> str:
        return f"]({repo_href(match.group(1), True)})"

    def img_src(match: re.Match[str]) -> str:
        return f"{match.group(1)}{repo_href(match.group(2), True)}{match.group(3)}"

    text = re.sub(r"\]\(([^)]+)\)", md_link, text)
    text = re.sub(r'(src=["\'])([^"\']+)(["\'])', img_src, text)
    return text


def escape_cell(text: str) -> str:
    """Keep literal pipes from splitting Markdown table cells (even inside backticks)."""
    return text.replace("|", r"\|")


def fmt_num(value) -> str | None:
    if value is None or value == "":
        return None
    if isinstance(value, (int, float)):
        return f"{int(value):,}"
    return str(value)


def heat_cell(entry: dict, ui: dict) -> str:
    heat = entry.get("heat") or {}
    bits = []
    views = fmt_num(heat.get("views"))
    likes = fmt_num(heat.get("likes"))
    bookmarks = fmt_num(heat.get("bookmarks"))
    if views:
        bits.append(f"{views} {ui['views']}")
    if likes:
        bits.append(f"{likes} {ui['likes']}")
    if bookmarks:
        bits.append(f"{bookmarks} {ui['bookmarks']}")
    if not bits:
        return ui["no_heat"]
    observed = heat.get("observed_at") or entry.get("verified_at") or ""
    source = heat.get("source") or ""
    tail = f"<br><sub>{observed}</sub>" if observed else ""
    note = f"<br><sub>{source}</sub>" if source else ""
    return "<br>".join(bits) + tail + note


def preview_cell(entry: dict, loc_entry: dict, ui: dict, from_docs: bool = False) -> str:
    title = loc_entry["title"]
    source = entry["source_url"]
    weight = entry.get("homepage_weight") or "normal"
    if entry["media_storage"] == "hosted" and entry.get("hosted_path"):
        width = 48 if weight == "deemphasized" else 160
        alt = title.replace("|", " ").replace("\n", " ")
        img = (
            f'<img src="{repo_href(entry["hosted_path"], from_docs)}" alt="{alt}" width="{width}">'
        )
        credit = loc_entry.get("credit") or entry.get("author") or ""
        return (
            f"{img}<br>**{title}**<br>"
            f"<sub>{credit}</sub><br>"
            f"<sub>[{ui['source_page']}]({source})</sub>"
        )
    extra = ""
    if entry.get("media_type") in {"short_video", "video"}:
        extra = f"<br><sub>{ui['short_video']}</sub>"
    return (
        f"**[{title}]({source})**<br>"
        f"<sub>{ui['source_link_only']}</sub>"
        f"{extra}"
    )


def license_cell(entry: dict, loc_entry: dict, ui: dict) -> str:
    license_name = entry["license"]
    status = entry["license_status"]
    storage = entry["media_storage"]
    src = entry.get("license_source") or entry["source_url"]
    storage_label = ui["storage_hosted"] if storage == "hosted" else ui["storage_link"]
    extra = loc_entry.get("license_note") or ""
    extra_html = f"<br><sub>{extra}</sub>" if extra else ""
    return (
        f"[{license_name}]({src})<br>"
        f"<sub>{status} · {storage_label}</sub>"
        f"{extra_html}"
    )


def family_note(entry: dict, data: dict, ui: dict) -> str:
    fam_id = entry.get("work_family")
    if not fam_id:
        return ""
    for family in data.get("work_families") or []:
        if family.get("id") == fam_id:
            return "<br><sub>" + ui["family_note"].format(family=family.get("label") or fam_id) + "</sub>"
    return ""


def table_for(
    entries: list[dict],
    data: dict,
    loc: dict,
    ui: dict,
    include_deemphasized: bool,
    from_docs: bool = False,
) -> tuple[str, list[dict]]:
    rows = ["| " + " | ".join(ui["cols"]) + " |", "| " + " | ".join("---" for _ in ui["cols"]) + " |"]
    shown = []
    for entry in entries:
        if entry.get("homepage_weight") == "deemphasized" and not include_deemphasized:
            continue
        shown.append(entry)
        loc_entry = loc["entries"][entry["id"]]
        preview = preview_cell(entry, loc_entry, ui, from_docs=from_docs) + family_note(entry, data, ui)
        cells = [
            preview,
            f"[{ui['open_source']}]({entry['source_url']})",
            heat_cell(entry, ui),
            license_cell(entry, loc_entry, ui),
        ]
        rows.append("| " + " | ".join(escape_cell(cell) for cell in cells) + " |")
    return "\n".join(rows), shown


def section_entries(entries: list[dict], section: str) -> list[dict]:
    selected = [e for e in entries if e["section"] == section]
    return sorted(selected, key=lambda e: int(e.get("sort") or 0))


def render_readme(lang: str) -> str:
    data = load_entries()
    loc = load_locale(lang)
    ui = loc["ui"]
    entries = catalog_entries(data)
    heat = section_entries(entries, "current-heat")
    examples = section_entries(entries, "redistributable-examples")
    heat_table, _ = table_for(heat, data, loc, ui, include_deemphasized=True, from_docs=False)
    example_main, _ = table_for(examples, data, loc, ui, include_deemphasized=False, from_docs=False)
    example_tiny, tiny = table_for(examples, data, loc, ui, include_deemphasized=True, from_docs=False)
    tiny_only = [e for e in tiny if e.get("homepage_weight") == "deemphasized"]
    tiny_block = ""
    if tiny_only:
        tiny_table, _ = table_for(tiny_only, data, loc, ui, include_deemphasized=True, from_docs=False)
        tiny_block = "\n\n" + ui["deemphasized_h"] + "\n\n" + ui["deemphasized_note"] + "\n\n" + tiny_table

    hero_path = (data.get("hero") or {}).get("path") or "docs/images/hero-trending-gifs.webp"
    lines = [
        ui["title"],
        "",
        language_nav(lang),
        "",
        f'<img src="{hero_path}" alt="{ui["hero_alt"]}" width="1200">',
        "",
        ui["pitch"],
        "",
        ui["hero_caption"],
        "",
        ui["badge_line"].format(n=len(entries)),
        "",
        ui["split_notice"],
        "",
        ui["rights_h"],
        "",
        ui["rights_body"],
        "",
        ui["contents_h"],
        "",
        ui["contents_body"],
        "",
        ui["heat_h"],
        "",
        ui["heat_note"],
        "",
        heat_table,
        "",
        ui["examples_h"],
        "",
        ui["examples_note"],
        "",
        example_main,
        tiny_block,
        "",
        ui["quickstart_h"],
        "",
        ui["quickstart_body"],
        "",
        ui["features_h"],
        "",
        ui["features_body"],
        "",
        ui["docs_h"],
        "",
        ui["docs_body"],
        "",
        ui["contributing_h"],
        "",
        ui["contributing_body"],
        "",
        ui["license_h"],
        "",
        ui["license_body"],
        "",
    ]
    return "\n".join(line for line in lines if line is not None).replace("\n\n\n\n", "\n\n").rstrip() + "\n"


def render_catalog(lang: str) -> str:
    data = load_entries()
    loc = load_locale(lang)
    ui = loc["ui"]
    entries = catalog_entries(data)
    heat_table, _ = table_for(
        section_entries(entries, "current-heat"), data, loc, ui, True, from_docs=True
    )
    example_table, _ = table_for(
        section_entries(entries, "redistributable-examples"), data, loc, ui, True, from_docs=True
    )
    return "\n".join(
        [
            ui["catalog_title"],
            "",
            language_nav(lang, catalog=True),
            "",
            ui["catalog_intro"],
            "",
            f"[{ui['back_readme']}]({repo_href(README_STEM[lang], True)})",
            "",
            ui["heat_h"],
            "",
            heat_table,
            "",
            ui["examples_h"],
            "",
            example_table,
            "",
            ui["license_h"],
            "",
            relocate_markup(ui["license_body"], True),
            "",
        ]
    )


def render_llms() -> str:
    data = load_entries()
    entries = catalog_entries(data)
    repo = "https://github.com/jammyfu/awesome-trending-gifs"
    hosted = [e for e in entries if e["media_storage"] == "hosted"]
    linked = [e for e in entries if e["media_storage"] == "source_link_only"]
    lines = [
        "# Awesome Trending GIFs",
        "",
        "> Curated trending and reaction GIFs with source links, heat notes, and clear redistribution rules. The directory text is CC0; third-party media keep their own licenses.",
        "",
        "## Scope and use rights",
        "",
        "This is a catalog of internet reaction / meme GIFs. It is not an AI model-output gallery (`awesome-ai-model-showcases`) and not a game-asset pack list (`awesome-game-assets`). Default storage is source-link only. Hosted files exist only when the live license page allows redistribution and `data/public-media-rights.json` records path, hash, license and source.",
        "",
        f"Current snapshot: {len(entries)} catalog entries ({len(linked)} source_link_only, {len(hosted)} hosted). License check date: {data.get('verified_on')}.",
        "",
        "## Language entry points",
        "",
    ]
    for _code, label, readme, catalog in LANGS:
        lines.append(f"- [{label} overview]({repo}/blob/main/{readme})")
        lines.append(f"- [{label} catalog]({repo}/blob/main/{catalog})")
    lines += [
        "",
        "## Sections",
        "",
        "- Current heat, source link only: viral/reaction posts. Do not treat Commons templates as this week's heat.",
        "- Clear-license redistributable examples: Wikimedia Commons files used as redistribution templates.",
        "",
        "## Data and provenance",
        "",
        f"- [Source dataset]({repo}/blob/main/data/entries.json)",
        f"- [Hosted-file allowlist]({repo}/blob/main/data/public-media-rights.json)",
        f"- [Media rights]({repo}/blob/main/MEDIA_RIGHTS.md)",
        f"- [List license]({repo}/blob/main/LICENSE): CC0 applies to catalog text/structure only.",
        f"- [Tools license]({repo}/blob/main/tools/LICENSE): MIT for Python tooling.",
        "",
        "## Interpretation limits",
        "",
        "Heat numbers are dated snapshots from the listed source, not a global ranking. A CC0 directory license does not relicense third-party GIFs. Hearing/news clips and unverified original photographers stay source_link_only.",
        "",
        "This file is optional navigation for tools that choose to read it. It does not guarantee indexing or AI citations.",
        "",
    ]
    return "\n".join(lines)


def render_prompts() -> str:
    p = load_prompts()
    lines = [
        "# Image prompts / 配图说明",
        "",
        "The hero in `docs/images/` is original catalog identity art for this list. Third-party GIF/video previews are not stored here except clear-license files recorded in `data/public-media-rights.json`. Display is not a redistribution license.",
        "",
        "`docs/images/` 里的头图是本目录原创标识。第三方 GIF/视频预览默认不入库；只有 `public-media-rights.json` 记录过的明确许可文件才会出现在 `assets/`。展示不等于再分发许可。",
        "",
        f"- Tool / 工具: {p['tool']}",
        *([f"- Codex CLI: `{p['codex_version']}`"] if p.get("codex_version") else []),
        *([f"- Model / 模型: {p['model']}"] if p.get("model") else []),
        f"- Date / 日期: {p['date']}",
        f"- Style / 风格: {p['style']}",
        "",
        "Constraints / 约束:",
        "",
    ]
    for c in p.get("constraints") or []:
        lines.append(f"- {c}")
    lines += [
        "",
        "| File | Prompt |",
        "| --- | --- |",
    ]
    for f, prompt in p["images"].items():
        lines.append(f"| `{f}` | {prompt} |")
    lines.append("")
    return "\n".join(lines)


def outputs() -> dict[str, str]:
    files = {}
    for lang, _label, readme, catalog in LANGS:
        files[readme] = render_readme(lang)
        files[catalog] = render_catalog(lang)
    files["llms.txt"] = render_llms()
    files["docs/image-prompts.md"] = render_prompts()
    return files


def main() -> int:
    files = outputs()
    if "--check" in sys.argv:
        stale = []
        for rel, text in files.items():
            path = ROOT / rel
            if not path.is_file() or path.read_text(encoding="utf-8") != text:
                stale.append(rel)
        if stale:
            print("Generated files out of date: " + ", ".join(stale))
            print("Run: python3 tools/render_readme.py")
            return 1
        print("Generated files are up to date.")
        return 0
    for rel, text in files.items():
        path = ROOT / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        print(f"Wrote {rel}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
