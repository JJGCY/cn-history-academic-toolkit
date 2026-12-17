"""Chinese & international history core journals, dynastic periods, and bilingual terminology."""

from __future__ import annotations

import re
from typing import Any

# Core Chinese historical journals and authoritative academic series (CSSCI / PKU Core / top university journals)
CHINESE_HISTORY_CORE_JOURNALS: list[dict[str, Any]] = [
    {"name": "历史研究", "tier": "top", "weight": 30, "scope": "中国史/世界史/史学理论", "aliases": ["Historical Research"]},
    {"name": "中国史研究", "tier": "core", "weight": 26, "scope": "中国古代史", "aliases": ["Journal of Chinese Historical Studies"]},
    {"name": "近代史研究", "tier": "core", "weight": 26, "scope": "中国近现代史", "aliases": ["Modern Chinese History Studies"]},
    {"name": "世界历史", "tier": "core", "weight": 25, "scope": "世界史/全球史", "aliases": ["World History"]},
    {"name": "史学理论研究", "tier": "core", "weight": 24, "scope": "史学理论与史学史", "aliases": ["Historiography Quarterly"]},
    {"name": "史学月刊", "tier": "core", "weight": 22, "scope": "通史/专门史", "aliases": ["Journal of Historical Science"]},
    {"name": "清史研究", "tier": "core", "weight": 24, "scope": "明清史/清史", "aliases": ["The Qing History Journal"]},
    {"name": "抗日战争研究", "tier": "core", "weight": 22, "scope": "抗战史/民国史", "aliases": ["Journal of Studies of China's Resistance War Against Japan"]},
    {"name": "中共党史研究", "tier": "core", "weight": 22, "scope": "中共党史/当代史", "aliases": ["CPC History Studies"]},
    {"name": "史林", "tier": "core", "weight": 20, "scope": "中国史/上海史/世界史", "aliases": ["Historical Review"]},
    {"name": "安徽史学", "tier": "core", "weight": 20, "scope": "中国史/徽学/近现代史", "aliases": ["Historical Research in Anhui"]},
    {"name": "中国经济史研究", "tier": "core", "weight": 24, "scope": "中国经济史", "aliases": ["Researches in Chinese Economic History"]},
    {"name": "中国农史", "tier": "core", "weight": 20, "scope": "农业史/经济史", "aliases": ["Agricultural History of China"]},
    {"name": "史学史研究", "tier": "core", "weight": 21, "scope": "史学史/文献学", "aliases": ["Journal of Historiography"]},
    {"name": "中国边疆史地研究", "tier": "core", "weight": 21, "scope": "边疆史/历史地理", "aliases": ["China's Borderland History and Geography Studies"]},
    {"name": "西域研究", "tier": "core", "weight": 20, "scope": "西域史/丝绸之路", "aliases": ["The Western Regions Studies"]},
    {"name": "民国档案", "tier": "core", "weight": 20, "scope": "民国史/档案史料", "aliases": ["Republican Archives"]},
    {"name": "历史档案", "tier": "core", "weight": 20, "scope": "明清档案/档案史", "aliases": ["Historical Archives"]},
    {"name": "华侨华人历史研究", "tier": "core", "weight": 19, "scope": "华侨华人史/中外关系", "aliases": ["Overseas Chinese History Studies"]},
    {"name": "中华文史论丛", "tier": "core", "weight": 22, "scope": "文史/古代史集刊", "aliases": ["Journal of Chinese Literature and History"]},
    {"name": "文史", "tier": "core", "weight": 22, "scope": "古典文献/古代史", "aliases": ["Literature and History"]},
    {"name": "唐研究", "tier": "series", "weight": 20, "scope": "隋唐五代史", "aliases": ["Journal of Tang Studies"]},
    {"name": "宋史研究论丛", "tier": "series", "weight": 19, "scope": "宋史", "aliases": ["Collected Papers on Song History"]},
    {"name": "明代研究", "tier": "series", "weight": 19, "scope": "明史", "aliases": ["Ming Studies (Taiwan)"]},
    {"name": "中国社会科学", "tier": "top", "weight": 28, "scope": "综合性人文社科顶刊", "aliases": ["Social Sciences in China"]},
    {"name": "文史哲", "tier": "core", "weight": 22, "scope": "人文综合/史学", "aliases": ["Journal of Literature, History and Philosophy"]},
    {"name": "学术研究", "tier": "core", "weight": 18, "scope": "人文社科综合", "aliases": ["Academic Research"]},
    {"name": "社会科学战线", "tier": "core", "weight": 18, "scope": "人文社科综合", "aliases": ["Social Science Front"]},
    {"name": "清华大学学报(哲学社会科学版)", "tier": "core", "weight": 20, "scope": "综合社科/清华史学", "aliases": ["清华大学学报（哲学社会科学版）"]},
    {"name": "北京大学学报(哲学社会科学版)", "tier": "core", "weight": 20, "scope": "综合社科/北大史学", "aliases": ["北京大学学报（哲学社会科学版）"]},
    {"name": "复旦学报(社会科学版)", "tier": "core", "weight": 20, "scope": "综合社科/复旦史学", "aliases": ["复旦学报（社会科学版）"]},
    {"name": "南京大学学报(哲学·人文科学·社会科学)", "tier": "core", "weight": 20, "scope": "综合社科/南大史学", "aliases": ["南京大学学报（哲学·人文科学·社会科学）"]},
]

