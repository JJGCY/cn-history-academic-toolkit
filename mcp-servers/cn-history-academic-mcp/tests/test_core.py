"""Offline unit tests for cn-history-academic-mcp."""

from __future__ import annotations

import json
import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from cn_history_mcp.analysis import analyze_historiography_items  # noqa: E402
from cn_history_mcp.citations import (  # noqa: E402
    format_bibtex,
    format_chicago,
    format_gbt7714,
    format_lishi_yanjiu,
    format_ris,
)
from cn_history_mcp.history_taxonomy import (  # noqa: E402
    expand_bilingual_query,
    match_history_journal,
)
from cn_history_mcp.bib_importer import parse_bibtex, parse_refworks, parse_ris  # noqa: E402
from cn_history_mcp.server import (  # noqa: E402
    build_cnki_browser_url,
    import_local_bibliography,
    list_history_core_journals,
)
from cn_history_mcp.sources import (  # noqa: E402
    _enrich_history_meta,
    build_polite_user_agent,
    merge_and_rank,
    search_aminer,
)


def test_polite_user_agent_etiquette() -> None:
    ua = build_polite_user_agent()
    assert ua.startswith("cn-history-academic-mcp/")
    assert "Mozilla" not in ua and "Chrome" not in ua


def test_match_history_journal() -> None:
    j1 = match_history_journal("历史研究")
    assert j1 is not None and j1["tier"] == "top"
    j2 = match_history_journal("Late Imperial China")
    assert j2 is not None and j2["lang"] == "en"
    j3 = match_history_journal("清华大学学报（哲学社会科学版）")
    assert j3 is not None
    assert match_history_journal("Random Unknown Journal 123") is None


def test_bilingual_expansion() -> None:
    exp = expand_bilingual_query("明清江南一条鞭法", period="明清史")
    assert "Single Whip Reform" in exp["matched_en_terms"]
    assert "Jiangnan" in exp["matched_en_terms"]
    assert "清史研究" in exp["recommended_journals"]
    assert exp["suggested_en_query"]


def test_citation_formats() -> None:
    sample = {
        "title": "明代江南市镇与白银流通",
        "authors": ["张三", "李四"],
        "year": 2021,
        "venue": "历史研究",
        "volume": "",
        "issue": "3",
        "pages": "45-62",
        "doi": "10.1234/lsyj.2021.03.004",
        "primary_url": "https://doi.org/10.1234/lsyj.2021.03.004",
    }
    ls = format_lishi_yanjiu(sample)
    assert "张三、李四：《明代江南市镇与白银流通》，《历史研究》2021年第3期，第45-62页。" == ls
    gbt = format_gbt7714(sample)
    assert "[J]. 历史研究, 2021(3): 45-62." in gbt
    chi = format_chicago(sample)
    assert "https://doi.org/10.1234/lsyj.2021.03.004" in chi
    bib = format_bibtex(sample)
    assert "@article{张三2021," in bib
    ris = format_ris(sample)
    assert "SP  - 45" in ris and "EP  - 62" in ris


def test_merge_and_rank_core_boost_and_dedup() -> None:
    a = _enrich_history_meta(
        {
            "title": "晚清条约口岸研究",
            "venue": "某地方普通学刊",
            "year": 2020,
            "doi": "10.1000/a",
            "source": "openalex",
        }
    )
    b = _enrich_history_meta(
        {
            "title": "晚清条约口岸研究",
            "venue": "近代史研究",
            "year": 2020,
            "doi": "10.1000/a",
            "source": "crossref",
        }
    )
    c = _enrich_history_meta(
        {
            "title": "近代史研究中的财政史视角",
            "venue": "历史研究",
            "year": 2023,
            "doi": "10.1000/c",
            "pages": "10-28",
            "source": "openalex",
        }
    )
    merged = merge_and_rank([[a, b], [c]], limit=10, prefer_history_core=True)
    assert len(merged) == 2
    assert merged[0]["venue"] == "历史研究"


