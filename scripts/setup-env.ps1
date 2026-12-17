$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$BundleDir = Split-Path -Parent $PSScriptRoot
$McpDir = Join-Path $BundleDir 'mcp-servers\cn-history-academic-mcp'

Write-Host '==============================================================' -ForegroundColor Cyan
Write-Host '  中文历史学论文检索与分析整合工具包 - 一键环境安装' -ForegroundColor Cyan
Write-Host '  MIT License | 开源致谢与合规声明见 NOTICE.md' -ForegroundColor Cyan
Write-Host '==============================================================' -ForegroundColor Cyan
Write-Host ''
Write-Host ('当前工具包目录: ' + $BundleDir)

# 1. 检测 Python 3.10+
$PyCmd = $null
if (Get-Command python -ErrorAction SilentlyContinue) {
    $verOut = & python -c 'import sys; print(f"{sys.version_info[0]}.{sys.version_info[1]}")' 2>$null
    if ($LASTEXITCODE -eq 0 -and $verOut) {
        $parts = $verOut.Trim().Split('.')
        if ([int]$parts[0] -gt 3 -or ([int]$parts[0] -eq 3 -and [int]$parts[1] -ge 10)) { $PyCmd = 'python' }
    }
}
if (-not $PyCmd -and (Get-Command py -ErrorAction SilentlyContinue)) {
    $verOut = & py -3 -c 'import sys; print(f"{sys.version_info[0]}.{sys.version_info[1]}")' 2>$null
    if ($LASTEXITCODE -eq 0 -and $verOut) {
        $parts = $verOut.Trim().Split('.')
        if ([int]$parts[0] -gt 3 -or ([int]$parts[0] -eq 3 -and [int]$parts[1] -ge 10)) { $PyCmd = 'py -3' }
    }
}
if (-not $PyCmd) {
    Write-Host '[错误] 未检测到 Python 3.10 或更高版本。请先安装 Python 3.10+ 后再重试。' -ForegroundColor Red
    exit 1
}
Write-Host ('[OK] 检测到可用 Python: ' + $PyCmd) -ForegroundColor Green

# 2. 创建虚拟环境并安装 cn-history-academic-mcp
$UvCmd = Get-Command uv -ErrorAction SilentlyContinue
Write-Host ''
Write-Host '[步骤 1/3] 正在搭建 cn-history-academic-mcp 独立运行环境...' -ForegroundColor Cyan
Push-Location $McpDir
try {
    if ($UvCmd) {
        & uv venv .venv --allow-existing
        & uv pip install --python .venv\Scripts\python.exe -e .
    } else {
        if (-not (Test-Path '.venv')) {
            if ($PyCmd -eq 'py -3') { & py -3 -m venv .venv } else { & python -m venv .venv }
        }
        $VenvPy = Join-Path $McpDir '.venv\Scripts\python.exe'
        & $VenvPy -m pip install --upgrade pip
        & $VenvPy -m pip install -e .
    }
} finally {
    Pop-Location
}

# 3. 运行离线自检
Write-Host ''
Write-Host '[步骤 2/3] 正在运行基础导入与自检...' -ForegroundColor Cyan
$VenvPyFinal = Join-Path $McpDir '.venv\Scripts\python.exe'
$SrcPath = Join-Path $McpDir 'src'
$env:PYTHONPATH = $SrcPath
& $VenvPyFinal -c "import cn_history_mcp.server as s; print('Loaded MCP server:', s.mcp.name)"
if ($LASTEXITCODE -ne 0) {
    Write-Host '[错误] MCP 服务加载校验失败。' -ForegroundColor Red
    exit 1
}

# 4. 生成本机可用的 MCP 配置片段
Write-Host ''
Write-Host '[步骤 3/3] 正在生成本机 MCP 配置示例...' -ForegroundColor Cyan
$OutTxt = Join-Path $BundleDir '本机已生成的MCP配置.txt'
$JsonTpl = Get-Content -Raw -Encoding UTF8 (Join-Path $BundleDir 'configs\mcp.lite.json.template')
$TomlTpl = Get-Content -Raw -Encoding UTF8 (Join-Path $BundleDir 'configs\codex.lite.toml.template')

$EscapedRoot = $BundleDir.Replace('\', '\\')
$JsonOut = $JsonTpl.Replace('<替换为你本机项目路径>', $EscapedRoot)
$TomlOut = $TomlTpl.Replace('<替换为你本机项目路径>', $EscapedRoot)

$Combined = @"
================ JSON 客户端配置 (Antigravity / Claude / Cursor / WorkBuddy) ================
$JsonOut

================ OpenAI Codex TOML 配置 (%USERPROFILE%\.codex\config.toml) ================
$TomlOut
"@
Set-Content -Path $OutTxt -Value $Combined -Encoding UTF8
Write-Host ('[OK] 已生成配置至: ' + $OutTxt) -ForegroundColor Green
Write-Host '[提示] 建议在配置中填入 ACADEMIC_CONTACT_EMAIL 以启用 OpenAlex / CrossRef 官方 Polite Pool。' -ForegroundColor Yellow
Write-Host '[完成] 请将 skills\cn-history-academic-search 复制到客户端技能目录并导入上述 MCP 配置。' -ForegroundColor Green