# International sinology, East Asian history, and flagship world history journals
INTERNATIONAL_HISTORY_JOURNALS: list[dict[str, Any]] = [
    {"name": "Late Imperial China", "tier": "core", "weight": 24, "scope": "明清史/晚清史", "aliases": []},
    {"name": "Modern China", "tier": "core", "weight": 24, "scope": "近现代中国史", "aliases": []},
    {"name": "The Journal of Asian Studies", "tier": "top", "weight": 26, "scope": "亚洲研究/中国史", "aliases": ["Journal of Asian Studies"]},
    {"name": "T'oung Pao", "tier": "top", "weight": 26, "scope": "国际汉学/古代史", "aliases": ["Toung Pao", "通报"]},
    {"name": "Harvard Journal of Asiatic Studies", "tier": "top", "weight": 26, "scope": "东亚汉学", "aliases": ["HJAS"]},
    {"name": "The China Quarterly", "tier": "top", "weight": 25, "scope": "现当代中国研究", "aliases": ["China Quarterly"]},
    {"name": "Twentieth-Century China", "tier": "core", "weight": 22, "scope": "二十世纪中国史", "aliases": []},
    {"name": "Early China", "tier": "core", "weight": 23, "scope": "先秦秦汉史", "aliases": []},
    {"name": "Tang Studies", "tier": "core", "weight": 22, "scope": "隋唐史", "aliases": []},
    {"name": "Journal of Song-Yuan Studies", "tier": "core", "weight": 22, "scope": "宋辽夏金元史", "aliases": []},
    {"name": "Ming Studies", "tier": "core", "weight": 22, "scope": "明史", "aliases": []},
    {"name": "Journal of the Economic and Social History of the Orient", "tier": "core", "weight": 22, "scope": "社会经济史", "aliases": ["JESHO"]},
    {"name": "The American Historical Review", "tier": "top", "weight": 26, "scope": "世界史/史学方法", "aliases": ["American Historical Review"]},
    {"name": "Past & Present", "tier": "top", "weight": 26, "scope": "社会史/全球史", "aliases": ["Past and Present"]},
    {"name": "Journal of World History", "tier": "core", "weight": 22, "scope": "世界史/跨国史", "aliases": []},
    {"name": "Journal of Chinese History", "tier": "core", "weight": 24, "scope": "中国通史/英文权威", "aliases": ["中研院/剑桥中国史刊"]},
]

