"""Historiography analysis and literature synthesis utilities."""

from __future__ import annotations

from collections import Counter
from datetime import datetime
from typing import Any


def analyze_historiography_items(
    items: list[dict[str, Any]],
    topic: str = "",
    current_year: int | None = None,
) -> dict[str, Any]:
    """Produce a verifiable historiography matrix from retrieved paper metadata."""
    now_year = current_year or datetime.now().year
    recent_cutoff = now_year - 4

    by_year: Counter[str] = Counter()
    by_venue: Counter[str] = Counter()
    by_keyword: Counter[str] = Counter()
    by_source: Counter[str] = Counter()
    verification_counts: Counter[str] = Counter()

    core_count = 0
    oa_count = 0
    recent_papers: list[dict[str, Any]] = []
    classic_papers: list[dict[str, Any]] = []

    for it in items:
        y = it.get("year")
        by_year[str(y) if y else "未知"] += 1
        venue = (it.get("venue") or "").strip() or "未知来源"
        by_venue[venue] += 1
        by_source[it.get("source") or "unknown"] += 1
        verification_counts[it.get("verification_status") or "unknown"] += 1

        if it.get("is_history_core"):
            core_count += 1
        if it.get("is_oa"):
            oa_count += 1

        for kw in it.get("keywords") or []:
            if kw:
                by_keyword[kw] += 1

        summary_card = {
            "title": it.get("title"),
            "authors": (it.get("authors") or [])[:3],
            "year": y,
            "venue": venue,
            "is_history_core": bool(it.get("is_history_core")),
            "cited_by_count": it.get("cited_by_count"),
            "doi": it.get("doi"),
            "verification_status": it.get("verification_status"),
            "primary_url": it.get("primary_url"),
        }

        if isinstance(y, int) and y >= recent_cutoff:
            recent_papers.append(summary_card)
        if (it.get("cited_by_count") or 0) > 0:
            classic_papers.append(summary_card)

    classic_papers.sort(key=lambda x: (x.get("cited_by_count") or 0), reverse=True)
    recent_papers.sort(key=lambda x: (x.get("year") or 0, x.get("is_history_core")), reverse=True)

    total = len(items)
    return {
        "topic": topic,
        "total_analyzed": total,
        "core_history_journal_hits": core_count,
        "core_journal_ratio": round(core_count / total, 3) if total else 0.0,
        "open_access_count": oa_count,
        "source_breakdown": dict(by_source),
        "verification_audit": {
            "counts": dict(verification_counts),
            "note": "metadata_verified 表示含结构化 DOI/刊名/年份信息；partial_metadata 表示部分书目字段缺失。正式引用前请核对原始论文全文与页码。",
        },
        "year_distribution": dict(sorted(by_year.items(), key=lambda x: x[0], reverse=True)),
        "top_venues": [{"venue": v, "count": c} for v, c in by_venue.most_common(10)],
        "top_keywords": [{"keyword": k, "count": c} for k, c in by_keyword.most_common(12)],
        "highly_cited_foundations": classic_papers[:8],
        "recent_frontier_papers": recent_papers[:8],
    }
