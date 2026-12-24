@echo off
cd /d "%~dp0web"
if not exist node_modules call npm install
call npm run build
call npx vite preview --port 5318 --open
pause