# Dynastic and thematic taxonomy for query expansion & discipline context
HISTORY_PERIODS: dict[str, dict[str, Any]] = {
    "先秦秦汉": {
        "en_terms": ["Pre-Qin", "Qin-Han", "Early China", "Warring States", "Han dynasty"],
        "cn_hints": ["先秦", "商周", "春秋战国", "秦汉", "简帛", "出土文献"],
        "journals": ["中国史研究", "历史研究", "中华文史论丛", "Early China"],
    },
    "魏晋南北朝": {
        "en_terms": ["Wei-Jin", "Six Dynasties", "Northern and Southern Dynasties", "Medieval China"],
        "cn_hints": ["魏晋南北朝", "六朝", "门阀士族", "北朝", "民族融合"],
        "journals": ["中国史研究", "历史研究", "史林", "文史"],
    },
    "隋唐五代": {
        "en_terms": ["Sui-Tang", "Tang dynasty", "Tang-Song transition", "Dunhuang"],
        "cn_hints": ["隋唐", "唐代", "敦煌吐鲁番", "安史之乱", "科举", "两税法"],
        "journals": ["中国史研究", "历史研究", "唐研究", "西域研究", "Tang Studies"],
    },
    "宋辽夏金元": {
        "en_terms": ["Song dynasty", "Song-Yuan", "Liao", "Jin", "Yuan dynasty", "Tang-Song transition"],
        "cn_hints": ["宋史", "辽金元", "唐宋变革", "理学", "江南", "城市商业"],
        "journals": ["中国史研究", "历史研究", "宋史研究论丛", "Journal of Song-Yuan Studies"],
    },
    "明清史": {
        "en_terms": ["Ming-Qing", "Ming dynasty", "Qing dynasty", "Late Imperial China", "New Qing History"],
        "cn_hints": ["明清", "明代", "清代", "一条鞭法", "摊丁入地", "白银", "宗族", "地方社会"],
        "journals": ["清史研究", "中国史研究", "历史研究", "明代研究", "历史档案", "Late Imperial China"],
    },
    "晚清民国史": {
        "en_terms": ["Late Qing", "Republican China", "Modern China", "Twentieth-Century China", "Treaty Ports"],
        "cn_hints": ["晚清", "民国", "洋务运动", "戊戌变法", "辛亥革命", "五四运动", "抗日战争"],
        "journals": ["近代史研究", "抗日战争研究", "民国档案", "历史研究", "Modern China", "Twentieth-Century China"],
    },
    "中共党史与当代史": {
        "en_terms": ["Chinese Communist Party", "PRC history", "Mao era", "Reform and Opening"],
        "cn_hints": ["中共党史", "中华人民共和国史", "土地改革", "社会主义改造", "改革开放"],
        "journals": ["中共党史研究", "近代史研究", "历史研究", "The China Quarterly"],
    },
    "社会经济史": {
        "en_terms": ["Chinese economic history", "social history", "taxation", "merchant", "agrarian"],
        "cn_hints": ["社会经济史", "赋役制度", "白银货币化", "徽商", "晋商", "市镇经济", "地权"],
        "journals": ["中国经济史研究", "中国农史", "安徽史学", "历史研究", "Journal of the Economic and Social History of the Orient"],
    },
    "思想文化史": {
        "en_terms": ["Chinese intellectual history", "cultural history", "Neo-Confucianism", "literati"],
        "cn_hints": ["思想史", "文化史", "儒学", "士大夫", "西学东渐", "概念史"],
        "journals": ["历史研究", "文史哲", "史学理论研究", "中华文史论丛", "Harvard Journal of Asiatic Studies"],
    },
    "中外关系与全球史": {
        "en_terms": ["Sino-foreign relations", "Silk Road", "tribute system", "global history", "maritime"],
        "cn_hints": ["中外关系", "丝绸之路", "朝贡体系", "海洋史", "冷战史", "全球史"],
        "journals": ["世界历史", "历史研究", "西域研究", "华侨华人历史研究", "Journal of World History", "T'oung Pao"],
    },
    "历史地理与边疆民族史": {
        "en_terms": ["historical geography", "Chinese frontier", "borderlands", "CHGIS"],
        "cn_hints": ["历史地理", "边疆史地", "政区沿革", "水利史", "民族史"],
        "journals": ["中国边疆史地研究", "历史研究", "西域研究", "清史研究"],
    },
    "史学理论与数字人文": {
        "en_terms": ["historiography", "historical methodology", "digital humanities", "CBDB"],
        "cn_hints": ["史学理论", "史学史", "数字人文", "口述史", "年鉴学派", "新史学"],
        "journals": ["史学理论研究", "史学史研究", "历史研究", "史学月刊"],
    },
}

