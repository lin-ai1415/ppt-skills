"""Inspect PowerPoint package structure and compare its parts with a baseline."""

import argparse
import hashlib
import json
import posixpath
import sys
import zipfile
from fnmatch import fnmatchcase
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree

REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"
OFFICE_RELS = (
    "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "http://purl.oclc.org/ooxml/officeDocument/relationships",
)
PRESENTATION_NS = (
    "http://schemas.openxmlformats.org/presentationml/2006/main",
    "http://purl.oclc.org/ooxml/presentationml/main",
)
DRAWING_NS = (
    "http://schemas.openxmlformats.org/drawingml/2006/main",
    "http://purl.oclc.org/ooxml/drawingml/main",
)
CHART_NS = (
    "http://schemas.openxmlformats.org/drawingml/2006/chart",
    "http://purl.oclc.org/ooxml/drawingml/chart",
)
OFFICE_ERRORS = (OSError, RuntimeError, ValueError, zipfile.BadZipFile)


def qualified(namespaces, name):
    return {f"{{{namespace}}}{name}" for namespace in namespaces}


def relationship_source(part):
    if part == "_rels/.rels":
        return ""
    directory, name = posixpath.split(part)
    if posixpath.basename(directory) != "_rels":
        raise ValueError(f"Relationship file outside _rels: {part}")
    return posixpath.join(posixpath.dirname(directory), name.removesuffix(".rels"))


def resolve_target(source, target):
    uri = urlsplit(target)
    if uri.scheme or uri.netloc or uri.query:
        raise ValueError(f"Invalid internal target: {target!r}")
    path = unquote(uri.path)
    if not path:
        return source
    components = [] if path.startswith("/") else posixpath.dirname(source).split("/")
    components = [part for part in components if part]
    for component in path.lstrip("/").split("/"):
        if component == "..":
            if not components:
                raise ValueError(f"Target leaves package root: {target!r}")
            components.pop()
        elif component not in ("", "."):
            components.append(component)
    return "/".join(components)


def read_content_types(xml, names, errors):
    defaults = {}
    overrides = {}
    types = xml.get("[Content_Types].xml")
    if types is None or types.tag != f"{{{CT_NS}}}Types":
        errors.append("Missing or invalid [Content_Types].xml")
        return
    for node in types:
        if node.tag == f"{{{CT_NS}}}Default":
            mapping, name = defaults, (node.get("Extension") or "").lower()
        elif node.tag == f"{{{CT_NS}}}Override":
            mapping, name = overrides, unquote(node.get("PartName", "")).removeprefix("/")
        else:
            continue
        content_type = node.get("ContentType")
        if not name or not content_type or name in mapping:
            errors.append(f"Missing or duplicate content type declaration: {name!r}")
            continue
        mapping[name] = content_type
    for part in sorted(names - {"[Content_Types].xml"}):
        extension = part.rsplit(".", 1)[-1].lower()
        if part not in overrides and extension not in defaults:
            errors.append(f"Missing content type: {part}")


def read_relationships(xml, names, errors):
    by_source = {}
    for part, root in xml.items():
        if not part.endswith(".rels"):
            continue
        if root.tag != f"{{{REL_NS}}}Relationships":
            errors.append(f"{part}: invalid relationships root")
            continue
        try:
            source = relationship_source(part)
        except ValueError as exc:
            errors.append(str(exc))
            continue
        if source and source not in names:
            errors.append(f"{part}: missing source part {source}")
        relations = by_source.setdefault(source, {})
        for node in root.findall(f"{{{REL_NS}}}Relationship"):
            rid, kind, target = (node.get(key) for key in ("Id", "Type", "Target"))
            if not rid or not kind or not target or rid in relations:
                errors.append(f"{part}: missing relationship fields or duplicate ID {rid!r}")
                continue
            mode = node.get("TargetMode", "Internal")
            if mode == "External":
                relations[rid] = (kind, None)
                continue
            try:
                if mode != "Internal":
                    raise ValueError(f"Invalid TargetMode {mode!r}")
                resolved = resolve_target(source, target)
            except ValueError as exc:
                errors.append(f"{part}: {exc}")
                continue
            relations[rid] = (kind, resolved)
            if resolved not in names:
                errors.append(f"{part}: target {target!r} resolves to missing part {resolved!r}")
    return by_source


