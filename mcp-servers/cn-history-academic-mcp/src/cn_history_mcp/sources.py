"""Multi-source open academic API connectors for Chinese & international history.

Strictly uses official, public scholarly APIs (OpenAlex, CrossRef, Semantic Scholar, DOAJ)
with honest client User-Agent identification, optional Polite Pool mailto support,
and graceful HTTP 429 backoff. For CNKI, only compliant search/locate URLs are constructed
for manual interactive viewing in the user's browser.
"""

from __future__ import annotations

import json
import os
import re
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from . import __version__
from .history_taxonomy import match_history_journal

SSL_CTX = ssl.create_default_context()


def build_polite_user_agent() -> str:
    """Build an honest, descriptive User-Agent following OpenAlex & CrossRef Polite Pool etiquette."""
    repo_url = os.environ.get(
        "CN_HISTORY_MCP_REPO_URL",
        "https://github.com/<GITHUB_USERNAME>/cn-history-academic-toolkit",
    ).strip()
    email = os.environ.get("ACADEMIC_CONTACT_EMAIL", "").strip()
    if email:
        return f"cn-history-academic-mcp/{__version__} (+{repo_url}; mailto:{email})"
    return f"cn-history-academic-mcp/{__version__} (+{repo_url})"


def http_get_json(
    url: str,
    timeout: int = 12,
    extra_headers: dict[str, str] | None = None,
    max_retries: int = 1,
) -> dict[str, Any]:
    """Perform a standard library JSON GET request with honest User-Agent and 429 backoff."""
    headers = {
        "User-Agent": build_polite_user_agent(),
        "Accept": "application/json",
    }
    if extra_headers:
        headers.update(extra_headers)

    attempt = 0
    while True:
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=SSL_CTX) as resp:
                return json.loads(resp.read().decode("utf-8", errors="ignore"))
        except urllib.error.HTTPError as exc:
            if exc.code == 429 and attempt < max_retries:
                retry_after = exc.headers.get("Retry-After") if exc.headers else None
                delay = 1.5
                if retry_after and retry_after.isdigit():
                    delay = min(float(retry_after), 5.0)
                time.sleep(delay)
                attempt += 1
                continue
            raise


def reconstruct_abstract(inverted_index: dict[str, list[int]] | None) -> str:
    """Reconstruct OpenAlex abstract_inverted_index into readable text."""
    if not inverted_index or not isinstance(inverted_index, dict):
        return ""
    pos_map: dict[int, str] = {}
    for word, positions in inverted_index.items():
        if not isinstance(positions, list):
            continue
        for pos in positions:
            pos_map[pos] = word
    if not pos_map:
        return ""
    words = [pos_map[i] for i in sorted(pos_map.keys())]
    text = " ".join(words)
    text = re.sub(r"(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fff])", "", text)
    return text.strip()


def normalize_title(title: str) -> str:
    return re.sub(r"[\s\W_]+", "", (title or "").lower())


def cnki_locate_url(title_or_query: str) -> str:
    """Build a compliant CNKI Space search URL for manual browser viewing."""
    q = urllib.parse.quote((title_or_query or "").strip())
    return f"https://search.cnki.com.cn/Search/Result?content={q}"


def cnki_kns_url(title_or_query: str) -> str:
    """Build a compliant CNKI KNS search URL for manual browser viewing."""
    q = urllib.parse.quote((title_or_query or "").strip())
    return f"https://kns.cnki.net/kns8s/search?classid=WD0FTY92&kw={q}"


def _enrich_history_meta(item: dict[str, Any]) -> dict[str, Any]:
    """Attach journal tier, verification status, and CNKI locate URLs."""
    title = item.get("title") or ""
    venue = item.get("venue") or ""
    j_info = match_history_journal(venue)
    item["is_history_core"] = bool(j_info)
    item["journal_tier"] = j_info["tier"] if j_info else ""
    item["journal_scope"] = j_info["scope"] if j_info else ""
    item["_journal_weight"] = j_info["weight"] if j_info else 0

    has_biblio = bool(
        item.get("doi")
        or (venue and item.get("year") and (item.get("pages") or item.get("issue") or item.get("openalex_id")))
    )
    item["verification_status"] = "metadata_verified" if has_biblio else "partial_metadata"

    item.setdefault("cnki_locate_url", cnki_locate_url(title))
    item.setdefault("cnki_kns_url", cnki_kns_url(title))
    return item


