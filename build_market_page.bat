@echo off
cd /d "%~dp0"
set /p FEED=Feed file name (for example ledger_market_feed_2026-12-05.json): 
set /p SBKEY=Supabase service key (press Enter to skip the database write): 
if not "%SBKEY%"=="" (
  set SUPABASE_URL=https://fxiwvlnjbccmqjcnjvlh.supabase.co
  set SUPABASE_SERVICE_KEY=%SBKEY%
)
node build_market_page.mjs %FEED%
set SBKEY=
set SUPABASE_SERVICE_KEY=
echo.
pause