def check_xml_references(xml, relations, errors):
    relationship_attrs = qualified(OFFICE_RELS, "id") | qualified(OFFICE_RELS, "embed") | qualified(OFFICE_RELS, "link")
    for part, root in xml.items():
        if part.endswith(".rels"):
            continue
        declared = relations.get(part, {})
        missing = {
            value for node in root.iter() for key, value in node.attrib.items()
            if key in relationship_attrs and value not in declared
        }
        errors.extend(f"{part}: undeclared relationship ID {value!r}" for value in sorted(missing))


def targets_by_type(relations, kind):
    return [target for rel_type, target in relations.values()
            if target is not None and rel_type in {f"{ns}/{kind}" for ns in OFFICE_RELS}]


def slide_inventory(part, root, xml, relations):
    slide_rels = relations.get(part, {})
    notes_targets = targets_by_type(slide_rels, "notesSlide")
    notes_root = next((xml[target] for target in notes_targets if target in xml), None)
    speaker_notes = False
    if notes_root is not None:
        for shape in notes_root.iter():
            if shape.tag not in qualified(PRESENTATION_NS, "sp"):
                continue
            has_body_placeholder = any(
                node.tag in qualified(PRESENTATION_NS, "ph") and node.get("type") == "body"
                for node in shape.iter()
            )
            if has_body_placeholder and any(
                node.tag in qualified(DRAWING_NS, "t") and (node.text or "").strip()
                for node in shape.iter()
            ):
                speaker_notes = True
                break
    tree = next((node for node in root.iter() if node.tag in qualified(PRESENTATION_NS, "spTree")), root)
    return {
        "part": part,
        "hidden": root.get("show") in {"0", "false"},
        "speaker_notes": speaker_notes,
        "text_shapes": sum(
            node.tag in qualified(PRESENTATION_NS, "sp")
            and any(t.tag in qualified(DRAWING_NS, "t") and (t.text or "").strip() for t in node.iter())
            for node in tree.iter()
        ),
        "tables": sum(node.tag in qualified(DRAWING_NS, "tbl") for node in tree.iter()),
        "chart_references": sum(node.tag in qualified(CHART_NS, "chart") for node in tree.iter()),
        "pictures": sum(node.tag in qualified(PRESENTATION_NS, "pic") for node in tree.iter()),
        "external_relationships": sum(target is None for _, target in slide_rels.values()),
    }


def presentation_order(xml, relations, errors):
    documents = targets_by_type(relations.get("", {}), "officeDocument")
    if len(documents) != 1:
        errors.append("Expected one internal officeDocument relationship at the package root")
        return None, []
    part = documents[0]
    root = xml.get(part)
    if root is None or root.tag not in qualified(PRESENTATION_NS, "presentation"):
        errors.append(f"Missing or invalid presentation XML: {part}")
        return None, []
    namespace = root.tag.split("}", 1)[0] + "}"
    dimensions = root.find(f"{namespace}sldSz")
    size = None
    if dimensions is not None:
        values = {key: dimensions.get(key, "") for key in ("cx", "cy")}
        if any(not value.isascii() or not value.isdecimal() or int(value) <= 0 for value in values.values()):
            errors.append(f"{part}: invalid slide dimensions")
        else:
            size = {key: int(value) for key, value in values.items()}
    order = []
    seen_ids, seen_parts = set(), set()
    from_presentation = relations.get(part, {})
    relationship_id_attrs = qualified(OFFICE_RELS, "id")
    for node in root.findall(f"{namespace}sldIdLst/{namespace}sldId"):
        slide_id = node.get("id", "")
        numeric_id = int(slide_id) if slide_id.isascii() and slide_id.isdecimal() else None
        rid = next((value for attr, value in node.attrib.items() if attr in relationship_id_attrs), None)
        kind, slide_part = from_presentation.get(rid, (None, None))
        slide = xml.get(slide_part)
        if numeric_id is None or numeric_id in seen_ids:
            errors.append(f"{part}: invalid or duplicate numeric slide ID {slide_id!r}")
        seen_ids.add(numeric_id)
        if (kind not in {f"{ns}/slide" for ns in OFFICE_RELS}
                or slide is None or slide.tag not in qualified(PRESENTATION_NS, "sld")):
            errors.append(f"{part}: slide ID {slide_id!r} does not reference an internal slide part")
            continue
        if slide_part in seen_parts:
            errors.append(f"{part}: slide part listed more than once: {slide_part}")
        seen_parts.add(slide_part)
        order.append(slide_inventory(slide_part, slide, xml, relations))
    return size, order