def parse_openalex_work(w: dict[str, Any]) -> dict[str, Any]:
    title = (w.get("display_name") or w.get("title") or "").strip()
    authors: list[str] = []
    institutions: list[str] = []
    for auth in w.get("authorships") or []:
        name = (auth.get("author") or {}).get("display_name")
        if name:
            authors.append(name)
        for inst in auth.get("institutions") or []:
            iname = inst.get("display_name")
            if iname and iname not in institutions:
                institutions.append(iname)

    primary_loc = w.get("primary_location") or {}
    source_obj = primary_loc.get("source") or {}
    venue = source_obj.get("display_name") or ""

    biblio = w.get("biblio") or {}
    first_page = biblio.get("first_page") or ""
    last_page = biblio.get("last_page") or ""
    pages = f"{first_page}-{last_page}" if first_page and last_page else first_page

    doi_raw = w.get("doi") or ""
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", doi_raw).strip() if doi_raw else None

    oa = w.get("open_access") or {}
    best_oa = w.get("best_oa_location") or {}
    oa_pdf_url = best_oa.get("pdf_url") or oa.get("oa_url") or primary_loc.get("pdf_url")
    landing_url = primary_loc.get("landing_page_url") or (f"https://doi.org/{doi}" if doi else None)
    primary_url = oa_pdf_url or landing_url or cnki_locate_url(title)

    abstract = reconstruct_abstract(w.get("abstract_inverted_index"))
    concepts = [
        c.get("display_name")
        for c in (w.get("concepts") or w.get("topics") or [])[:6]
        if c.get("display_name")
    ]
    oa_id = (w.get("id") or "").replace("https://openalex.org/", "")

    item = {
        "title": title,
        "authors": authors,
        "institutions": institutions[:4],
        "year": w.get("publication_year"),
        "venue": venue,
        "volume": biblio.get("volume") or "",
        "issue": biblio.get("issue") or "",
        "pages": pages,
        "type": w.get("type") or "article",
        "language": w.get("language") or "",
        "cited_by_count": w.get("cited_by_count", 0),
        "referenced_works_count": w.get("referenced_works_count", 0),
        "abstract": abstract,
        "keywords": concepts,
        "doi": doi,
        "openalex_id": oa_id,
        "is_oa": bool(oa.get("is_oa")),
        "oa_pdf_url": oa_pdf_url,
        "primary_url": primary_url,
        "cnki_locate_url": cnki_locate_url(title),
        "cnki_kns_url": cnki_kns_url(title),
        "source": "openalex",
    }
    return _enrich_history_meta(item)


def search_openalex(
    query: str,
    limit: int = 10,
    year_from: int | None = None,
    year_to: int | None = None,
    language: str = "zh",
    sort: str = "relevance",
    discipline_filter: bool = False,
) -> tuple[list[dict[str, Any]], int]:
    """Search OpenAlex works via official REST API (CC0 metadata).

    When discipline_filter=True, restricts OpenAlex results to the History concept (C95457728).
    """
    params: dict[str, str] = {
        "search": query.strip(),
        "per-page": str(min(max(limit, 1), 50)),
    }
    email = os.environ.get("ACADEMIC_CONTACT_EMAIL", "").strip()
    if email:
        params["mailto"] = email

    filters: list[str] = []
    if language and language.lower() != "all":
        filters.append(f"language:{language.lower()}")
    if year_from and year_to:
        filters.append(f"publication_year:{year_from}-{year_to}")
    elif year_from:
        filters.append(f"from_publication_date:{year_from}-01-01")
    elif year_to:
        filters.append(f"to_publication_date:{year_to}-12-31")
    if discipline_filter:
        filters.append("concepts.id:C95457728")
    if filters:
        params["filter"] = ",".join(filters)

    if sort == "cited":
        params["sort"] = "cited_by_count:desc"
    elif sort == "date":
        params["sort"] = "publication_date:desc"

    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
    data = http_get_json(url, timeout=15)
    total = int((data.get("meta") or {}).get("count") or 0)
    results = [parse_openalex_work(w) for w in (data.get("results") or [])]
    return results, total


