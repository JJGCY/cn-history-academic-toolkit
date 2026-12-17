# `cn-history-academic-mcp`

面向中国史、世界史与国际汉学学术论文检索的独立 MCP Server（Python）。

## 核心能力

- 仅调用**官方开放学术 API**：OpenAlex、CrossRef、Semantic Scholar、DOAJ（遵守 Polite Pool `User-Agent` / `mailto` 礼仪与 `429` 限流退避）。
- 内置 30+ 中文史学核心期刊与 16 种国际汉学期刊识别、12 大断代/专门史分类与中英文史学术语双语扩展。
- 输出《历史研究》注释体例、`GB/T 7714-2015`、`Chicago`、`BibTeX` 与 `RIS` 引文格式。
- 提供合规的知网检索链接构造工具（`build_cnki_browser_url`），供用户在浏览器中人工访问核对，不执行任何未授权爬虫。

## 本地运行

```bash
pip install -e .
python -m cn_history_mcp.server
```

或使用 `uv`：

```bash
uv run --with mcp>=1.2.0 python scripts/server.py
```

## 推荐环境变量（Polite Pool 与可选官方增强）

- `ACADEMIC_CONTACT_EMAIL`：用于 OpenAlex / CrossRef 的 Polite Pool 联系邮箱，可获得更稳定的公开限额。
- `AMINER_API_KEY`（可选）：填入你自行在 AMiner 开放平台申请的官方 Key，可显著增强中文期刊论文召回。
- `SEMANTIC_SCHOLAR_API_KEY`（可选）：如申请了 Semantic Scholar API Key，可填入以提升配额。
