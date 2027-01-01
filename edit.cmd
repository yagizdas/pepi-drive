@echo off
rem Double click: opens the game with the editor for buildings (tools/edit.mjs)
cd /d "%~dp0"
call npm run edit
pause