def search_crossref(
    query: str,
    limit: int = 10,
    year_from: int | None = None,
    year_to: int | None = None,
    sort: str = "relevance",
) -> tuple[list[dict[str, Any]], int]:
    """Search CrossRef works via official public REST API."""
    params: dict[str, str] = {
        "query": query,
        "rows": str(min(max(limit, 1), 30)),
    }
    email = os.environ.get("ACADEMIC_CONTACT_EMAIL", "").strip()
    if email:
        params["mailto"] = email

    filters: list[str] = []
    if year_from:
        filters.append(f"from-pub-date:{year_from}")
    if year_to:
        filters.append(f"until-pub-date:{year_to}")
    if filters:
        params["filter"] = ",".join(filters)
    if sort == "cited":
        params["sort"] = "is-referenced-by-count"
        params["order"] = "desc"
    elif sort == "date":
        params["sort"] = "published"
        params["order"] = "desc"

    url = "https://api.crossref.org/works?" + urllib.parse.urlencode(params)
    data = http_get_json(url, timeout=15)
    msg = data.get("message") or {}
    total = int(msg.get("total-results") or 0)
    results: list[dict[str, Any]] = []
    for it in msg.get("items") or []:
        titles = it.get("title") or []
        title = (titles[0] if titles else "").strip()
        if not title:
            continue
        authors = []
        for a in it.get("author") or []:
            family = a.get("family") or ""
            given = a.get("given") or ""
            full = f"{family}{given}" if re.search(r"[\u4e00-\u9fff]", family + given) else f"{given} {family}".strip()
            if full:
                authors.append(full)
        venue_list = it.get("container-title") or []
        venue = venue_list[0] if venue_list else ""
        date_parts = (
            (it.get("published-print") or {}).get("date-parts")
            or (it.get("published-online") or {}).get("date-parts")
            or (it.get("issued") or {}).get("date-parts")
            or [[None]]
        )
        year = date_parts[0][0] if date_parts and date_parts[0] else None
        doi = it.get("DOI")
        abstract_raw = it.get("abstract") or ""
        abstract = re.sub(r"<[^>]+>", "", abstract_raw).strip()
        primary_url = it.get("URL") or (f"https://doi.org/{doi}" if doi else cnki_locate_url(title))
        item = {
            "title": title,
            "authors": authors,
            "institutions": [],
            "year": year,
            "venue": venue,
            "volume": it.get("volume") or "",
            "issue": it.get("issue") or "",
            "pages": it.get("page") or "",
            "type": it.get("type") or "journal-article",
            "language": it.get("language") or "",
            "cited_by_count": it.get("is-referenced-by-count", 0),
            "referenced_works_count": it.get("reference-count", 0),
            "abstract": abstract,
            "keywords": [],
            "doi": doi,
            "openalex_id": None,
            "is_oa": False,
            "oa_pdf_url": None,
            "primary_url": primary_url,
            "cnki_locate_url": cnki_locate_url(title),
            "cnki_kns_url": cnki_kns_url(title),
            "source": "crossref",
        }
        results.append(_enrich_history_meta(item))
    return results, total


