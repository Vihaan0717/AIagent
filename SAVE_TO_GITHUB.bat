@echo off
cls
echo ==========================================
echo      SAVING AGENT PROGRESS TO GITHUB
echo ==========================================
echo.

:: 1. Add all changes (Respecting your .gitignore)
git add .

:: 2. Ask for a note (e.g. "Fixed Notepad logic")
set /p commit_msg="Description of changes: "

:: 3. Commit and Push
git commit -m "%commit_msg%"
git push origin main

echo.
echo ==========================================
echo        SUCCESS: BACKUP IS ONLINE!
echo ==========================================
pause