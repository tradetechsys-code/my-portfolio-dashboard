@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo セットアップ中...
uv sync >nul 2>&1

echo 起動中... ブラウザが自動で開きます
uv run streamlit run main.py --browser.gatherUsageStats false
pause