def search_semantic_scholar(
    query: str,
    limit: int = 10,
    year_from: int | None = None,
    year_to: int | None = None,
) -> tuple[list[dict[str, Any]], int]:
    """Query Semantic Scholar Graph API (official public tier, optional SEMANTIC_SCHOLAR_API_KEY)."""
    fields = "title,authors,year,venue,citationCount,abstract,externalIds,openAccessPdf,url,publicationTypes"
    params: dict[str, str] = {
        "query": query,
        "limit": str(min(max(limit, 1), 25)),
        "fields": fields,
    }
    if year_from and year_to:
        params["year"] = f"{year_from}-{year_to}"
    elif year_from:
        params["year"] = f"{year_from}-"
    elif year_to:
        params["year"] = f"-{year_to}"

    headers: dict[str, str] = {}
    api_key = os.environ.get("SEMANTIC_SCHOLAR_API_KEY", "").strip()
    if api_key:
        headers["x-api-key"] = api_key

    url = "https://api.semanticscholar.org/graph/v1/paper/search?" + urllib.parse.urlencode(params)
    data = http_get_json(url, timeout=10, extra_headers=headers)
    total = int(data.get("total") or 0)
    results: list[dict[str, Any]] = []
    for it in data.get("data") or []:
        title = (it.get("title") or "").strip()
        if not title:
            continue
        authors = [a.get("name") for a in (it.get("authors") or []) if a.get("name")]
        ext_ids = it.get("externalIds") or {}
        doi = ext_ids.get("DOI")
        oa_pdf = (it.get("openAccessPdf") or {}).get("url")
        primary_url = oa_pdf or it.get("url") or (f"https://doi.org/{doi}" if doi else cnki_locate_url(title))
        item = {
            "title": title,
            "authors": authors,
            "institutions": [],
            "year": it.get("year"),
            "venue": it.get("venue") or "",
            "volume": "",
            "issue": "",
            "pages": "",
            "type": ", ".join(it.get("publicationTypes") or ["article"]),
            "language": "zh" if re.search(r"[\u4e00-\u9fff]", title) else "en",
            "cited_by_count": it.get("citationCount", 0),
            "referenced_works_count": 0,
            "abstract": (it.get("abstract") or "").strip(),
            "keywords": [],
            "doi": doi,
            "openalex_id": None,
            "is_oa": bool(oa_pdf),
            "oa_pdf_url": oa_pdf,
            "primary_url": primary_url,
            "cnki_locate_url": cnki_locate_url(title),
            "cnki_kns_url": cnki_kns_url(title),
            "source": "semantic_scholar",
        }
        results.append(_enrich_history_meta(item))
    return results, total


def search_doaj(query: str, limit: int = 10) -> tuple[list[dict[str, Any]], int]:
    """Query DOAJ (Directory of Open Access Journals) official public articles API."""
    q = urllib.parse.quote(query.strip())
    page_size = min(max(limit, 1), 25)
    url = f"https://doaj.org/api/search/articles/{q}?page=1&pageSize={page_size}"
    data = http_get_json(url, timeout=12)
    total = int(data.get("total") or 0)
    results: list[dict[str, Any]] = []
    for raw in data.get("results") or []:
        bib = raw.get("bibjson") or {}
        title = (bib.get("title") or "").strip()
        if not title:
            continue
        authors = [a.get("name") for a in (bib.get("author") or []) if a.get("name")]
        journal = bib.get("journal") or {}
        venue = journal.get("title") or ""
        year_raw = bib.get("year")
        year = int(year_raw) if year_raw and str(year_raw).isdigit() else None
        doi = None
        for ident in bib.get("identifier") or []:
            if (ident.get("type") or "").lower() == "doi":
                doi = ident.get("id")
                break
        fulltext_url = None
        for lk in bib.get("link") or []:
            if lk.get("type") == "fulltext" and lk.get("url"):
                fulltext_url = lk["url"]
                break
        sp = bib.get("start_page") or ""
        ep = bib.get("end_page") or ""
        pages = f"{sp}-{ep}" if sp and ep else sp
        item = {
            "title": title,
            "authors": authors,
            "institutions": [],
            "year": year,
            "venue": venue,
            "volume": journal.get("volume") or "",
            "issue": journal.get("number") or "",
            "pages": pages,
            "type": "journal-article",
            "language": ", ".join(journal.get("language") or []),
            "cited_by_count": None,
            "referenced_works_count": 0,
            "abstract": (bib.get("abstract") or "").strip(),
            "keywords": bib.get("keywords") or [],
            "doi": doi,
            "openalex_id": None,
            "is_oa": True,
            "oa_pdf_url": fulltext_url,
            "primary_url": fulltext_url or (f"https://doi.org/{doi}" if doi else cnki_locate_url(title)),
            "cnki_locate_url": cnki_locate_url(title),
            "cnki_kns_url": cnki_kns_url(title),
            "source": "doaj",
        }
        results.append(_enrich_history_meta(item))
    return results, total