def inspect(path):
    errors = []
    with zipfile.ZipFile(path) as package:
        members = [item.filename for item in package.infolist() if not item.is_dir()]
        names = set(members)
        bad_crc = package.testzip()
        if bad_crc:
            errors.append(f"Bad ZIP checksum: {bad_crc}")
        if len(members) != len(names):
            errors.append("Duplicate ZIP entries")
        xml = {}
        for part in sorted(names):
            if part.endswith((".xml", ".rels")):
                try:
                    xml[part] = ElementTree.fromstring(package.read(part))
                except ElementTree.ParseError as exc:
                    errors.append(f"{part}: {exc}")
        read_content_types(xml, names, errors)
        relationships = read_relationships(xml, names, errors)
        check_xml_references(xml, relationships, errors)
        size, slides = presentation_order(xml, relationships, errors)
    return {"errors": errors, "slide_size_emu": size, "slides": slides}


def check(path):
    return inspect(path)["errors"]


def part_hashes(path):
    with zipfile.ZipFile(path) as package:
        fingerprints = {}
        for info in package.infolist():
            if info.is_dir():
                continue
            with package.open(info) as stream:
                digest = hashlib.sha256()
                for block in iter(lambda: stream.read(65536), b""):
                    digest.update(block)
            fingerprints[info.filename] = digest.digest()
        return fingerprints


def compare_parts(baseline, candidate, patterns):
    before = part_hashes(baseline)
    after = part_hashes(candidate)
    added = sorted(after.keys() - before.keys())
    removed = sorted(before.keys() - after.keys())
    modified = sorted(part for part in before.keys() & after.keys() if before[part] != after[part])
    delta = {"added": added, "removed": removed, "modified": modified}
    for pattern in patterns:
        if not any(fnmatchcase(part, pattern) for part in before.keys() | after.keys()):
            raise ValueError(f"Protected pattern matched no parts: {pattern}")
    protected = [part for part in added + removed + modified
                 if any(fnmatchcase(part, pattern) for pattern in patterns)]
    return delta, protected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deck", type=Path)
    parser.add_argument("--json", action="store_true", help="emit an inventory and any errors as JSON")
    parser.add_argument("--expect-slides", type=int, help="require this total count, including hidden slides")
    parser.add_argument("--against", type=Path, help="report added, removed and changed parts by SHA-256")
    parser.add_argument("--protect", action="append", default=[], metavar="GLOB",
                        help="fail if a matching baseline part is modified, added or removed; repeat as needed")
    args = parser.parse_args()
    if args.protect and not args.against:
        parser.error("--protect requires --against")
    if args.expect_slides is not None and args.expect_slides < 0:
        parser.error("--expect-slides cannot be negative")
    report = {"errors": [], "slide_size_emu": None, "slides": []}
    try:
        report = inspect(args.deck)
        count = len(report["slides"])
        if args.expect_slides is not None and args.expect_slides != count:
            report["errors"].append(f"Expected {args.expect_slides} slides, found {count}")
        if args.against:
            report["changes"], protected = compare_parts(args.against, args.deck, args.protect)
            report["errors"].extend(f"Protected part changed: {part}" for part in protected)
    except OFFICE_ERRORS as exc:
        report["errors"].append(str(exc))
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for issue in report["errors"]:
            print(issue, file=sys.stderr)
        if "changes" in report:
            for action, parts in report["changes"].items():
                for part in parts:
                    print(f"{action}: {part}")
        if not report["errors"]:
            print(f"Package XML and relationships OK: {args.deck} ({len(report['slides'])} slides)")
    return int(bool(report["errors"]))


if __name__ == "__main__":
    sys.exit(main())
