@echo off
chcp 65001 >nul
cd /d "%~dp0"

if not exist "venv\Scripts\python.exe" (
    echo [Setup] Criando ambiente virtual Python ^(venv^)...
    python -m venv venv
    if errorlevel 1 (
        echo [ERRO] Python nao encontrado no PATH. Instale Python 3.10+ e tente novamente.
        pause
        exit /b 1
    )
    echo [Setup] Instalando dependencias de requirements.txt...
    venv\Scripts\pip.exe install -q -r requirements.txt
)

echo ==========================================================
echo     INICIANDO TECHASSIST AI - INTERFACE WEB DE HELPDESK
echo ==========================================================
echo Acesse no navegador: http://localhost:5000
echo Swagger UI:          http://localhost:5000/docs
echo Pressione Ctrl+C para encerrar.
echo ==========================================================

start "" /b cmd /c "timeout /t 2 /nobreak >nul && start http://localhost:5000"
venv\Scripts\python.exe -m src.app_web
pause