def search_aminer(
    query: str,
    limit: int = 10,
    year_from: int | None = None,
    year_to: int | None = None,
) -> tuple[list[dict[str, Any]], int, str]:
    """Optional official AMiner Open Platform paper search (requires user's AMINER_API_KEY).

    Significantly improves Chinese journal and Chinese scholar paper coverage when enabled.
    Returns (items, total, status_note).
    """
    api_key = os.environ.get("AMINER_API_KEY", "").strip()
    if not api_key:
        return [], 0, "skipped(set AMINER_API_KEY to enable official AMiner API)"

    params: dict[str, str] = {
        "title": query.strip(),
        "page": "0",
        "size": str(min(max(limit, 1), 20)),
    }
    url = "https://datacenter.aminer.cn/gateway/open_platform/api/paper/search?" + urllib.parse.urlencode(params)
    try:
        data = http_get_json(url, timeout=12, extra_headers={"Authorization": api_key})
        raw_list = data.get("data") or []
        if isinstance(raw_list, dict):
            raw_list = raw_list.get("items") or raw_list.get("data") or []
        total = int(data.get("total") or len(raw_list))
        results: list[dict[str, Any]] = []
        for it in raw_list:
            if not isinstance(it, dict):
                continue
            title = (it.get("title_zh") or it.get("title") or "").strip()
            if not title:
                continue
            year_raw = it.get("year")
            year = int(year_raw) if year_raw and str(year_raw).isdigit() else None
            if year_from and year and year < year_from:
                continue
            if year_to and year and year > year_to:
                continue
            authors: list[str] = []
            for a in it.get("authors") or []:
                if isinstance(a, dict):
                    nm = a.get("name_zh") or a.get("name")
                    if nm:
                        authors.append(nm)
                elif isinstance(a, str) and a.strip():
                    authors.append(a.strip())
            venue_obj = it.get("venue")
            if isinstance(venue_obj, dict):
                venue = venue_obj.get("name_zh") or venue_obj.get("raw") or venue_obj.get("name") or ""
            else:
                venue = str(venue_obj or "")
            doi = it.get("doi") or None
            paper_id = it.get("id") or ""
            primary_url = f"https://www.aminer.cn/pub/{paper_id}" if paper_id else (f"https://doi.org/{doi}" if doi else cnki_locate_url(title))
            item = {
                "title": title,
                "authors": authors,
                "institutions": [],
                "year": year,
                "venue": venue,
                "volume": str(it.get("volume") or ""),
                "issue": str(it.get("issue") or ""),
                "pages": f"{it.get('page_start', '')}-{it.get('page_end', '')}".strip("-"),
                "type": "journal-article",
                "language": "zh" if re.search(r"[\u4e00-\u9fff]", title) else "en",
                "cited_by_count": it.get("n_citation"),
                "referenced_works_count": 0,
                "abstract": (it.get("abstract_zh") or it.get("abstract") or "").strip(),
                "keywords": (it.get("keywords_zh") or it.get("keywords") or [])[:8],
                "doi": doi,
                "openalex_id": None,
                "is_oa": False,
                "oa_pdf_url": None,
                "primary_url": primary_url,
                "cnki_locate_url": cnki_locate_url(title),
                "cnki_kns_url": cnki_kns_url(title),
                "source": "aminer",
            }
            results.append(_enrich_history_meta(item))
        return results, total, "ok"
    except Exception as e:
        return [], 0, f"fallback({type(e).__name__})"


def merge_and_rank(
    lists: list[list[dict[str, Any]]],
    limit: int,
    prefer_history_core: bool = True,
    core_journals_only: bool = False,
) -> list[dict[str, Any]]:
    """Deduplicate by DOI and normalized title, optionally boosting or filtering core history journals."""
    seen_doi: set[str] = set()
    seen_title: set[str] = set()
    merged: list[dict[str, Any]] = []

    for lst in lists:
        for item in lst:
            doi_key = (item.get("doi") or "").lower().strip()
            title_key = normalize_title(item.get("title") or "")
            if not title_key:
                continue
            if doi_key and doi_key in seen_doi:
                continue
            if title_key in seen_title:
                continue
            if core_journals_only and not item.get("is_history_core"):
                continue
            if doi_key:
                seen_doi.add(doi_key)
            seen_title.add(title_key)
            merged.append(item)

    if prefer_history_core and not core_journals_only:
        merged.sort(key=lambda x: (x.get("_journal_weight") or 0), reverse=True)

    return merged[:limit]
