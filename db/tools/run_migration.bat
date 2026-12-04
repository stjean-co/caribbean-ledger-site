@echo off
set /p SUPABASE_SERVICE_KEY=Paste the service key and press Enter:
set SUPABASE_URL=https://fxiwvlnjbccmqjcnjvlh.supabase.co
cd /d "C:\Users\fletc\OneDrive\Documents\GitHub\caribbean-ledger-site\db\tools"
node migrate_content.mjs --src "C:\Users\fletc\OneDrive\Documents\GitHub\caribbean-ledger-site" --apply
echo.
echo Finished. Send the text in this window to Claude.
pause
