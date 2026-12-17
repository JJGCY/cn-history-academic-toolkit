@echo off
chcp 65001 >nul
setlocal
echo 正在启动中文历史学学术检索工具包一键环境配置...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\setup-env.ps1"
if errorlevel 1 (
    echo.
    echo [失败] 环境配置过程中出现错误，请查看上方提示。
    pause
    exit /b 1
)
echo.
echo [完成] 请查看根目录生成的 本机已生成的MCP配置.txt，或让 AI 读取 AI_AUTO_DEPLOY.md 自动完成客户端导入。
pause