def test_historiography_analysis() -> None:
    items = [
        _enrich_history_meta(
            {
                "title": "经典论文",
                "authors": ["王五"],
                "year": 2012,
                "venue": "中国史研究",
                "pages": "1-15",
                "cited_by_count": 88,
                "keywords": ["宗族", "明清"],
                "is_oa": False,
                "source": "openalex",
            }
        ),
        _enrich_history_meta(
            {
                "title": "前沿新探",
                "authors": ["赵六"],
                "year": 2025,
                "venue": "清史研究",
                "pages": "20-35",
                "cited_by_count": 3,
                "keywords": ["宗族", "白银"],
                "is_oa": True,
                "source": "doaj",
            }
        ),
    ]
    report = analyze_historiography_items(items, topic="宗族与地方社会", current_year=2026)
    assert report["total_analyzed"] == 2
    assert report["core_history_journal_hits"] == 2
    assert report["open_access_count"] == 1
    assert report["recent_frontier_papers"][0]["title"] == "前沿新探"
    assert report["highly_cited_foundations"][0]["title"] == "经典论文"


def test_mcp_tool_helpers() -> None:
    cnki_res = json.loads(build_cnki_browser_url("唐宋变革", period="宋辽夏金元"))
    assert "search.cnki.com.cn" in cnki_res["cnki_space_url"]
    assert "宋史研究论丛" in cnki_res["recommended_history_journals"]

    journals = json.loads(list_history_core_journals("zh"))
    assert len(journals["chinese_history_core_journals"]) >= 25


def test_local_bibliography_parsers_and_import() -> None:
    import tempfile

    refworks_sample = """RT Journal Article
T1 明清江南市镇与白银货币化再考察
A1 张三;李四
JF 历史研究
YR 2022
IS 4
OP 32-50
K1 明清;江南;白银

RT Dissertation/Thesis
T1 晚清地方财政转型研究
A1 王五
PB 北京大学
YR 2023
"""
    rw_items = parse_refworks(refworks_sample)
    assert len(rw_items) == 2
    assert rw_items[0]["is_history_core"] is True
    assert rw_items[1]["type"] == "thesis"

    ris_sample = """TY  - JOUR
TI  - Single Whip Reform in Late Ming China
AU  - Smith, John
JO  - Late Imperial China
PY  - 2021
VL  - 42
IS  - 1
SP  - 15
EP  - 48
DO  - 10.1353/late.2021.0001
ER  -
"""
    ris_items = parse_ris(ris_sample)
    assert len(ris_items) == 1
    assert ris_items[0]["is_history_core"] is True

    bib_sample = """@article{chen2020,
  title = {唐宋变革论的百年学术史},
  author = {陈某},
  journal = {中国史研究},
  year = {2020},
  number = {2},
  pages = {10--25}
}
"""
    bib_items = parse_bibtex(bib_sample)
    assert len(bib_items) == 1
    assert bib_items[0]["venue"] == "中国史研究"

    with tempfile.NamedTemporaryFile("w", suffix=".txt", encoding="utf-8", delete=False) as tf:
        tf.write(refworks_sample)
        tmp_path = tf.name
    try:
        res = json.loads(import_local_bibliography(tmp_path, citation_style="lishi_yanjiu"))
        assert res["detected_format"] == "refworks"
        assert res["returned_count"] == 2
        assert res["analysis"]["core_history_journal_hits"] == 1
        assert "《历史研究》2022年第4期" in res["formatted_citations"][0]
    finally:
        Path(tmp_path).unlink(missing_ok=True)


def test_aminer_skipped_without_key() -> None:
    import os

    old = os.environ.pop("AMINER_API_KEY", None)
    try:
        items, total, note = search_aminer("明清史")
        assert items == [] and total == 0
        assert "skipped" in note
    finally:
        if old is not None:
            os.environ["AMINER_API_KEY"] = old
