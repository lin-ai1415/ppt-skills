"""Check PowerPoint package XML and relationship integrity (standard library only)."""

import argparse
import posixpath
import sys
import zipfile
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree


REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
REQUIRED_PARTS = {"[Content_Types].xml", "_rels/.rels", "ppt/presentation.xml",
                  "ppt/_rels/presentation.xml.rels"}


def relationship_source(part):
    if part == "_rels/.rels":
        return ""
    directory, name = posixpath.split(part)
    if posixpath.basename(directory) != "_rels":
        raise ValueError(f"Relationship file outside _rels: {part}")
    return posixpath.join(posixpath.dirname(directory), name.removesuffix(".rels"))


def check(path):
    errors = []
    with zipfile.ZipFile(path) as package:
        members = [item.filename for item in package.infolist() if not item.is_dir()]
        names = set(members)
        bad_crc = package.testzip()
        if bad_crc:
            errors.append(f"Bad ZIP checksum: {bad_crc}")
        if len(members) != len(names):
            errors.append("Duplicate ZIP entries")
        errors.extend(f"Missing required part: {part}" for part in sorted(REQUIRED_PARTS - names))

        for part in sorted(names):
            if not part.endswith((".xml", ".rels")):
                continue
            try:
                root = ElementTree.fromstring(package.read(part))
            except ElementTree.ParseError as exc:
                errors.append(f"{part}: {exc}")
                continue
            if not part.endswith(".rels"):
                continue
            try:
                source = relationship_source(part)
            except ValueError as exc:
                errors.append(str(exc))
                continue
            if source and source not in names:
                errors.append(f"{part}: missing source part {source}")
            for relationship in root.findall(f"{{{REL_NS}}}Relationship"):
                if relationship.get("TargetMode") == "External":
                    continue
                target = relationship.get("Target")
                if not target:
                    errors.append(f"{part}: empty relationship target")
                    continue
                target_path = unquote(urlsplit(target).path)
                if target_path.startswith("/"):
                    resolved = posixpath.normpath(target_path.lstrip("/"))
                elif target_path:
                    resolved = posixpath.normpath(posixpath.join(posixpath.dirname(source), target_path))
                else:
                    resolved = source
                if resolved not in names:
                    errors.append(f"{part}: target {target!r} resolves to missing part {resolved!r}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deck", type=Path)
    args = parser.parse_args()
    try:
        errors = check(args.deck)
    except (OSError, RuntimeError, ValueError, zipfile.BadZipFile) as exc:
        errors = [str(exc)]
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print(f"Package XML and relationships OK: {args.deck}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
