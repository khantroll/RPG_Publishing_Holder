"""Closed-file PDF structure and searchability checks.

The sanitizer edits document metadata in a copied PDF and preserves the
document tree, links and embedded files by saving the opened document directly.
It never rewrites the publication content or source attribution.
"""
from __future__ import annotations

import hashlib
from pathlib import Path
import xml.etree.ElementTree as ET
import pymupdf as pdf

LIGATURES = "\ufb00\ufb01\ufb02\ufb03\ufb04\ufb05\ufb06"
WORKFLOW_FIELDS = ("creator", "producer", "creationDate", "modDate")
XMP_WORKFLOW_FIELDS = {"CreatorTool", "Producer", "CreateDate", "ModifyDate", "MetadataDate"}


def _digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sanitize_xmp(xml: str | None) -> str | None:
    if not xml:
        return xml
    try:
        root = ET.fromstring(xml)
    except ET.ParseError as error:
        raise ValueError("cannot safely sanitize malformed XMP metadata") from error
    for element in root.iter():
        for child in list(element):
            if child.tag.rsplit("}", 1)[-1] in XMP_WORKFLOW_FIELDS:
                element.remove(child)
        for key in list(element.attrib):
            if key.rsplit("}", 1)[-1] in XMP_WORKFLOW_FIELDS:
                del element.attrib[key]
    return ET.tostring(root, encoding="unicode")


def add_source_attachment(document, filename: str, data: bytes) -> None:
    """Embed the exact source bytes in a publication before it is saved."""
    if not filename or "/" in filename or "\\" in filename:
        raise ValueError("attachment filename must be a single non-empty name")
    document.embfile_add(filename, data)


def attachment_matches(path: str | Path, filename: str, data: bytes) -> bool:
    """Return whether a PDF contains an attachment with exact source bytes."""
    document = pdf.open(path)
    try:
        for index in range(document.embfile_count()):
            info = document.embfile_info(index) or {}
            if info.get("name") == filename or info.get("filename") == filename:
                return document.embfile_get(index) == data
        return False
    finally:
        document.close()


def structure(path: str | Path) -> dict:
    document = pdf.open(path)
    attachments = []
    for index in range(document.embfile_count()):
        info = document.embfile_info(index) or {}
        attachments.append({
            "name": info.get("name", ""),
            "filename": info.get("filename", ""),
            "sha256": _digest(document.embfile_get(index)),
        })
    links = []
    for page in document:
        for link in page.get_links():
            links.append({
                "page": page.number,
                "kind": link.get("kind"),
                "target": link.get("page"),
                "uri": link.get("uri", ""),
                "rect": list(link["from"]) if link.get("from") else None,
                "file": link.get("file", ""),
                "nameddest": link.get("nameddest", ""),
                "to": list(link["to"]) if link.get("to") else None,
                "zoom": link.get("zoom"),
            })
    result = {
        "pages": len(document),
        "bookmarks": document.get_toc(),
        "links": links,
        "attachments": attachments,
        "metadata": document.metadata,
    }
    document.close()
    return result


def sanitize_metadata(source: str | Path, destination: str | Path) -> dict:
    source, destination = Path(source), Path(destination)
    if source.resolve() == destination.resolve():
        raise ValueError("metadata sanitization requires a copied destination")
    if destination.exists():
        raise FileExistsError(destination)
    before = structure(source)
    document = pdf.open(source)
    if document.needs_pass:
        document.close()
        raise ValueError("encrypted PDFs require an explicit preservation workflow")
    metadata = document.metadata.copy()
    for field in WORKFLOW_FIELDS:
        metadata[field] = ""
    document.set_metadata(metadata)
    xmp = _sanitize_xmp(document.get_xml_metadata())
    if xmp is not None:
        document.set_xml_metadata(xmp)
    document.save(destination, garbage=0, deflate=False)
    document.close()
    after = structure(destination)
    if before["pages"] != after["pages"]:
        raise ValueError("page count changed while sanitizing metadata")
    if before["bookmarks"] != after["bookmarks"]:
        raise ValueError("bookmarks changed while sanitizing metadata")
    if before["links"] != after["links"]:
        raise ValueError("links changed while sanitizing metadata")
    if before["attachments"] != after["attachments"]:
        raise ValueError("embedded files changed while sanitizing metadata")
    return {"before": before, "after": after}


def validate_searchability(path: str | Path, required_text=()) -> dict:
    document = pdf.open(path)
    pages = []
    missing = []
    ligatures = []
    replacement = []
    for page in document:
        text = page.get_text()
        pages.append(len(text))
        ligatures.extend(sorted(set(text).intersection(LIGATURES)))
        if "\ufffd" in text:
            replacement.append(page.number + 1)
    for token in required_text:
        if not any(page.search_for(token) for page in document):
            missing.append({"text": token})
    document.close()
    result = {
        "passed": bool(sum(pages)) and not missing and not ligatures and not replacement,
        "pages": len(pages),
        "text_characters": sum(pages),
        "empty_text": not bool(sum(pages)),
        "missing": missing,
        "ligatures": ligatures,
        "replacement_character_pages": replacement,
    }
    if not result["passed"]:
        raise ValueError(result)
    return result


def assert_structure_preserved(before: str | Path, after: str | Path) -> dict:
    left, right = structure(before), structure(after)
    for key in ("pages", "bookmarks", "links", "attachments"):
        if left[key] != right[key]:
            raise ValueError(f"{key} changed")
    return {"passed": True, "pages": left["pages"],
            "bookmarks": len(left["bookmarks"]), "links": len(left["links"]),
            "attachments": len(left["attachments"])}
