# 开源致谢、版权边界与合规声明（NOTICE）

> **作者自白与下架联系声明**：  
> 本人是一名普通的历史学学生，因个人日常文献检索与论文引文整理需要而制作并整理本工具，纯属学习交流与个人自用分享，**不用于任何商业用途**。本人充分尊重所有开源仓库作者、插件开发者、学术平台及期刊出版机构的知识产权与合法权益。如本仓库存在任何版权、署名、协议或使用方式上的不妥之处，**敬请随时通过 GitHub Issue 或私信联系，本人看到后将第一时间修正或立即下架**。

## 一、本仓库源码版权边界

- 本仓库（`cn-history-academic-toolkit`）中的全部 Python 代码、Skill 工作流、配置模板与脚本均为**独立重构与原创编写**，采用根目录 [`LICENSE`](LICENSE)（MIT License）开源。
- **本仓库未复制、未捆绑任何第三方开源项目的源代码文件**，也不包含任何 GPL / AGPL 传染性依赖。

---

## 二、设计灵感致谢（Inspired By — 强烈推荐前往原仓库 Star）

在规划本项目的 MCP 工具分层、史学检索工作流与引文管理体验时，我们受到以下优秀开源项目的启发（仅借鉴公开设计理念，未复用其源码）：

| 开源项目 | 仓库链接 | 开源协议 | 启发点 |
|---|---|---|---|
| **paper-search-mcp** | <https://github.com/openags/paper-search-mcp> | MIT | “免费开放学术源优先 + 标准化元数据输出 + 分层连接器”的多源检索架构 |
| **cnki-skills** | <https://github.com/cookjohn/cnki-skills> | MIT | 面向 AI Agent 的多步骤学术研究 Skill 工作流与 Zotero 引文导出思路 |
| **cnki-mcp-server** | <https://github.com/xxxxchaos/cnki-mcp-server> | MIT | 多格式史学/学术引文输出与中文文献元数据组织思路 |

---

## 三、官方开放学术 API 与社区礼仪声明

本工具仅通过以下**官方公开学术数据接口**执行自动检索，并严格遵守各平台的 API 礼仪与服务条款：

1. **OpenAlex** (`https://api.openalex.org`) — CC0 开放学术元数据；支持通过 `ACADEMIC_CONTACT_EMAIL` 自动附带 `mailto` 加入 Polite Pool。
2. **CrossRef** (`https://api.crossref.org`) — 公开 REST API；使用诚实客户端 `User-Agent` 并支持 Polite Pool `mailto`。
3. **DOAJ** (`https://doaj.org/api`) — 开放获取期刊论文官方检索 API。
4. **Semantic Scholar Academic Graph API** (`https://api.semanticscholar.org`) — 官方公开学术图谱 API（支持可选 `SEMANTIC_SCHOLAR_API_KEY`，内置 `429` 限流退避）。
5. **AMiner 开放平台 API（可选）** (`https://datacenter.aminer.cn/gateway/open_platform`) — 仅当用户主动填入个人申请的官方 `AMINER_API_KEY` 环境变量时启用，用于增强中文期刊论文检索。
6. **中国知网（CNKI）合规边界**：本仓库**不包含任何知网未公开接口请求、无头爬虫、凭据存储或自动化抓取脚本**；仅提供纯链接构造工具（`build_cnki_browser_url`）、遵循“人类在环（登录与验证码 100% 人工完成、严禁批量抓取）”的交互式浏览工作流指引（`SKILL.md`），以及对用户自行从知网合法导出的本地题录文件（RefWorks / RIS / BibTeX）的离线解析工具（`import_local_bibliography`）。

---

## 四、学术诚信声明

1. `metadata_verified` 仅代表书目元数据（篇名、作者、刊名、年份、DOI 等）来源于官方公开索引库；正式论文写作中的引文核对与页码标注须以原始论文全文为准。
2. 严禁利用本工具编造未返回的卷期、页码、档号或正文论点。
