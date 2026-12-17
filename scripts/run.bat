@echo off
chcp 65001 > nul
title ACTIVATE website - Hoc Tieng Nga Toan Dien (127.0.0.1:8080)

echo ======================================================================
echo   KHOI CHAY HE THONG HOC TIENG NGA TOAN DIEN ^& AI AGENTS
echo ======================================================================

cd /d "%~dp0\.."

where python >nul 2>nul
if errorlevel 1 (
    echo [LOI] Khong tim thay Python trong PATH. Vui long cai dat Python 3.10+!
    pause
    exit /b 1
)

echo [1/3] Kiem tra thu vien Python can thiet...
python -c "import pypdf, sklearn, openai, docx" >nul 2>nul
if errorlevel 1 (
    echo     Dang cai dat thu vien tu web-russian-lang\requirements.txt...
    python -m pip install -r "web-russian-lang\requirements.txt"
) else (
    echo     Thu vien da san sang.
)

echo [2/3] Kiem tra Vector DB (Ngon ngu Nga ru ^& docs)...
if not exist "Agents\vector_store\russian_vectordb.pkl" (
    echo     Chua co chi muc Vector DB, dang khoi tao lan dau...
    python "Agents\vector_db.py"
) else (
    echo     Vector DB da san sang: Agents\vector_store\russian_vectordb.pkl
)

echo [3/3] Khoi dong Server Web ^& AI Agents tai http://127.0.0.1:8080 ...
echo     Nhan Ctrl + C de dung server.
echo ======================================================================

start "" cmd /c "timeout /t 2 /nobreak >nul && start http://127.0.0.1:8080"
python "web-russian-lang\serve.py"

pause

chcp 65001 > nul
title ACTIVATE website - Hoc Tieng Nga Toan Dien (127.0.0.1:8080)

echo ======================================================================
echo   KHOI CHAY HE THONG HOC TIENG NGA TOAN DIEN ^& AI AGENTS
echo ======================================================================

cd /d "%~dp0\.."

where python >nul 2>nul
if errorlevel 1 (
    echo [LOI] Khong tim thay Python trong PATH. Vui long cai dat Python 3.10+!
    pause
    exit /b 1
)

echo [1/3] Kiem tra thu vien Python can thiet...
python -c "import pypdf, sklearn, openai, docx" >nul 2>nul
if errorlevel 1 (
    echo     Dang cai dat thu vien tu web-russian-lang\requirements.txt...
    python -m pip install -r "web-russian-lang\requirements.txt"
) else (
    echo     Thu vien da san sang.
)

echo [2/3] Kiem tra Vector DB (Ngon ngu Nga ru ^& docs)...
if not exist "Agents\vector_store\russian_vectordb.pkl" (
    echo     Chua co chi muc Vector DB, dang khoi tao lan dau...
    python "Agents\vector_db.py"
) else (
    echo     Vector DB da san sang: Agents\vector_store\russian_vectordb.pkl
)

echo [3/3] Khoi dong Server Web ^& AI Agents tai http://127.0.0.1:8080 ...
echo     Nhan Ctrl + C de dung server.
echo ======================================================================

start "" cmd /c "timeout /t 2 /nobreak >nul && start http://127.0.0.1:8080"
python "web-russian-lang\serve.py"

pause