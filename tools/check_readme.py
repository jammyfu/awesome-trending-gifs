#!/usr/bin/env python3
"""Lint multilingual README structure (legacy bilingual repositories supported).

By default, check files, navigation, pitch, sections, and local image targets.
Use --require-complete to also require recorded translation review and a real hero.
Structural success alone does not certify localization or publication readiness.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from urllib.parse import unquote, urlsplit
from pathlib import Path


EN_README = "README.md"
ZH_README = "README.zh-CN.md"

REQUIRED_EN = {
    "quickstart": re.compile(r"^#{1,3}\s+(quick\s*start|getting\s+started|installation|quickstart)\b", re.I),
    "features": re.compile(r"^#{1,3}\s+(features|highlights|what it does)\b", re.I),
    "docs": re.compile(r"^#{1,3}\s+(documentation|docs)\b", re.I),
    "contributing": re.compile(r"^#{1,3}\s+contributing\b", re.I),
    "license": re.compile(r"^#{1,3}\s+licen[cs]e\b", re.I),
}

REQUIRED_ZH = {
    "quickstart": re.compile(r"^#{1,3}\s+(快速开始|快速入门|安装|入门)\b"),
    "features": re.compile(r"^#{1,3}\s+(特性|功能|亮点)\b"),
    "docs": re.compile(r"^#{1,3}\s+(文档|资料)\b"),
    "contributing": re.compile(r"^#{1,3}\s+(贡献|参与贡献)\b"),
    "license": re.compile(r"^#{1,3}\s+(许可证|许可|授权)\b"),
}

LINK_TO_ZH = re.compile(r"\[[^\]]+\]\([^)]*README\.zh-CN\.md\)|href=['\"][^'\"]*README\.zh-CN\.md['\"]", re.I)
LINK_TO_EN = re.compile(r"\[[^\]]+\]\([^)]*README\.md\)|href=['\"][^'\"]*README\.md['\"]", re.I)
H1 = re.compile(r"^#\s+\S", re.M)
BADGE_OR_IMAGE = re.compile(r"!\[|\]\([^)]+\.(?:svg|png|jpg|jpeg|gif|webp)\)|<img\s", re.I)
LANGUAGE_SWITCH_ONLY = re.compile(
    r"^\s*(\[|\<a\s)(english|中文|简体|繁體|日本語|한국어)",
    re.I,
)


def _first_lines(text: str, n: int) -> str:
    return "\n".join(text.splitlines()[:n])


def _has_heading(text: str, pattern: re.Pattern[str]) -> bool:
    return any(pattern.search(line.strip()) for line in text.splitlines())


def _one_liner(text: str) -> str | None:
    """Return the first pitch paragraph after H1, skipping switcher and badges."""
    lines = text.splitlines()
    seen_h1 = False
    buf: list[str] = []
    for raw in lines:
        line = raw.strip()
        if not seen_h1:
            if re.match(r"^#\s+\S", line) or re.match(r"^<h1\b", line, re.I):
                seen_h1 = True
            continue
        if not line:
            if buf:
                break
            continue
        if line.startswith("#") or re.match(r"^<h[1-6]\b", line, re.I):
            break
        if re.fullmatch(r"\*\*(English|简体中文|繁體中文|日本語|한국어)\*\*", line):
            continue
        if LANGUAGE_SWITCH_ONLY.search(line) or (LINK_TO_ZH.search(line) and LINK_TO_EN.search(line)):
            continue
        if LINK_TO_ZH.search(line) or (
            LINK_TO_EN.search(line)
            and "README.zh-CN.md" not in line
            and "README.md" in line
            and "简体" not in line
            and "English" not in line
            and "中文" not in line
        ):
            if re.search(r"english|简体|中文|繁體|日本語|한국어", line, re.I):
                continue
        if BADGE_OR_IMAGE.search(line) or line.startswith("<!--"):
            continue
        if line in {"---", "<hr>", "<hr/>", "<hr />"}:
            continue
        if line.startswith("<p") or line.startswith("<div") or line.startswith("</"):
            inner = re.sub(r"<[^>]+>", " ", line).strip()
            if inner and not re.search(r"english|简体|中文", inner, re.I):
                buf.append(inner)
                break
            continue
        buf.append(line)
        if not line.endswith((">", ",", "|")):
            break
    pitch = re.sub(r"\s+", " ", " ".join(buf)).strip()
    pitch = re.sub(r"^[*_]+|[*_]+$", "", pitch).strip()
    if len(pitch) < 8:
        return None
    return pitch


LOCALES = {
    "en": ("README.md", REQUIRED_EN),
    "zh-CN": ("README.zh-CN.md", REQUIRED_ZH),
    "zh-TW": (
        "README.zh-TW.md",
        dict(
            zip(
                REQUIRED_EN,
                [
                    re.compile(r"^#{1,3}\s+" + h)
                    for h in ("快速開始|快速入門", "功能|特性", "文件|文檔", "貢獻", "授權條款|授權|許可證")
                ],
            )
        ),
    ),
    "ja": (
        "README.ja.md",
        dict(
            zip(
                REQUIRED_EN,
                [re.compile(r"^#{1,3}\s+" + h) for h in ("クイックスタート", "機能", "ドキュメント", "貢献", "ライセンス")],
            )
        ),
    ),
    "ko": (
        "README.ko.md",
        dict(
            zip(
                REQUIRED_EN,
                [re.compile(r"^#{1,3}\s+" + h) for h in ("빠른 시작", "기능", "문서", "기여", "라이선스")],
            )
        ),
    ),
}


def _local_asset(root: Path, target: str) -> Path | None:
    """Resolve repository-local paths, rejecting absolute paths and escaping symlinks."""
    if not isinstance(target, str) or not target or "\\" in target:
        return None
    try:
        parsed = urlsplit(target)
    except ValueError:
        return None
    if parsed.scheme or parsed.netloc:
        return None
    relative = Path(unquote(parsed.path))
    if relative.is_absolute() or not parsed.path:
        return None
    try:
        candidate = (root / relative).resolve()
        candidate.relative_to(root.resolve())
        return candidate
    except (ValueError, OSError, RuntimeError):
        return None


def lint_readme(root: Path, require_complete: bool = False) -> list[str]:
    """Check structure, not translation quality. Existing bilingual repos stay supported."""
    root = Path(root)
    errors = []
    manifest = root / "docs/readme-localization.json"
    data = {}
    if manifest.exists():
        if _local_asset(root, "docs/readme-localization.json") is None:
            return ["localization manifest must remain inside the project"]
        try:
            data = json.loads(manifest.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError("manifest must be an object")
            languages = data["languages"]
            if (
                not isinstance(languages, list)
                or not languages
                or any(not isinstance(lang, str) for lang in languages)
                or "en" not in languages
                or len(set(languages)) != len(languages)
            ):
                raise ValueError("languages must be unique locale strings including en")
            if not isinstance(data.get("locales"), dict) or any(
                not isinstance(data["locales"].get(lang), dict) for lang in languages
            ):
                raise ValueError("locales must contain an object for each language")
            if not isinstance(data.get("hero"), dict):
                raise ValueError("hero must be an object")
            for lang in languages:
                if lang in LOCALES and data["locales"][lang].get("file") != LOCALES[lang][0]:
                    raise ValueError(f"unexpected README file for {lang}")
        except (ValueError, KeyError, TypeError, OSError) as exc:
            return [f"invalid README localization manifest: {exc}"]
    else:
        languages = {"en": "untracked", "zh-CN": "untracked"}
    for lang in languages:
        if lang not in LOCALES:
            errors.append(f"unsupported README locale: {lang}")
            continue
        filename, sections = LOCALES[lang]
        path = root / filename
        if _local_asset(root, filename) is None:
            errors.append(f"{filename} must remain inside the project")
            continue
        if not path.is_file():
            errors.append(f"missing {filename}")
            continue
        text = path.read_text(encoding="utf-8")
        if not H1.search(text) and not re.search(r"<h1\b", text, re.I):
            errors.append(f"{filename} has no H1 title")
        if _one_liner(text) is None:
            errors.append(f"{filename} needs a one-line pitch under the title")
        for other in languages:
            if other == lang or other not in LOCALES:
                continue
            target = LOCALES[other][0]
            pattern = r"\[[^\]]+\]\((?:\./)?" + re.escape(target) + r"\)|href=['\"](?:\./)?" + re.escape(target) + r"['\"]"
            if not re.search(pattern, _first_lines(text, 40)):
                errors.append(f"{filename} must link to {target} in the first 40 lines")
        for key, pattern in sections.items():
            if not _has_heading(text, pattern):
                errors.append(f"{filename} missing required section: {key}")
        for target in re.findall(r"!\[[^\]]*\]\(([^ )]+)", text) + re.findall(
            r'<img[^>]+src=[\"\']([^\"\']+)', text
        ):
            if not re.match(r"(?:https?:|data:|//)", target):
                asset = _local_asset(root, target)
                if asset is None or not asset.is_file() or asset.stat().st_size == 0:
                    errors.append(f"{filename} missing image asset: {target} (must exist inside the project)")
        if require_complete and any(
            data.get("locales", {}).get(lang, {}).get(field) != "reviewed"
            for field in ("description_status", "body_status", "review_status")
        ):
            errors.append(f"{filename} translation review incomplete: pending")
    if require_complete and data.get("status") != "ready":
        errors.append("README localization manifest is not ready")
    if require_complete and data.get("hero", {}).get("status") != "ready":
        errors.append("project-specific hero incomplete; delegate to git-project-harness")
    if require_complete and data.get("hero", {}).get("status") == "ready":
        hero_path = data.get("hero", {}).get("path")
        asset = _local_asset(root, hero_path)
        if asset is None or not asset.is_file() or asset.stat().st_size == 0:
            errors.append("ready hero must have an existing image path")
        else:
            for lang in languages:
                if lang in LOCALES:
                    path = root / LOCALES[lang][0]
                    if path.is_file():
                        text = path.read_text(encoding="utf-8")
                        targets = re.findall(r"!\[[^\]]*\]\(([^ )]+)", text) + re.findall(
                            r'<img[^>]+src=[\"\']([^\"\']+)', text
                        )
                        if not any(_local_asset(root, target) == asset for target in targets):
                            errors.append(f"{path.name} does not reference the project hero as an image")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "root",
        nargs="?",
        default=".",
        help="Project directory that contains README.md and README.zh-CN.md",
    )
    parser.add_argument(
        "--require-complete",
        action="store_true",
        help="Require reviewed translations and completed project hero",
    )
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    errors = lint_readme(root, require_complete=args.require_complete)
    if errors:
        print("README lint failed:", file=sys.stderr)
        for item in errors:
            print(f"- {item}", file=sys.stderr)
        return 1
    print(
        f"README structure lint passed for {root}; this does not certify translation quality or hero completion"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
