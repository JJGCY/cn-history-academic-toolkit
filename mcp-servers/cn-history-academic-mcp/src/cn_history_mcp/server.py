"""FastMCP Server for Chinese & International History Academic Search.

Uses official public scholarly APIs (OpenAlex, CrossRef, Semantic Scholar, DOAJ)
and provides compliant CNKI search URL builders for manual browser inspection.
"""

from __future__ import annotations

import json
import re
import urllib.parse
from typing import Any

try:
    from mcp.server.mcpserver import MCPServer as FastMCP
except ImportError:
    from mcp.server.fastmcp import FastMCP

from .analysis import analyze_historiography_items
from .bib_importer import load_local_bibliography
from .citations import (
    format_bibtex,
    format_chicago,
    format_citation,
    format_gbt7714,
    format_lishi_yanjiu,
    format_ris,
)
from .history_taxonomy import (
    CHINESE_HISTORY_CORE_JOURNALS,
    HISTORY_PERIODS,
    INTERNATIONAL_HISTORY_JOURNALS,
    expand_bilingual_query,
)
from .sources import (
    _enrich_history_meta,
    cnki_kns_url,
    cnki_locate_url,
    http_get_json,
    merge_and_rank,
    parse_openalex_work,
    search_aminer,
    search_crossref,
    search_doaj,
    search_openalex,
    search_semantic_scholar,
)

mcp = FastMCP("cn-history-academic-mcp")


def _clean_item(item: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in item.items() if not k.startswith("_")}


