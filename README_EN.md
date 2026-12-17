# Chinese History Academic Search & Historiography Toolkit (`cn-history-academic-toolkit`)

[中文文档](README.md) | [AI Auto Deploy Guide](AI_AUTO_DEPLOY.md) | [Attribution & Compliance Notice](NOTICE.md) | [Contributing](CONTRIBUTING.md)

> **Personal Study & Intellectual Property Respect Statement**:
> - I am simply a history student who put this toolkit together to assist my own daily literature search, historiography notes, and citation formatting, with **no commercial intent whatsoever**.
> - This project fully respects the intellectual property and copyrights of all open-source repository authors, plugin creators, scholarly databases, and publishers. Please visit and star the original open-source projects credited in [NOTICE.md](NOTICE.md).
> - If anything in this repository is inappropriate, inaccurate, or raises concerns from any copyright holder, original author, or platform, **please open an Issue or contact me anytime—I will promptly revise or take it down immediately**.

> **Scope (v1):** Focused on **modern and contemporary academic scholarship in Chinese History, World History, and International Sinology**.  
> **Strict Open-Source & API Compliance:** Automated queries use **official public scholarly APIs only** (OpenAlex, CrossRef, Semantic Scholar, DOAJ, plus optional user-supplied AMiner API key) with honest `User-Agent` identification, optional Polite Pool `mailto` support, and HTTP 429 backoff. For CNKI, no undocumented endpoints or automated scrapers are included—only compliant search URL builders and local user-exported bibliography parsing. *(Full-text classical Chinese corpus retrieval is planned as a separate v2 release.)*

## Key Capabilities

- **Multi-Source Open Academic Search (`search_history_papers`)**: Aggregates OpenAlex, CrossRef, Semantic Scholar, DOAJ, and optional official AMiner API (`AMINER_API_KEY`) with DOI/title deduplication and optional History discipline filtering.
- **Human-in-the-Loop Browser Workflow & Local Bibliography Import (`build_cnki_browser_url` + `import_local_bibliography`)**: Zero automated scraping or credential storage. When paired with a visible interactive browser agent, the AI can open search URLs while **100% of login, institutional auth, and captcha steps remain strictly manual**. User-exported CNKI RefWorks (`.txt`), RIS (`.ris`), and BibTeX (`.bib`) files (including dissertations/theses) are parsed locally into core-journal ranking, historiography synthesis, and formatted citations.
- **Historical Discipline Intelligence**:
  - Built-in registry of **30+ core Chinese history journals** (*Lishi Yanjiu*, *Zhongguoshi Yanjiu*, *Jindaishi Yanjiu*, *Qing History Journal*, etc.) and **16 international Sinology/history journals** (*Late Imperial China*, *Modern China*, *JAS*, *T'oung Pao*, *HJAS*, *Past & Present*, etc.).
  - **12 historical periods & sub-disciplines** with **bilingual term expansion** (e.g., 一条鞭法 → *Single Whip Reform*, 唐宋变革 → *Tang-Song transition*).
- **Four Academic Citation Formats + Zotero Export (`export_citations`)**: *Lishi Yanjiu* (《历史研究》) footnotes, `GB/T 7714-2015`, `Chicago (Notes & Bibliography)`, `BibTeX`, and `RIS`.
- **Verifiable Historiography Synthesis (`analyze_historiography`)**: Publication timelines, core-journal coverage, foundational vs. recent frontier works, and metadata verification audit tags.
- **Cross-Client Ready**: Packaged for Antigravity, Claude Code / Desktop, OpenAI Codex, Cursor, and WorkBuddy.

## Quick Run

```bash
cd mcp-servers/cn-history-academic-mcp
uv run --with mcp>=1.2.0 python scripts/server.py
```

Set `ACADEMIC_CONTACT_EMAIL` in your MCP environment variables to opt into the OpenAlex & CrossRef Polite Pool.

## Acknowledgments & Compliance

All code in this repository is independently authored under the MIT License (no third-party source code is bundled). Workflow and architecture design were inspired by `openags/paper-search-mcp`, `cookjohn/cnki-skills`, and `xxxxchaos/cnki-mcp-server`. See [NOTICE.md](NOTICE.md) and [CONTRIBUTING.md](CONTRIBUTING.md) for full details.
