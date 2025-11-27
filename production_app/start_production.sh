#!/bin/sh

DB_HOST=${DB_HOST:-postgres_db}
DB_PORT=${DB_PORT:-5432}

echo "⏳ Attente de PostgreSQL sur $DB_HOST:$DB_PORT ..."

python - <<END
import socket, time
s = socket.socket()
while True:
    try:
        s.connect(("$DB_HOST", int("$DB_PORT")))
        s.close()
        break
    except:
        time.sleep(1)
END

echo "✅ PostgreSQL est prêt !"

echo "📌 Création des tables…"
python - <<END
from app import create_app, db
app = create_app()
with app.app_context():
    db.create_all()
END

echo "🚀 Lancement de l'application"
python run.py

