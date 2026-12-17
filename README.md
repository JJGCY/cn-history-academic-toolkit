# 中文历史学论文检索与分析整合工具包 (`cn-history-academic-toolkit`)

[English README](README_EN.md) | [AI 自动部署指南](AI_AUTO_DEPLOY.md) | [开源致谢与合规声明](NOTICE.md) | [贡献指南](CONTRIBUTING.md)

> **个人学习自用与知识产权尊重声明（请先阅读）**：
> - 我只是一名普通的历史学学生，本工具最初是为了方便自己日常文献检索、学术史梳理与作业/论文引文整理而制作的轻量工具整合与重构尝试，**绝无任何商业目的**。
> - 本项目充分尊重所有相关开源仓库、插件作者、学术数据库及期刊出版方的知识产权与合法权益。本项目在架构与工作流设计上受到诸多优秀开源项目的启发（详见下方致谢与 [NOTICE.md](NOTICE.md)），**强烈建议大家优先前往各原仓库点亮 Star 支持原作者**。
> - 如本项目的任何内容、表述、致谢方式或接口调用存在不妥之处，或任何版权方/原作者/平台方有异议或意见，**请随时通过 GitHub Issue 或联系我，我将在第一时间修改或立刻下架处理，绝不推诿**。

> **定位说明（v1）**：本项目专注于 **中国史、世界史与国际汉学方向学术论文** 的检索、学术史脉络分析与多体例引文整合。  
> **严格开源合规**：所有自动检索均仅调用 **OpenAlex、CrossRef、Semantic Scholar、DOAJ**（及用户可选自备 Key 的 **AMiner**）官方开放学术 API（遵循 Polite Pool `User-Agent`/`mailto` 礼仪）；对于中国知网（CNKI），本工具**不包含任何未公开接口抓取或自动化爬虫**，仅提供合规的精准定位链接生成与本地导出题录解析。  
> *注：古代典籍全文检索将作为独立版本（v2）规划发布，当前仓库专注“现代学术论文与研究文献”。*

---

## ✨ 核心特性

1. **官方开放多源论文聚合 (`search_history_papers` / `search_papers`)**
   - 聚合 **OpenAlex、CrossRef、Semantic Scholar、DOAJ** 四大官方开放学术接口，免校园网即可检索中文学术文献与国际汉学/世界史英文权威论文；支持可选配置官方 **AMiner 开放平台 API**（`AMINER_API_KEY`）进一步增强中文期刊与学者论文覆盖度。
   - 遵循开源 API 礼仪：诚实标识客户端 `User-Agent`，支持通过 `ACADEMIC_CONTACT_EMAIL` 加入 OpenAlex / CrossRef **Polite Pool**，并内置 `HTTP 429` 退避保护。
2. **知网人类在环（Human-in-the-Loop）浏览器协同 + 本地题录闭环 (`build_cnki_browser_url` + `import_local_bibliography`)**
   - **合规交互式浏览器协同（`SKILL.md` 规范）**：本仓库代码不含任何爬虫；当搭配具备可见浏览器能力的 AI 客户端（如 Antigravity 内置浏览器、Chrome DevTools MCP）使用时，AI 可打开可见浏览器辅助导航，**登录/校园网认证/验证码 100% 由用户本人在浏览器中手动完成**（AI 绝不索要/存储账号密码，严禁绕过验证码或批量爬取）。
   - **本地题录深度整合**：支持直接解析用户在知网、Zotero、EndNote 或 NoteExpress 中合法导出的 **CNKI RefWorks (`.txt`)、RIS (`.ris`)、BibTeX (`.bib`)**（含中文硕博学位论文识别），一键完成去重、史学核心刊标注、学术史分析与四体例引文排版。
3. **历史学学科深度定制 (`history_taxonomy.py`)**
   - **中外史学核心期刊矩阵**：内置 30+ 中文史学 CSSCI/北大核心/权威集刊（《历史研究》《中国史研究》《近代史研究》《世界历史》《清史研究》《抗日战争研究》《中共党史研究》《中国经济史研究》等）及 16 种国际汉学/史学权威期刊（*Late Imperial China*、*Modern China*、*Journal of Asian Studies*、*T'oung Pao*、*HJAS*、*Past & Present* 等），支持**核心期刊自动加权**与**仅看核心刊过滤**。
   - **12 大断代与专门史分类**：涵盖先秦秦汉、魏晋南北朝、隋唐五代、宋辽夏金元、明清史、晚清民国史、中共党史与当代史、社会经济史、思想文化史、中外关系与全球史、历史地理与边疆民族史、史学理论与数字人文。
   - **中英文史学术语双语映射**：检索中文概念（如“一条鞭法”“洋务运动”“唐宋变革”“士大夫”）时自动扩展英文汉学关键词，提升国际文献召回率。
