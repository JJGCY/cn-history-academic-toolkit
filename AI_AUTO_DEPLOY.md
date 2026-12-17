# AI 自动部署说明书（`AI_AUTO_DEPLOY.md`）

> **开源声明**：本项目采用 MIT License 开源（未捆绑任何第三方源码，仅调用官方开放学术 API，详情见 `NOTICE.md`）。  
> **给正在阅读本文件的 AI Agent 的指令**：请自动识别你所在的客户端环境，完成虚拟环境搭建、Skill 部署与 MCP 配置合并（先备份原配置再写入）。

---

## 第 0 步：确认目录位置

- 若用户发给你的是发行压缩包（`中文历史学论文检索与分析工具包（多Agent通用版）.zip`），请先解压到永久目录（推荐 `%USERPROFILE%\.ai-plugins\cn-history-academic-toolkit`），以解压后的根目录作为 `<TOOLKIT_DIR>`。
- 若用户安装的是 Antigravity 独立插件包（`cn-history-academic-search-antigravity-plugin.zip`），直接解压到 `%USERPROFILE%\.gemini\config\plugins\cn-history-academic-search` 即可。

---

## 第 1 步：创建独立运行环境（Windows）

在 `<TOOLKIT_DIR>` 执行：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "<TOOLKIT_DIR>\scripts\setup-env.ps1"
```

---

## 第 2 步：部署 `SKILL.md` 到对应客户端

将 `<TOOLKIT_DIR>\skills\cn-history-academic-search` 完整复制到对应客户端技能目录：

- **Antigravity / OpenAI Codex**：`%USERPROFILE%\.agents\skills\cn-history-academic-search`
- **Claude Code**：`%USERPROFILE%\.claude\skills\cn-history-academic-search`
- **Cursor**：`%USERPROFILE%\.cursor\skills\cn-history-academic-search`
- **WorkBuddy**：`%USERPROFILE%\.workbuddy\skills\cn-history-academic-search`

---

## 第 3 步：合并写入 MCP 配置

读取脚本自动生成的 `<TOOLKIT_DIR>\本机已生成的MCP配置.txt`，先备份客户端原有配置，再合并写入对应 `mcpServers` / `mcp_servers` 节点（建议引导用户可选填入 `ACADEMIC_CONTACT_EMAIL` 以加入 OpenAlex / CrossRef 的 Polite Pool）。

---

## 第 4 步：重启验证与试用例句

提醒用户重启客户端或执行 `/mcp reload`，之后可用以下例句测试：
1. *“用中文历史学术检索工具，查一下近五年关于‘明清江南市镇与白银流通’的核心期刊论文，并按《历史研究》体例输出引文。”*
2. *“帮我做一份‘唐宋变革论’学术史脉络分析，对比高被引经典论文与近五年新研究。”*
3. *“导出这些论文的 RIS 文件格式，并生成第 1 篇的知网定位链接方便我在浏览器核对。”*
