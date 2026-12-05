@echo off
cd /d "%~dp0"
set /p FEED=Feed file name (for example ledger_market_feed_2026-12-05.json): 
node build_market_page.mjs %FEED%
echo.
pause
