@echo off
chcp 65001 > nul
title Rebuild Vector DB - Ngon ngu Nga

echo ======================================================================
echo   CAP NHAT / XAY DUNG LAI VECTOR DB TU NGON NGU NGA RU ^& DOCS
echo ======================================================================

cd /d "%~dp0\.."
python "Agents\vector_db.py"

echo.
echo [HOAN TAT] Vector DB da duoc cap nhat!
pause

