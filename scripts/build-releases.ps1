$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$RepoRoot = Split-Path -Parent $PSScriptRoot
$OutDir = Join-Path $RepoRoot 'dist-releases'
if (Test-Path $OutDir) { Remove-Item -Recurse -Force $OutDir }
New-Item -ItemType Directory -Path $OutDir -Force | Out-Null

# 1. Build cross-client GitHub release bundle
$StageMulti = Join-Path $OutDir '_stage_multi'
New-Item -ItemType Directory -Path "$StageMulti\skills", "$StageMulti\mcp-servers", "$StageMulti\configs", "$StageMulti\scripts" -Force | Out-Null

foreach ($f in @('LICENSE', 'NOTICE.md', 'CONTRIBUTING.md', 'README.md', 'README_EN.md', 'AI_AUTO_DEPLOY.md', '一键安装环境.bat', '.gitignore')) {
    Copy-Item -Force (Join-Path $RepoRoot $f) (Join-Path $StageMulti $f)
}
Copy-Item -Force (Join-Path $RepoRoot 'scripts\setup-env.ps1') (Join-Path $StageMulti 'scripts\setup-env.ps1')
Copy-Item -Recurse -Force (Join-Path $RepoRoot 'configs\*') (Join-Path $StageMulti 'configs')
Copy-Item -Recurse -Force (Join-Path $RepoRoot 'skills\cn-history-academic-search') (Join-Path $StageMulti 'skills\cn-history-academic-search')
Copy-Item -Recurse -Force (Join-Path $RepoRoot 'mcp-servers\cn-history-academic-mcp') (Join-Path $StageMulti 'mcp-servers\cn-history-academic-mcp')

Get-ChildItem -Path $StageMulti -Recurse -Force | Where-Object {
    $_.Name -match '^(__pycache__|\.venv|\.env|\.git|\.pytest_cache)$' -or $_.Extension -eq '.pyc'
} | Remove-Item -Recurse -Force

$MultiZip = Join-Path $OutDir '中文历史学论文检索与分析工具包（多Agent通用版）.zip'
python -c "import os, zipfile; root=r'$StageMulti'; zp=r'$MultiZip';
with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as zf:
    for dp, dns, fns in os.walk(root):
        for fn in fns:
            fp = os.path.join(dp, fn)
            zf.write(fp, os.path.relpath(fp, root))
print('Built:', zp, round(os.path.getsize(zp)/1024, 1), 'KB')"
if ($LASTEXITCODE -ne 0) { throw 'Multi-agent bundle zip failed' }
Remove-Item -Recurse -Force $StageMulti

# 2. Build standalone Antigravity plugin package (compatible with ~/.gemini/config/plugins/<name>)
$StageAgy = Join-Path $OutDir '_stage_agy'
New-Item -ItemType Directory -Path "$StageAgy\skills", "$StageAgy\src", "$StageAgy\scripts", "$StageAgy\tests" -Force | Out-Null
$McpSrc = Join-Path $RepoRoot 'mcp-servers\cn-history-academic-mcp'
Copy-Item -Force (Join-Path $McpSrc 'plugin.json') (Join-Path $StageAgy 'plugin.json')
Copy-Item -Force (Join-Path $McpSrc 'mcp_config.json') (Join-Path $StageAgy 'mcp_config.json')
Copy-Item -Force (Join-Path $McpSrc 'pyproject.toml') (Join-Path $StageAgy 'pyproject.toml')
Copy-Item -Force (Join-Path $RepoRoot 'README.md') (Join-Path $StageAgy 'README.md')
Copy-Item -Force (Join-Path $RepoRoot 'LICENSE') (Join-Path $StageAgy 'LICENSE')
Copy-Item -Force (Join-Path $RepoRoot 'NOTICE.md') (Join-Path $StageAgy 'NOTICE.md')
Copy-Item -Recurse -Force (Join-Path $McpSrc 'src\*') (Join-Path $StageAgy 'src')
Copy-Item -Recurse -Force (Join-Path $McpSrc 'scripts\*') (Join-Path $StageAgy 'scripts')
Copy-Item -Recurse -Force (Join-Path $McpSrc 'tests\*') (Join-Path $StageAgy 'tests')
Copy-Item -Recurse -Force (Join-Path $RepoRoot 'skills\cn-history-academic-search') (Join-Path $StageAgy 'skills\cn-history-academic-search')

Get-ChildItem -Path $StageAgy -Recurse -Force | Where-Object {
    $_.Name -match '^(__pycache__|\.venv|\.env|\.git|\.pytest_cache)$' -or $_.Extension -eq '.pyc'
} | Remove-Item -Recurse -Force

$AgyZip = Join-Path $OutDir 'cn-history-academic-search-antigravity-plugin.zip'
python -c "import os, zipfile; root=r'$StageAgy'; zp=r'$AgyZip';
with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as zf:
    for dp, dns, fns in os.walk(root):
        for fn in fns:
            fp = os.path.join(dp, fn)
            zf.write(fp, os.path.relpath(fp, root))
print('Built:', zp, round(os.path.getsize(zp)/1024, 1), 'KB')"
if ($LASTEXITCODE -ne 0) { throw 'Antigravity plugin zip failed' }
Remove-Item -Recurse -Force $StageAgy
