# 贡献指南（Contributing Guide）

欢迎历史学研究者、数字人文爱好者与开发者提交 Issue 和 Pull Request，共同完善中文历史学学术检索生态！

## 欢迎的贡献方向

- 补充中外史学核心期刊、专业集刊与国际汉学期刊词表（`history_taxonomy.py`）
- 完善断代史、专门史与中外文史学术语双语映射
- 优化《历史研究》、GB/T 7714-2015、Chicago、BibTeX / RIS 引文格式化规则
- 接入更多**官方开放、允许程序化调用**的学术元数据 API（如 OpenAIRE、BASE 等）

## 开源合规红线（请务必遵守）

为保护开源社区与维护者免受法律及平台协议风险，**以下类型的 PR 将被直接拒绝**：

1. 任何对知网（CNKI）、维普、万方等商业数据库**未公开接口的自动化抓取、无头浏览器爬虫或反爬对抗代码**；
2. 任何绕过验证码、付费墙或机构访问控制的脚本；
3. 伪造浏览器 `User-Agent` 访问开放学术 API 的修改；
4. 引入未经授权的第三方源码、受版权保护的全文语料库或与 MIT 不兼容的强传染性依赖。

## 本地开发与测试

```bash
cd mcp-servers/cn-history-academic-mcp
pip install -e ".[dev]"
pytest tests/test_core.py -v
```