# Bilingual historical term mapping for cross-database query expansion
BILINGUAL_HISTORY_TERMS: list[tuple[str, list[str]]] = [
    ("一条鞭法", ["Single Whip Reform", "Single Whip tax"]),
    ("摊丁入地", ["Ding-in-land", "tax-for-corvee"]),
    ("两税法", ["Two-Tax System", "Liangshuifa"]),
    ("科举", ["imperial examination", "civil service examination"]),
    ("士大夫", ["literati", "scholar-officials", "gentry"]),
    ("宗族", ["lineage", "clan"]),
    ("江南", ["Jiangnan", "Lower Yangzi"]),
    ("白银", ["silver", "silver monetization"]),
    ("洋务运动", ["Self-Strengthening Movement"]),
    ("戊戌变法", ["Hundred Days' Reform", "1898 Reform"]),
    ("辛亥革命", ["1911 Revolution", "Xinhai Revolution"]),
    ("五四运动", ["May Fourth Movement"]),
    ("新文化运动", ["New Culture Movement"]),
    ("太平天国", ["Taiping Rebellion"]),
    ("义和团", ["Boxer Uprising", "Boxer Rebellion"]),
    ("朝贡体系", ["tribute system", "tributary system"]),
    ("丝绸之路", ["Silk Road"]),
    ("唐宋变革", ["Tang-Song transition", "Naito hypothesis"]),
    ("新清史", ["New Qing History"]),
    ("西学东渐", ["Western learning in China"]),
    ("实学", ["practical learning", "statecraft"]),
    ("经世", ["statecraft", "jingshi"]),
    ("商会", ["chamber of commerce"]),
    ("租界", ["foreign concessions", "treaty ports"]),
    ("抗日战争", ["Second Sino-Japanese War", "War of Resistance Against Japan"]),
    ("土地改革", ["land reform"]),
    ("数字人文", ["digital humanities"]),
    ("社会经济史", ["socioeconomic history", "economic history"]),
    ("历史地理", ["historical geography"]),
    ("史学史", ["historiography"]),
    ("徽商", ["Huizhou merchants"]),
    ("晋商", ["Shanxi merchants"]),
    ("明清", ["Ming-Qing", "Late Imperial China"]),
    ("晚清", ["Late Qing"]),
    ("民国", ["Republican China"]),
]


def _norm_venue(name: str) -> str:
    return re.sub(r"[\s\(\)（）·•\-_:：,，]+", "", (name or "").lower())


_JOURNAL_LOOKUP: dict[str, dict[str, Any]] = {}
for _bucket, _lang in ((CHINESE_HISTORY_CORE_JOURNALS, "zh"), (INTERNATIONAL_HISTORY_JOURNALS, "en")):
    for _j in _bucket:
        entry = {**_j, "lang": _lang}
        _JOURNAL_LOOKUP[_norm_venue(_j["name"])] = entry
        for _alias in _j.get("aliases") or []:
            _JOURNAL_LOOKUP[_norm_venue(_alias)] = entry


def match_history_journal(venue: str) -> dict[str, Any] | None:
    """Match a venue string against built-in Chinese & international history core journals."""
    nv = _norm_venue(venue)
    if not nv:
        return None
    if nv in _JOURNAL_LOOKUP:
        return _JOURNAL_LOOKUP[nv]
    for key, info in _JOURNAL_LOOKUP.items():
        if len(key) >= 3 and key in nv:
            return info
    return None


def expand_bilingual_query(query: str, period: str | None = None) -> dict[str, Any]:
    """Produce bilingual history expansion hints without mutating the user's primary Chinese query."""
    q = (query or "").strip()
    matched_en: list[str] = []
    matched_cn: list[str] = []

    for cn_term, en_list in BILINGUAL_HISTORY_TERMS:
        if cn_term in q:
            matched_en.extend(en_list)
        else:
            for en_t in en_list:
                if en_t.lower() in q.lower():
                    matched_cn.append(cn_term)

    period_info = HISTORY_PERIODS.get(period or "", {})
    if period_info:
        for t in period_info.get("en_terms") or []:
            if t not in matched_en:
                matched_en.append(t)

    # Deduplicate while preserving order
    en_unique = list(dict.fromkeys(matched_en))
    cn_unique = list(dict.fromkeys(matched_cn))

    # Build a compact English query for international databases if the original query is pure Chinese
    has_cjk = bool(re.search(r"[\u4e00-\u9fff]", q))
    en_query = ""
    if en_unique:
        en_query = " ".join(en_unique[:3])
        if "china" not in en_query.lower() and "chinese" not in en_query.lower():
            en_query = f"Chinese history {en_query}"
    elif has_cjk and period_info:
        en_query = " ".join((period_info.get("en_terms") or [])[:2])

    return {
        "original_query": q,
        "period": period or "",
        "matched_en_terms": en_unique,
        "matched_cn_terms": cn_unique,
        "suggested_en_query": en_query.strip(),
        "recommended_journals": period_info.get("journals") or [],
    }
