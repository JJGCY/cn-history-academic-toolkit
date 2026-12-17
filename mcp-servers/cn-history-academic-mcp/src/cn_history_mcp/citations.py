"""Citation formatters for Chinese history & international sinology research."""

from __future__ import annotations

import re
from typing import Any


def _has_cjk(text: str) -> bool:
    return bool(re.search(r"[\u4e00-\u9fff]", text or ""))


def _format_authors_gbt(authors: list[str]) -> str:
    if len(authors) > 3:
        return ", ".join(authors[:3]) + ", 等"
    if authors:
        return ", ".join(authors)
    return "佚名"


def format_gbt7714(item: dict[str, Any]) -> str:
    """Format a paper according to GB/T 7714-2015."""
    author_str = _format_authors_gbt(item.get("authors") or [])
    title = item.get("title") or "无题"
    venue = item.get("venue") or ""
    year = item.get("year") or ""
    vol = item.get("volume") or ""
    issue = item.get("issue") or ""
    pages = item.get("pages") or ""
    doc_type = "J" if venue else "OL"

    tail = ""
    if venue:
        tail += f"{venue}, "
    if year:
        tail += f"{year}"
    if vol:
        tail += f", {vol}"
    if issue:
        tail += f"({issue})"
    if pages:
        tail += f": {pages}"
    tail = tail.rstrip(", ")
    if tail:
        return f"{author_str}. {title}[{doc_type}]. {tail}."
    return f"{author_str}. {title}[{doc_type}]."


def format_lishi_yanjiu(item: dict[str, Any]) -> str:
    """Format a citation following 《历史研究》 footnote style (历史学中文权威体例)."""
    authors = item.get("authors") or []
    author_str = "、".join(authors[:3]) + ("等" if len(authors) > 3 else "") if authors else "佚名"
    title = item.get("title") or "无题"
    venue = item.get("venue") or ""
    year = item.get("year") or ""
    vol = item.get("volume") or ""
    issue = item.get("issue") or ""
    pages = item.get("pages") or ""

    is_cn = _has_cjk(title + venue + author_str)
    if is_cn:
        parts = [f"{author_str}：《{title}》"]
        if venue:
            venue_part = f"《{venue}》"
            if year:
                venue_part += f"{year}年"
            if issue:
                venue_part += f"第{issue}期"
            elif vol:
                venue_part += f"第{vol}卷"
            parts.append(venue_part)
        elif year:
            parts.append(f"{year}年")
        if pages:
            parts.append(f"第{pages}页")
        return "，".join(parts) + "。"

    # Foreign-language work inside Chinese historical footnotes
    venue_seg = f"{venue}, " if venue else ""
    vol_issue = f"vol. {vol}, " if vol else ""
    if issue:
        vol_issue += f"no. {issue}, "
    yr = f"({year})" if year else ""
    pg = f", pp. {pages}" if pages else ""
    return f'{author_str}, "{title}," {venue_seg}{vol_issue}{yr}{pg}.'.replace(" ,", ",").strip()


def format_chicago(item: dict[str, Any]) -> str:
    """Format a citation in Chicago Manual of Style (Notes & Bibliography)."""
    authors = item.get("authors") or ["Anonymous"]
    if len(authors) == 1:
        author_str = authors[0]
    elif len(authors) <= 3:
        author_str = ", ".join(authors[:-1]) + ", and " + authors[-1]
    else:
        author_str = f"{authors[0]} et al."

    title = item.get("title") or "Untitled"
    venue = item.get("venue") or ""
    year = item.get("year") or "n.d."
    vol = item.get("volume") or ""
    issue = item.get("issue") or ""
    pages = item.get("pages") or ""
    doi = item.get("doi") or ""

    venue_block = venue
    if vol and issue:
        venue_block += f" {vol}, no. {issue}"
    elif vol:
        venue_block += f" {vol}"
    elif issue:
        venue_block += f" no. {issue}"

    tail = f" ({year})"
    if pages:
        tail += f": {pages}"
    if doi:
        tail += f". https://doi.org/{doi}"
    return f'{author_str}. "{title}." {venue_block}{tail}.'.replace("  ", " ").strip()


def format_bibtex(item: dict[str, Any]) -> str:
    """Format a paper as BibTeX."""
    authors = item.get("authors") or ["Unknown"]
    first_author = re.sub(r"[^a-zA-Z0-9\u4e00-\u9fff]", "", authors[0]) or "ref"
    year = str(item.get("year") or "nd")
    cite_key = f"{first_author}{year}"
    fields = [
        f"  title = {{{item.get('title') or ''}}}",
        f"  author = {{{' and '.join(authors)}}}",
    ]
    if item.get("venue"):
        fields.append(f"  journal = {{{item['venue']}}}")
    if item.get("year"):
        fields.append(f"  year = {{{item['year']}}}")
    if item.get("volume"):
        fields.append(f"  volume = {{{item['volume']}}}")
    if item.get("issue"):
        fields.append(f"  number = {{{item['issue']}}}")
    if item.get("pages"):
        fields.append(f"  pages = {{{item['pages']}}}")
    if item.get("doi"):
        fields.append(f"  doi = {{{item['doi']}}}")
    if item.get("primary_url"):
        fields.append(f"  url = {{{item['primary_url']}}}")
    return "@article{" + cite_key + ",\n" + ",\n".join(fields) + "\n}"


def format_ris(item: dict[str, Any]) -> str:
    """Format a paper in RIS format for Zotero / EndNote / NoteExpress import."""
    lines = ["TY  - JOUR", f"TI  - {item.get('title') or ''}"]
    for a in item.get("authors") or []:
        lines.append(f"AU  - {a}")
    if item.get("venue"):
        lines.append(f"JO  - {item['venue']}")
    if item.get("year"):
        lines.append(f"PY  - {item['year']}")
    if item.get("volume"):
        lines.append(f"VL  - {item['volume']}")
    if item.get("issue"):
        lines.append(f"IS  - {item['issue']}")
    if item.get("pages"):
        p = str(item["pages"])
        if "-" in p:
            sp, ep = p.split("-", 1)
            lines.append(f"SP  - {sp.strip()}")
            lines.append(f"EP  - {ep.strip()}")
        else:
            lines.append(f"SP  - {p}")
    if item.get("doi"):
        lines.append(f"DO  - {item['doi']}")
    if item.get("primary_url"):
        lines.append(f"UR  - {item['primary_url']}")
    if item.get("abstract"):
        lines.append(f"AB  - {item['abstract']}")
    lines.append("ER  - ")
    return "\n".join(lines)


def format_citation(item: dict[str, Any], style: str = "lishi_yanjiu") -> str:
    """Dispatch citation style formatting."""
    s = (style or "lishi_yanjiu").lower().strip()
    if s in ("gbt7714", "gb/t7714", "gbt"):
        return format_gbt7714(item)
    if s in ("lishi", "lishi_yanjiu", "history_cn"):
        return format_lishi_yanjiu(item)
    if s in ("chicago", "cms"):
        return format_chicago(item)
    if s in ("bibtex", "bib"):
        return format_bibtex(item)
    if s == "ris":
        return format_ris(item)
    return format_lishi_yanjiu(item)
