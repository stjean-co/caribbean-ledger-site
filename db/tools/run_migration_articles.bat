@echo off
:ask
set SUPABASE_SERVICE_KEY=
set /p SUPABASE_SERVICE_KEY=Paste the service key and press Enter:
if "%SUPABASE_SERVICE_KEY%"=="" (
  echo No key received. Right-click to paste, then press Enter.
  goto ask
)
echo Key received.
set SUPABASE_URL=https://fxiwvlnjbccmqjcnjvlh.supabase.co
cd /d "C:\Users\fletc\OneDrive\Documents\GitHub\caribbean-ledger-site\db\tools"
node migrate_articles.mjs --src "C:\Users\fletc\OneDrive\Documents\GitHub\caribbean-ledger-site" --apply
echo.
if errorlevel 1 (echo The migration reported an error. Send Claude the text above.) else (echo Migration finished.)
pause
