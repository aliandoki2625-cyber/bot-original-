#!/bin/bash
set -e

echo "🤖 Iniciando SkansinoBot PRO en producción..."

# Instalar dependencias Python si faltan
pip install -q -r bot/requirements.txt 2>/dev/null || true

# Iniciar el bot en segundo plano
PORT=8000 bash bot/run.sh &
BOT_PID=$!
echo "✅ Bot iniciado (PID: $BOT_PID)"

# Esperar un poco y luego iniciar el servidor Node.js
sleep 2
echo "🚀 Iniciando API Server..."
exec node --enable-source-maps artifacts/api-server/dist/index.mjs
