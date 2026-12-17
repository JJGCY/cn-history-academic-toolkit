"""Local bibliography file parser for CNKI RefWorks, RIS, and BibTeX exports.

Allows researchers to legally export search results from CNKI, Zotero, EndNote,
or NoteExpress and feed them directly into historiography analysis and citation
formatting without any automated scraping.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from .sources import _enrich_history_meta, cnki_kns_url, cnki_locate_url

MAX_IMPORT_BYTES = 10 * 1024 * 1024  # 10 MB safety cap


def detect_bib_format(text: str, suffix: str = "") -> str:
    suf = (suffix or "").lower().strip()
    if suf == ".ris":
        return "ris"
    if suf == ".bib":
        return "bibtex"
    sample = text[:2000]
    if re.search(r"(?m)^TY\s{1,2}-\s", sample):
        return "ris"
    if re.search(r"(?m)^RT\s+", sample) or re.search(r"(?m)^T1\s+", sample):
        return "refworks"
    if re.search(r"@\w+\s*\{", sample):
        return "bibtex"
    return "refworks"


def _parse_year(val: str) -> int | None:
    m = re.search(r"(19\d{2}|20\d{2})", val or "")
    return int(m.group(1)) if m else None


def parse_ris(text: str) -> list[dict[str, Any]]:
    """Parse standard RIS records (Zotero / CNKI / EndNote / NoteExpress)."""
    records: list[dict[str, Any]] = []
    cur: dict[str, list[str]] = {}
    last_tag = ""

    for raw_line in text.splitlines():
        line = raw_line.rstrip("\r\n")
        m = re.match(r"^([A-Z0-9]{2})\s{1,2}-\s?(.*)$", line)
        if m:
            tag, val = m.group(1), m.group(2).strip()
            if tag == "ER":
                if cur:
                    records.append(_ris_dict_to_item(cur))
                    cur = {}
                last_tag = ""
                continue
            cur.setdefault(tag, []).append(val)
            last_tag = tag
        elif last_tag and line.strip():
            cur[last_tag][-1] = (cur[last_tag][-1] + " " + line.strip()).strip()

    if cur:
        records.append(_ris_dict_to_item(cur))
    return [r for r in records if r.get("title")]


def _ris_dict_to_item(d: dict[str, list[str]]) -> dict[str, Any]:
    title = (d.get("TI") or d.get("T1") or [""])[0]
    authors = [a for a in (d.get("AU") or d.get("A1") or []) if a]
    venue = (d.get("JO") or d.get("JF") or d.get("T2") or [""])[0]
    year = _parse_year((d.get("PY") or d.get("Y1") or [""])[0])
    vol = (d.get("VL") or [""])[0]
    issue = (d.get("IS") or [""])[0]
    sp = (d.get("SP") or [""])[0]
    ep = (d.get("EP") or [""])[0]
    pages = f"{sp}-{ep}" if sp and ep else sp
    doi = (d.get("DO") or [""])[0] or None
    abstract = " ".join(d.get("AB") or d.get("N2") or []).strip()
    keywords = [k.strip() for raw_k in (d.get("KW") or []) for k in re.split(r"[;；,，]", raw_k) if k.strip()]
    url = (d.get("UR") or d.get("L1") or [""])[0]
    rec_type = (d.get("TY") or ["JOUR"])[0]
    doc_type = "thesis" if rec_type.upper() in ("THES", "DISS") else "journal-article"

    item = {
        "title": title,
        "authors": authors,
        "institutions": [x for x in (d.get("AD") or []) if x][:4],
        "year": year,
        "venue": venue,
        "volume": vol,
        "issue": issue,
        "pages": pages,
        "type": doc_type,
        "language": "zh" if re.search(r"[\u4e00-\u9fff]", title) else "en",
        "cited_by_count": None,
        "referenced_works_count": 0,
        "abstract": abstract,
        "keywords": keywords[:10],
        "doi": doi,
        "openalex_id": None,
        "is_oa": False,
        "oa_pdf_url": None,
        "primary_url": url or (f"https://doi.org/{doi}" if doi else cnki_locate_url(title)),
        "cnki_locate_url": cnki_locate_url(title),
        "cnki_kns_url": cnki_kns_url(title),
        "source": "local_ris",
    }
    return _enrich_history_meta(item)


def parse_refworks(text: str) -> list[dict[str, Any]]:
    """Parse CNKI RefWorks tagged text exports (RT / T1 / A1 / JF / YR / VO / IS / OP / K1 / AB)."""
    records: list[dict[str, Any]] = []
    cur: dict[str, list[str]] = {}
    last_tag = ""

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            if cur:
                records.append(_refworks_dict_to_item(cur))
                cur = {}
                last_tag = ""
            continue
        m = re.match(r"^([A-Z][A-Z0-9])\s+(.*)$", line)
        if m:
            tag, val = m.group(1), m.group(2).strip()
            if tag == "RT" and cur:
                records.append(_refworks_dict_to_item(cur))
                cur = {}
            cur.setdefault(tag, []).append(val)
            last_tag = tag
        elif last_tag:
            cur[last_tag][-1] = (cur[last_tag][-1] + " " + line).strip()

    if cur:
        records.append(_refworks_dict_to_item(cur))
    return [r for r in records if r.get("title")]


def _refworks_dict_to_item(d: dict[str, list[str]]) -> dict[str, Any]:
    title = (d.get("T1") or [""])[0]
    authors = [
        a.strip()
        for raw_a in (d.get("A1") or [])
        for a in re.split(r"[;；]", raw_a)
        if a.strip()
    ]
    institutions = [x.strip() for x in (d.get("AD") or []) if x.strip()]
    venue = (d.get("JF") or d.get("JO") or d.get("PB") or [""])[0]
    year = _parse_year((d.get("YR") or [""])[0])
    vol = (d.get("VO") or [""])[0]
    issue = (d.get("IS") or [""])[0]
    pages = (d.get("OP") or d.get("SP") or [""])[0]
    doi = (d.get("DO") or [""])[0] or None
    abstract = " ".join(d.get("AB") or []).strip()
    keywords = [
        k.strip()
        for raw_k in (d.get("K1") or [])
        for k in re.split(r"[;；,，]", raw_k)
        if k.strip()
    ]
    url = (d.get("LK") or d.get("UL") or [""])[0]
    rt = (d.get("RT") or ["Journal Article"])[0].lower()
    doc_type = "thesis" if any(k in rt for k in ("dissertation", "thesis", "学位")) else "journal-article"

    item = {
        "title": title,
        "authors": authors,
        "institutions": institutions[:4],
        "year": year,
        "venue": venue,
        "volume": vol,
        "issue": issue,
        "pages": pages,
        "type": doc_type,
        "language": "zh" if re.search(r"[\u4e00-\u9fff]", title) else "en",
        "cited_by_count": None,
        "referenced_works_count": 0,
        "abstract": abstract,
        "keywords": keywords[:10],
        "doi": doi,
        "openalex_id": None,
        "is_oa": False,
        "oa_pdf_url": None,
        "primary_url": url or (f"https://doi.org/{doi}" if doi else cnki_locate_url(title)),
        "cnki_locate_url": cnki_locate_url(title),
        "cnki_kns_url": cnki_kns_url(title),
        "source": "local_cnki_refworks",
    }
    return _enrich_history_meta(item)


def parse_bibtex(text: str) -> list[dict[str, Any]]:
    """Lightweight BibTeX parser for standard academic entries."""
    records: list[dict[str, Any]] = []
    entries = re.split(r"(?m)^(?=@\w+\s*\{)", text)
    for ent in entries:
        ent = ent.strip()
        if not ent.startswith("@"):
            continue
        m_head = re.match(r"@(\w+)\s*\{\s*([^,]+),", ent)
        if not m_head:
            continue
        entry_type = m_head.group(1).lower()
        fields: dict[str, str] = {}
        for m in re.finditer(r"(\w+)\s*=\s*(?:\{((?:[^{}]|\{[^{}]*\})*)\}|\"([^\"]*)\"|(\d+))", ent, re.S):
            key = m.group(1).lower()
            val = (m.group(2) if m.group(2) is not None else (m.group(3) if m.group(3) is not None else m.group(4) or ""))
            fields[key] = re.sub(r"\s+", " ", val).strip()

        title = fields.get("title", "").strip("{}")
        if not title:
            continue
        authors = [a.strip() for a in re.split(r"\s+and\s+", fields.get("author", "")) if a.strip()]
        venue = fields.get("journal") or fields.get("booktitle") or fields.get("school") or ""
        year = _parse_year(fields.get("year", ""))
        doi = fields.get("doi") or None
        url = fields.get("url") or ""
        doc_type = "thesis" if "thesis" in entry_type else entry_type
        keywords = [k.strip() for k in re.split(r"[;；,，]", fields.get("keywords", "")) if k.strip()]

        item = {
            "title": title,
            "authors": authors,
            "institutions": [],
            "year": year,
            "venue": venue,
            "volume": fields.get("volume", ""),
            "issue": fields.get("number", ""),
            "pages": fields.get("pages", "").replace("--", "-"),
            "type": doc_type,
            "language": "zh" if re.search(r"[\u4e00-\u9fff]", title) else "en",
            "cited_by_count": None,
            "referenced_works_count": 0,
            "abstract": fields.get("abstract", ""),
            "keywords": keywords[:10],
            "doi": doi,
            "openalex_id": None,
            "is_oa": False,
            "oa_pdf_url": None,
            "primary_url": url or (f"https://doi.org/{doi}" if doi else cnki_locate_url(title)),
            "cnki_locate_url": cnki_locate_url(title),
            "cnki_kns_url": cnki_kns_url(title),
            "source": "local_bibtex",
        }
        records.append(_enrich_history_meta(item))
    return records


def load_local_bibliography(file_path: str, fmt: str = "auto") -> tuple[list[dict[str, Any]], str]:
    """Load and parse a user-exported local bibliography file (RIS / CNKI RefWorks / BibTeX)."""
    p = Path(file_path).expanduser().resolve()
    if not p.exists() or not p.is_file():
        raise FileNotFoundError(f"题录文件不存在: {p}")
    size = p.stat().st_size
    if size > MAX_IMPORT_BYTES:
        raise ValueError(f"文件体积超过 10 MB 上限 ({size} bytes)，请拆分后导入。")

    text = p.read_text(encoding="utf-8-sig", errors="replace")
    detected = detect_bib_format(text, p.suffix) if fmt == "auto" else fmt.lower().strip()
    if detected == "ris":
        return parse_ris(text), "ris"
    if detected in ("refworks", "cnki"):
        return parse_refworks(text), "refworks"
    if detected in ("bibtex", "bib"):
        return parse_bibtex(text), "bibtex"
    raise ValueError(f"不支持的题录格式: {fmt}（支持 auto / ris / refworks / bibtex）")
