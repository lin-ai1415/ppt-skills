"""Render and validate the public catalog and its archived skill entrances."""

import argparse
import hashlib
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1] / "collection"
CATEGORIES = {
    "pptx": "PowerPoint 制作、编辑与模板",
    "web": "HTML、浏览器播放与交互",
    "markdown": "Markdown 幻灯片与 Marp / Slidev",
    "image": "整页图像与可编辑重建",
    "academic": "科研演示、答辩、Beamer 与讲稿",
    "pitch": "商业、销售与融资演示",
    "cloud": "在线演示与服务接入",
    "qa": "设计、可视化、演示质检与视频",
}


def source_url(item):
    return (f"https://github.com/{item['repo']}/blob/{item['revision']}/"
            f"{quote(item['path'])}")


def license_label(item):
    if item["license_note"]:
        return item["license_note"]
    if item["spdx"] and item["spdx"] != "NOASSERTION":
        return item["spdx"]
    if item["declared_license"]:
        return f"技能声明 {item['declared_license']}"
    if item["spdx"]:
        return "自定义许可，见上游"
    return "未确认"


def validate(items):
    seen_sources = set()
    seen_hashes = set()
    seen_archives = set()
    for item in items:
        source = item["repo"].lower(), item["path"]
        if source in seen_sources or item["category"] not in CATEGORIES:
            raise ValueError(f"Duplicate source or unknown category: {source}")
        seen_sources.add(source)
        if not re.fullmatch(r"[a-f0-9]{40}", item["revision"]):
            raise ValueError(f"Expected pinned Git commit: {source}")
        if not item["path"].endswith("SKILL.md") or ".." in item["path"].split("/"):
            raise ValueError(f"Invalid skill path: {source}")
        if item["url"] != source_url(item):
            raise ValueError(f"URL does not match source: {source}")
        digest = item["upstream_sha256"]
        if not re.fullmatch(r"[a-f0-9]{64}", digest) or digest in seen_hashes:
            raise ValueError(f"Invalid or duplicate upstream skill content: {source}")
        seen_hashes.add(digest)
        snapshot = item["snapshot"]
        if snapshot is None:
            continue
        directory = ROOT / snapshot["directory"]
        if directory.parent != ROOT / "snapshots" or directory in seen_archives:
            raise ValueError(f"Invalid or duplicate snapshot: {directory}")
        seen_archives.add(directory)
        archived_files = snapshot["files"]
        if archived_files.get("SKILL.md.upstream") != digest:
            raise ValueError(f"Snapshot differs from verified upstream file: {directory}")
        if "SKILL.md.upstream" not in archived_files or not any(
            filename.upper().startswith(("LICENSE", "COPYING")) for filename in archived_files
        ):
            raise ValueError(f"Snapshot is missing a skill entrance or license: {directory}")
        for filename, digest in archived_files.items():
            if filename in {".", ".."} or Path(filename).name != filename:
                raise ValueError(f"Invalid snapshot filename: {filename}")
            if hashlib.sha256((directory / filename).read_bytes()).hexdigest() != digest:
                raise ValueError(f"Snapshot hash mismatch: {directory / filename}")
        if item["url"] not in (directory / "SOURCE.md").read_text(encoding="utf-8"):
            raise ValueError(f"Snapshot is missing its source URL: {directory}")
    actual = {entry for entry in (ROOT / "snapshots").iterdir() if entry.is_dir()}
    if seen_archives != actual:
        raise ValueError("Catalog and snapshot directories differ")


def verify_upstream(item):
    url = f"https://raw.githubusercontent.com/{item['repo']}/{item['revision']}/{quote(item['path'])}"
    request = Request(url, headers={"User-Agent": "ppt-skills-catalog"})
    for attempt in range(3):
        try:
            with urlopen(request, timeout=15) as response:
                digest = hashlib.sha256(response.read()).hexdigest()
            break
        except OSError as exc:
            if attempt == 2:
                return f"{item['url']}: {exc}"
            time.sleep(attempt + 1)
    if digest != item["upstream_sha256"]:
        return f"{item['url']}: SHA-256 mismatch"
    return None


def escape(value):
    return re.sub(r"([\\|\[\]])", r"\\\1", value)


def render(catalog):
    items = catalog["skills"]
    snapshots = sum(bool(item["snapshot"]) for item in items)
    repo_count = len({item["repo"].lower() for item in items})
    lines = [
        "# PPT 相关 Skills 目录", "",
        f"核验日期 {catalog['verified_on']}。共 {len(items)} 项技能，来自 {repo_count} 个 GitHub 仓库，"
        f"附 {snapshots} 份带许可证的上游入口原文。", "",
        "技能名链接到固定提交。使用目的、许可字段和快照入口列在同一条目。"
        "仓库许可元数据仅供索引。核对适用的上游许可证，以了解使用和再分发条件。", "",
        "检索范围见 [收录方法](README.md)。", "",
    ]
    for key, heading in CATEGORIES.items():
        group = sorted((item for item in items if item["category"] == key),
                       key=lambda item: (item["repo"].casefold(), item["name"].casefold()))
        if not group:
            continue
        lines.extend([f"## {heading}（{len(group)}）", "",
                      "| Skill | 上游项目 | 用途 | 许可证线索 | 收录方式 |",
                      "| --- | --- | --- | --- | --- |"])
        for item in group:
            snap = item["snapshot"]
            copy = f"[入口快照]({snap['directory']}/SOURCE.md)" if snap else "上游链接"
            lines.append(f"| [{escape(item['name'])}]({item['url']}) | "
                         f"{escape(item['repo'])} | {escape(item['note'])} | "
                         f"{escape(license_label(item))} | {copy} |")
        lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="regenerate CATALOG.md from catalog.json")
    parser.add_argument("--online", action="store_true", help="recheck all pinned upstream file hashes")
    args = parser.parse_args()
    catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    validate(catalog["skills"])
    expected = render(catalog)
    markdown = ROOT / "CATALOG.md"
    if args.write:
        markdown.write_text(expected, encoding="utf-8", newline="\n")
    elif markdown.read_text(encoding="utf-8") != expected:
        parser.error("CATALOG.md is out of date; run scripts/catalog.py --write")
    if args.online:
        with ThreadPoolExecutor(max_workers=12) as pool:
            errors = [error for error in pool.map(verify_upstream, catalog["skills"]) if error]
        if errors:
            parser.exit(1, "Upstream validation failed:\n" + "\n".join(errors) + "\n")
        print(f"Upstream SHA-256 verified: {len(catalog['skills'])} files")
    print(f"Catalog OK: {len(catalog['skills'])} pinned skills")


if __name__ == "__main__":
    main()