4. **四大史学引文格式 + Zotero 导出 (`citations.py` / `export_citations`)**
   - 一键输出：**《历史研究》注释体例**、`GB/T 7714-2015`、`Chicago (Notes & Bibliography)`、`BibTeX` 与 `RIS`（可直接导入 Zotero / EndNote / NoteExpress）。
5. **学术史脉络分析与防幻觉核验 (`analyze_historiography`)**
   - 自动汇总年代分布、核心期刊命中率、高被引奠基文献 vs 近五年新锐研究、高频主题词聚类，并附带 `metadata_verified` / `partial_metadata` 核验审计标签。
6. **跨客户端通用（MCP + Skill 双形态）**
   - 同时支持 **Antigravity（独立插件包）**、**Claude Code / Desktop**、**OpenAI Codex**、**Cursor**、**WorkBuddy** 等主流 AI Agent 客户端。

---

## 🛠️ MCP 工具列表

| 工具名称 | 核心功能 |
|---|---|
| `search_history_papers` | 多源历史学论文检索（断代过滤、核心刊加权、双语扩展、可选 History 学科概念限定） |
| `search_papers` | 向后兼容的经典检索入口 |
| `get_paper_details` | 单篇论文完整详情与四体例引文 + RIS 输出 |
| `get_literature_catalog` | 生成专题目录、期刊目录，以及某篇核心论文的参考文献/施引文献网络 |
| `analyze_historiography` | 生成专题学术史脉络分析（经典奠基 vs 近五年新锐、刊物分布与核验审计） |
| `export_citations` | 批量将多篇文献格式化为《历史研究》/ GB/T 7714 / Chicago / BibTeX / RIS |
| `import_local_bibliography` | 解析知网/Zotero 合法导出的 RefWorks / RIS / BibTeX 本地题录并输出学术史分析与引文 |
| `build_cnki_browser_url` | 生成合规的知网检索定位链接及断代核心期刊建议（供浏览器人工核对） |
| `list_history_core_journals` | 查看内置中外史学核心期刊列表与断代专门史分类 |

---

## 🚀 快速开始

### 方式一：发给你的 AI 助手一键部署

把仓库或 Release 压缩包交给你的 AI 助手（Antigravity / Claude Code / Codex / Cursor / WorkBuddy），发送：

```text
请读取当前目录下的 AI_AUTO_DEPLOY.md，帮我自动完成环境安装、SKILL 部署和 MCP 配置。
```

### 方式二：Windows 一键脚本安装

1. 确保本机已安装 **Python 3.10+**（推荐同时安装 `uv`）。
2. 双击根目录 **`一键安装环境.bat`**（或在 PowerShell 运行 `scripts\setup-env.ps1`）。
3. 将 `skills\cn-history-academic-search` 复制到你的客户端技能目录，并把生成的 **`本机已生成的MCP配置.txt`** 填入客户端 MCP 配置（建议在环境变量中填入 `ACADEMIC_CONTACT_EMAIL` 以启用 OpenAlex / CrossRef Polite Pool）。

### 方式三：作为独立 Python / `uv` MCP 服务直接运行

```bash
cd mcp-servers/cn-history-academic-mcp
uv run --with mcp>=1.2.0 python scripts/server.py
```

---

## 📦 构建发布包

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\build-releases.ps1
```

会在 `dist-releases/` 生成：
- `中文历史学论文检索与分析工具包（多Agent通用版）.zip`
- `cn-history-academic-search-antigravity-plugin.zip`

---

## 🙏 开源致谢与合规说明

本项目（MIT License）为独立编写代码，**未捆绑第三方源码**；在工作流与多源架构设计上受到以下优秀开源项目的启发（强烈推荐前往原仓库点亮 Star）：
- [openags/paper-search-mcp](https://github.com/openags/paper-search-mcp)（MIT）
- [cookjohn/cnki-skills](https://github.com/cookjohn/cnki-skills)（MIT）
- [xxxxchaos/cnki-mcp-server](https://github.com/xxxxchaos/cnki-mcp-server)（MIT）

完整声明与合规边界见 [NOTICE.md](NOTICE.md) 与 [CONTRIBUTING.md](CONTRIBUTING.md)。
