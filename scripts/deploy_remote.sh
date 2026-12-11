#!/usr/bin/env bash
#Script executado dentro de cada EC2 durante o deployScript executado dentro de cada EC2 durante o deploy
set -e

APP_DIR="/opt/django-rds-api"
VENV_DIR="$APP_DIR/venv"
SERVICE_NAME="gunicorn-django"

cd "$APP_DIR"

# 1. Guarda o hash do commit atual antes da atualização
PREVIOUS_COMMIT=$(git rev-parse HEAD)
echo "[DEPLOY] Commit atual: $PREVIOUS_COMMIT"

rollback() {
  echo "[ROLLBACK] Falha detectada! Revertendo para o commit $PREVIOUS_COMMIT..."
  git reset --hard "$PREVIOUS_COMMIT"
  "$VENV_DIR/bin/pip" install -q -r requirements.txt
  sudo systemctl restart "$SERVICE_NAME"
  echo "[ROLLBACK] Concluído. Versão anterior restaurada."
  exit 1
}

# Ativa o rollback automático em qualquer erro subsequente
trap rollback ERR

# 2. Baixa as alterações da branch main
echo "[DEPLOY] Executando git pull..."
git fetch origin main
git reset --hard origin/main

# 3. Atualiza dependências e aplica migrations no RDS
echo "[DEPLOY] Instalando dependências e rodando migrations..."
"$VENV_DIR/bin/pip" install -q -r requirements.txt
"$VENV_DIR/bin/python" manage.py migrate --noinput

# 4. Reinicia o Gunicorn
echo "[DEPLOY] Reiniciando serviço $SERVICE_NAME..."
sudo systemctl restart "$SERVICE_NAME"
sleep 3

# 5. Valida se a aplicação responde 200 OK localmente (e conecta no RDS)
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8000/health/)
if [ "$HTTP_CODE" -ne 200 ]; then
  echo "[ERRO] Health check retornou status $HTTP_CODE (esperado: 200)."
  rollback
fi

echo "[DEPLOY] Sucesso! Commit $(git rev-parse --short HEAD) ativo e saudável."