def _attach_citations(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    cleaned: list[dict[str, Any]] = []
    for idx, item in enumerate(items, start=1):
        c = _clean_item(item)
        c["index"] = idx
        c["citation_lishi_yanjiu"] = format_lishi_yanjiu(c)
        c["citation_gbt7714"] = format_gbt7714(c)
        cleaned.append(c)
    return cleaned


def _execute_multi_source_search(
    query: str,
    limit: int = 12,
    year_from: int | None = None,
    year_to: int | None = None,
    language: str = "zh",
    sort: str = "relevance",
    source: str = "auto",
    period: str | None = None,
    core_journals_only: bool = False,
    prefer_history_core: bool = True,
    bilingual_expand: bool = True,
    discipline_filter: bool = False,
) -> tuple[list[dict[str, Any]], dict[str, Any], dict[str, Any]]:
    limit = min(max(limit, 1), 30)
    fetch_limit = min(limit * 2 if core_journals_only else limit, 30)
    expansion = expand_bilingual_query(query, period=period)
    buckets: list[list[dict[str, Any]]] = []
    diagnostics: dict[str, Any] = {}

    if source in ("auto", "aminer"):
        am_items, am_total, am_note = search_aminer(
            query, limit=min(15, fetch_limit), year_from=year_from, year_to=year_to
        )
        diagnostics["aminer"] = {"status": am_note, "total_matches": am_total, "fetched": len(am_items)}
        if am_items:
            buckets.append(am_items)

    if source in ("auto", "openalex"):
        try:
            oa_items, oa_total = search_openalex(
                query,
                limit=fetch_limit,
                year_from=year_from,
                year_to=year_to,
                language=language,
                sort=sort,
                discipline_filter=discipline_filter,
            )
            if language == "zh" and len(oa_items) < max(4, limit // 2):
                oa_all, oa_all_total = search_openalex(
                    query,
                    limit=fetch_limit,
                    year_from=year_from,
                    year_to=year_to,
                    language="all",
                    sort=sort,
                    discipline_filter=discipline_filter,
                )
                oa_items = merge_and_rank(
                    [oa_items, oa_all], fetch_limit, prefer_history_core=prefer_history_core, core_journals_only=False
                )
                oa_total = max(oa_total, oa_all_total)
            diagnostics["openalex"] = {"status": "ok", "total_matches": oa_total, "fetched": len(oa_items)}
            buckets.append(oa_items)
        except Exception as e:
            diagnostics["openalex"] = {"status": f"error: {e}"}

        en_q = expansion.get("suggested_en_query") or ""
        if bilingual_expand and en_q and language in ("all", "zh"):
            try:
                en_items, en_total = search_openalex(
                    en_q,
                    limit=min(10, fetch_limit),
                    year_from=year_from,
                    year_to=year_to,
                    language="en",
                    sort=sort,
                    discipline_filter=discipline_filter,
                )
                diagnostics["openalex_bilingual"] = {
                    "query": en_q,
                    "status": "ok",
                    "total_matches": en_total,
                    "fetched": len(en_items),
                }
                buckets.append(en_items)
            except Exception as e:
                diagnostics["openalex_bilingual"] = {"query": en_q, "status": f"error: {e}"}

    if source in ("auto", "crossref"):
        need_more = sum(len(b) for b in buckets) < limit
        if source == "crossref" or need_more:
            try:
                cr_items, cr_total = search_crossref(
                    query, limit=fetch_limit, year_from=year_from, year_to=year_to, sort=sort
                )
                diagnostics["crossref"] = {"status": "ok", "total_matches": cr_total, "fetched": len(cr_items)}
                buckets.append(cr_items)
            except Exception as e:
                diagnostics["crossref"] = {"status": f"error: {e}"}

    if source in ("auto", "semantic_scholar"):
        need_more = sum(len(b) for b in buckets) < limit or source == "semantic_scholar"
        if need_more:
            s2_q = expansion.get("suggested_en_query") or query
            try:
                s2_items, s2_total = search_semantic_scholar(
                    s2_q, limit=min(10, fetch_limit), year_from=year_from, year_to=year_to
                )
                diagnostics["semantic_scholar"] = {
                    "query": s2_q,
                    "status": "ok",
                    "total_matches": s2_total,
                    "fetched": len(s2_items),
                }
                buckets.append(s2_items)
            except Exception as e:
                diagnostics["semantic_scholar"] = {"status": f"fallback({type(e).__name__})"}

    if source in ("auto", "doaj"):
        if source == "doaj" or sum(len(b) for b in buckets) < limit:
            try:
                doaj_items, doaj_total = search_doaj(query, limit=min(10, fetch_limit))
                diagnostics["doaj"] = {"status": "ok", "total_matches": doaj_total, "fetched": len(doaj_items)}
                buckets.append(doaj_items)
            except Exception as e:
                diagnostics["doaj"] = {"status": f"fallback({type(e).__name__})"}

    merged = merge_and_rank(
        buckets,
        limit=limit,
        prefer_history_core=prefer_history_core,
        core_journals_only=core_journals_only,
    )
    return _attach_citations(merged), diagnostics, expansion


@mcp.tool()
def search_history_papers(
    query: str,
    limit: int = 12,
    year_from: int | None = None,
    year_to: int | None = None,
    language: str = "zh",
    sort: str = "relevance",
    source: str = "auto",
    period: str | None = None,
    core_journals_only: bool = False,
    prefer_history_core: bool = True,
    bilingual_expand: bool = True,
    discipline_filter: bool = False,
) -> str:
    """通过官方开放学术 API 多源检索中国史、世界史与国际汉学研究论文，自动识别史学核心期刊并生成规范引文。

    Args:
        query: 检索关键词或专题（支持中文或英文）
        limit: 返回文献数量，默认 12，最大 30
        year_from: 起始发表年份（如 2018），可选
        year_to: 截止发表年份（如 2026），可选
        language: 语言过滤，"zh"（优先中文并补充双语）、"all"（中英文混合）、"en"（国际英文汉学）
        sort: 排序方式，"relevance"（相关性）、"cited"（被引降序）、"date"（时间降序）
        source: 数据源，"auto"（多源聚合，配置 AMINER_API_KEY 后自动启用 AMiner）、"openalex"、"crossref"、"semantic_scholar"、"doaj"、"aminer"
        period: 可选断代/专门史领域（如 "明清史"、"晚清民国史"、"社会经济史" 等）
        core_journals_only: 是否仅保留命中内置中外史学核心期刊表的论文
        prefer_history_core: 是否优先将《历史研究》《中国史研究》等史学核心期刊置前
        bilingual_expand: 是否自动扩展史学双语检索词以提升国际汉学论文召回率
        discipline_filter: 是否在 OpenAlex 检索中严格限定 History 学科概念（默认 False 以兼容跨学科经济史/社会史论文）
    """
    results, diagnostics, expansion = _execute_multi_source_search(
        query=query,
        limit=limit,
        year_from=year_from,
        year_to=year_to,
        language=language,
        sort=sort,
        source=source,
        period=period,
        core_journals_only=core_journals_only,
        prefer_history_core=prefer_history_core,
        bilingual_expand=bilingual_expand,
        discipline_filter=discipline_filter,
    )
    payload = {
        "query": query,
        "period": period or "",
        "count": len(results),
        "bilingual_expansion": expansion,
        "cnki_search_page_url": cnki_locate_url(query),
        "cnki_kns_search_url": cnki_kns_url(query),
        "sources": diagnostics,
        "results": results,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


@mcp.tool()
def search_papers(
    query: str,
    limit: int = 10,
    year_from: int | None = None,
    year_to: int | None = None,
    language: str = "zh",
    sort: str = "relevance",
    source: str = "auto",
) -> str:
    """兼容版文献检索入口（默认启用史学核心期刊加权与官方开放学术 API 聚合）。"""
    return search_history_papers(
        query=query,
        limit=limit,
        year_from=year_from,
        year_to=year_to,
        language=language,
        sort=sort,
        source=source,
    )


def _lookup_single_paper(identifier: str) -> dict[str, Any] | None:
    ident = (identifier or "").strip()
    if not ident:
        return None
    if re.match(r"^W\d+$", ident, re.I):
        w = http_get_json(f"https://api.openalex.org/works/{ident.upper()}", timeout=15)
        return parse_openalex_work(w)
    if ident.startswith("10.") or "doi.org/" in ident.lower():
        clean_doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", ident, flags=re.I).strip()
        try:
            w = http_get_json(
                f"https://api.openalex.org/works/https://doi.org/{urllib.parse.quote(clean_doi)}",
                timeout=15,
            )
            return parse_openalex_work(w)
        except Exception:
            cr = http_get_json(f"https://api.crossref.org/works/{urllib.parse.quote(clean_doi)}", timeout=15)
            msg = cr.get("message") or {}
            titles = msg.get("title") or [ident]
            item = {
                "title": titles[0],
                "authors": [
                    f"{a.get('family', '')}{a.get('given', '')}".strip() for a in (msg.get("author") or [])
                ],
                "institutions": [],
                "year": ((msg.get("issued") or {}).get("date-parts") or [[None]])[0][0],
                "venue": (msg.get("container-title") or [""])[0],
                "volume": msg.get("volume") or "",
                "issue": msg.get("issue") or "",
                "pages": msg.get("page") or "",
                "cited_by_count": msg.get("is-referenced-by-count", 0),
                "abstract": re.sub(r"<[^>]+>", "", msg.get("abstract") or "").strip(),
                "doi": clean_doi,
                "primary_url": msg.get("URL") or f"https://doi.org/{clean_doi}",
                "cnki_locate_url": cnki_locate_url(titles[0]),
                "cnki_kns_url": cnki_kns_url(titles[0]),
                "source": "crossref",
            }
            return _enrich_history_meta(item)

    oa_items, _ = search_openalex(ident, limit=3, language="all", sort="relevance")
    if oa_items:
        return oa_items[0]
    cr_items, _ = search_crossref(ident, limit=3)
    if cr_items:
        return cr_items[0]
    return None


@mcp.tool()
def get_paper_details(identifier: str) -> str:
    """获取单篇史学文献完整详情、核心期刊识别及四体例引文（《历史研究》、GB/T 7714、Chicago、BibTeX/RIS）。

    Args:
        identifier: 文献 DOI（如 10.xxx）、OpenAlex ID（如 W439...）或精确文献标题
    """
    try:
        work = _lookup_single_paper(identifier)
    except Exception as e:
        return json.dumps(
            {"error": f"查询失败: {e}", "cnki_locate_url": cnki_locate_url(identifier)},
            ensure_ascii=False,
        )

    if not work:
        return json.dumps(
            {"error": "未找到匹配文献", "cnki_locate_url": cnki_locate_url(identifier)},
            ensure_ascii=False,
        )

    clean = _clean_item(work)
    clean["citation_lishi_yanjiu"] = format_lishi_yanjiu(clean)
    clean["citation_gbt7714"] = format_gbt7714(clean)
    clean["citation_chicago"] = format_chicago(clean)
    clean["citation_bibtex"] = format_bibtex(clean)
    clean["citation_ris"] = format_ris(clean)
    return json.dumps(clean, ensure_ascii=False, indent=2)


@mcp.tool()
def get_literature_catalog(
    target: str,
    mode: str = "topic",
    limit: int = 20,
    year_from: int | None = None,
    year_to: int | None = None,
    language: str = "zh",
) -> str:
    """生成史学专题文献目录、史学期刊目录，或某篇论文的参考文献/施引文献网络。

    Args:
        target: 主题关键词（mode="topic"）、期刊名称（mode="venue"），或论文 DOI/OpenAlex ID/标题（mode="references"/"citations"）
        mode: "topic"、"venue"、"references"、"citations"
        limit: 目录条目上限，默认 20，最大 50
        year_from: 起始年份（可选）
        year_to: 截止年份（可选）
        language: 语言过滤，默认 "zh"，可设 "all"
    """
    limit = min(max(limit, 1), 50)
    items: list[dict[str, Any]] = []
    meta_info: dict[str, Any] = {"target": target, "mode": mode}

    try:
        if mode == "topic":
            items, total = search_openalex(
                target, limit=limit, year_from=year_from, year_to=year_to, language=language, sort="cited"
            )
            if language == "zh" and len(items) < min(8, limit):
                extra, extra_total = search_openalex(
                    target, limit=limit, year_from=year_from, year_to=year_to, language="all", sort="cited"
                )
                items = merge_and_rank([items, extra], limit, prefer_history_core=True)
                total = max(total, extra_total)
            meta_info["total_matches"] = total
            meta_info["cnki_search_page_url"] = cnki_locate_url(target)

        elif mode == "venue":
            src_url = "https://api.openalex.org/sources?" + urllib.parse.urlencode({"search": target, "per-page": "3"})
            src_data = http_get_json(src_url, timeout=15)
            sources = src_data.get("results") or []
            if not sources:
                return json.dumps(
                    {"error": f"未找到期刊: {target}", "cnki_search_page_url": cnki_locate_url(target)},
                    ensure_ascii=False,
                )
            src = sources[0]
            src_id = (src.get("id") or "").replace("https://openalex.org/", "")
            meta_info["matched_venue"] = src.get("display_name")
            meta_info["venue_id"] = src_id
            filters = [f"primary_location.source.id:{src_id}"]
            if year_from and year_to:
                filters.append(f"publication_year:{year_from}-{year_to}")
            elif year_from:
                filters.append(f"from_publication_date:{year_from}-01-01")
            w_url = "https://api.openalex.org/works?" + urllib.parse.urlencode(
                {"filter": ",".join(filters), "sort": "publication_date:desc", "per-page": str(limit)}
            )
            w_data = http_get_json(w_url, timeout=15)
            items = [parse_openalex_work(w) for w in (w_data.get("results") or [])]

        elif mode in ("references", "citations"):
            ident = target.strip()
            if ident.startswith("10.") or "doi.org/" in ident.lower():
                clean_doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", ident, flags=re.I).strip()
                seed = http_get_json(
                    f"https://api.openalex.org/works/https://doi.org/{urllib.parse.quote(clean_doi)}", timeout=15
                )
            elif re.match(r"^W\d+$", ident, re.I):
                seed = http_get_json(f"https://api.openalex.org/works/{ident.upper()}", timeout=15)
            else:
                oa_list, _ = search_openalex(ident, limit=1, language="all")
                if not oa_list or not oa_list[0].get("openalex_id"):
                    return json.dumps({"error": f"未找到种子文献: {target}"}, ensure_ascii=False)
                seed = http_get_json(f"https://api.openalex.org/works/{oa_list[0]['openalex_id']}", timeout=15)

            seed_id = (seed.get("id") or "").replace("https://openalex.org/", "")
            meta_info["seed_title"] = seed.get("display_name")
            meta_info["seed_openalex_id"] = seed_id

            if mode == "citations":
                w_url = "https://api.openalex.org/works?" + urllib.parse.urlencode(
                    {"filter": f"cites:{seed_id}", "sort": "cited_by_count:desc", "per-page": str(limit)}
                )
                w_data = http_get_json(w_url, timeout=15)
                items = [parse_openalex_work(w) for w in (w_data.get("results") or [])]
            else:
                ref_ids = [r.replace("https://openalex.org/", "") for r in (seed.get("referenced_works") or [])[:limit]]
                if ref_ids:
                    w_url = "https://api.openalex.org/works?" + urllib.parse.urlencode(
                        {"filter": "openalex:" + "|".join(ref_ids), "per-page": str(len(ref_ids))}
                    )
                    w_data = http_get_json(w_url, timeout=15)
                    items = [parse_openalex_work(w) for w in (w_data.get("results") or [])]
        else:
            return json.dumps({"error": f"不支持的 mode: {mode}"}, ensure_ascii=False)
    except Exception as e:
        return json.dumps(
            {"error": f"生成文献目录失败: {e}", "cnki_search_page_url": cnki_locate_url(target)},
            ensure_ascii=False,
        )

    attached = _attach_citations(items)
    analysis = analyze_historiography_items(attached, topic=target)
    payload = {
        "meta": meta_info,
        "catalog_count": len(attached),
        "historiography_summary": {
            "core_history_journal_hits": analysis["core_history_journal_hits"],
            "core_journal_ratio": analysis["core_journal_ratio"],
            "year_distribution": analysis["year_distribution"],
            "top_venues": analysis["top_venues"],
            "verification_audit": analysis["verification_audit"],
        },
        "catalog": attached,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


@mcp.tool()
def analyze_historiography(
    topic: str,
    period: str | None = None,
    limit: int = 20,
    year_from: int | None = None,
    year_to: int | None = None,
    language: str = "all",
) -> str:
    """对历史学专题执行多源检索并生成可核验的学术史脉络分析报告（经典高被引、近五年新锐、核心期刊分布与核验审计）。

    Args:
        topic: 研究专题关键词（如 "江南市镇经济"、"唐宋变革"）
        period: 可选断代/专门史领域（如 "明清史"、"社会经济史"）
        limit: 采样文献数量上限，默认 20，最大 30
        year_from: 起始年份（可选）
        year_to: 截止年份（可选）
        language: 默认 "all"（兼顾中文与国际汉学英文文献）
    """
    results, diagnostics, expansion = _execute_multi_source_search(
        query=topic,
        limit=limit,
        year_from=year_from,
        year_to=year_to,
        language=language,
        sort="relevance",
        source="auto",
        period=period,
        core_journals_only=False,
        prefer_history_core=True,
        bilingual_expand=True,
    )
    analysis = analyze_historiography_items(results, topic=topic)
    payload = {
        "topic": topic,
        "period": period or "",
        "bilingual_expansion": expansion,
        "sources": diagnostics,
        "analysis": analysis,
        "papers": results,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


@mcp.tool()
def export_citations(
    identifiers: list[str],
    style: str = "lishi_yanjiu",
) -> str:
    """批量将论文 DOI / OpenAlex ID / 精确标题格式化为指定史学引文格式。

    Args:
        identifiers: 文献标识符列表（DOI、OpenAlex ID 或标题）
        style: 引文风格："lishi_yanjiu"（《历史研究》）、"gbt7714"、"chicago"、"bibtex"、"ris"
    """
    formatted: list[dict[str, Any]] = []
    for ident in identifiers[:30]:
        try:
            work = _lookup_single_paper(ident)
        except Exception as e:
            formatted.append({"input": ident, "error": str(e)})
            continue
        if not work:
            formatted.append({"input": ident, "error": "not_found", "cnki_locate_url": cnki_locate_url(ident)})
            continue
        clean = _clean_item(work)
        formatted.append(
            {
                "input": ident,
                "title": clean.get("title"),
                "verification_status": clean.get("verification_status"),
                "style": style,
                "formatted": format_citation(clean, style=style),
            }
        )
    joined = "\n\n".join(x["formatted"] for x in formatted if x.get("formatted"))
    return json.dumps(
        {"style": style, "count": len(formatted), "items": formatted, "combined_text": joined},
        ensure_ascii=False,
        indent=2,
    )


@mcp.tool()
def build_cnki_browser_url(
    title_or_query: str,
    period: str | None = None,
) -> str:
    """生成合规的知网检索/定位链接及史学核心刊推荐，供用户在浏览器中人工打开核对。

    Args:
        title_or_query: 文献精确标题或史学研究关键词
        period: 可选断代/专门史领域（返回推荐核对的核心史学期刊）
    """
    q = (title_or_query or "").strip()
    period_info = HISTORY_PERIODS.get(period or "", {})
    return json.dumps(
        {
            "query": q,
            "period": period or "",
            "cnki_space_url": cnki_locate_url(q),
            "cnki_kns_url": cnki_kns_url(q),
            "recommended_history_journals": period_info.get("journals") or ["历史研究", "中国史研究", "近代史研究", "世界历史"],
            "usage_hint": "请在浏览器中手动打开 cnki_space_url 或 cnki_kns_url 核对原文；遇验证码或机构登录请人工操作，切勿自动化绕过。",
        },
        ensure_ascii=False,
        indent=2,
    )


@mcp.tool()
def import_local_bibliography(
    file_path: str,
    fmt: str = "auto",
    analyze: bool = True,
    citation_style: str = "lishi_yanjiu",
    core_journals_only: bool = False,
    prefer_history_core: bool = True,
    limit: int = 100,
) -> str:
    """解析用户从知网/Zotero/EndNote 合法导出的本地题录文件（RefWorks / RIS / BibTeX），自动识别史学核心期刊、去重并生成学术史脉络与规范引文。

    Args:
        file_path: 本地题录文件的绝对或相对路径（.txt RefWorks、.ris 或 .bib）
        fmt: 格式，"auto"（自动检测）、"refworks"、"ris"、"bibtex"
        analyze: 是否同步输出学术史脉络分析（年代分布、核心期刊分布、高频关键词等）
        citation_style: 批量引文风格："lishi_yanjiu"、"gbt7714"、"chicago"、"bibtex"、"ris"
        core_journals_only: 是否仅保留命中内置中外史学核心期刊表的条目
        prefer_history_core: 是否优先将史学核心期刊条目排在前面
        limit: 返回条目上限，默认 100，最大 200
    """
    limit = min(max(limit, 1), 200)
    try:
        raw_items, detected_fmt = load_local_bibliography(file_path, fmt=fmt)
    except Exception as e:
        return json.dumps({"error": f"导入本地题录失败: {e}"}, ensure_ascii=False)

    ranked = merge_and_rank(
        [raw_items],
        limit=limit,
        prefer_history_core=prefer_history_core,
        core_journals_only=core_journals_only,
    )
    attached = _attach_citations(ranked)
    formatted_citations = [format_citation(it, style=citation_style) for it in attached]

    payload: dict[str, Any] = {
        "file_path": file_path,
        "detected_format": detected_fmt,
        "raw_count": len(raw_items),
        "returned_count": len(attached),
        "citation_style": citation_style,
        "formatted_citations": formatted_citations,
        "papers": attached,
    }
    if analyze:
        payload["analysis"] = analyze_historiography_items(attached, topic=file_path)
    return json.dumps(payload, ensure_ascii=False, indent=2)


@mcp.tool()
def list_history_core_journals(category: str = "all") -> str:
    """列出内置的中国史与国际汉学核心期刊及断代专门史分类词表。

    Args:
        category: "all"、"zh"（中文核心史学期刊）、"en"（国际汉学/历史期刊）、"periods"（断代与专门史）
    """
    cat = (category or "all").lower().strip()
    data: dict[str, Any] = {}
    if cat in ("all", "zh"):
        data["chinese_history_core_journals"] = CHINESE_HISTORY_CORE_JOURNALS
    if cat in ("all", "en"):
        data["international_history_journals"] = INTERNATIONAL_HISTORY_JOURNALS
    if cat in ("all", "periods"):
        data["history_periods"] = HISTORY_PERIODS
    return json.dumps(data, ensure_ascii=False, indent=2)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
