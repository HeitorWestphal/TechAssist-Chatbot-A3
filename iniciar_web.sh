#!/usr/bin/env bash
# Script de 1 clique para iniciar a Interface Web do TechAssist AI (macOS/Linux)
set -e
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
cd "$DIR"

if [ ! -d "venv" ]; then
    echo "[Setup] Criando ambiente virtual Python (venv)..."
    python3 -m venv venv
    source venv/bin/activate
    echo "[Setup] Instalando dependencias de requirements.txt..."
    pip install -q -r requirements.txt
else
    source venv/bin/activate
fi

echo "=========================================================="
echo "    INICIANDO TECHASSIST AI — INTERFACE WEB DE HELPDESK"
echo "=========================================================="
echo "Acesse no navegador: http://localhost:5000"
echo "Swagger UI:          http://localhost:5000/docs"
echo "Pressione Ctrl+C para encerrar."
echo "=========================================================="

# Abre o navegador automaticamente no macOS ou Linux se disponivel
if [[ "$OSTYPE" == "darwin"* ]]; then
    (sleep 1.8 && open "http://localhost:5000") &
elif command -v xdg-open >/dev/null 2>&1; then
    (sleep 1.8 && xdg-open "http://localhost:5000") &
fi

python3 -m src.app_web
