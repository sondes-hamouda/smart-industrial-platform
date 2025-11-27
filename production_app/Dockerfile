# Utiliser une image Python légère
FROM python:3.11-slim

# Installer gcc, iproute2 et postgresql-client (pour pg_isready)
RUN apt-get update && \
    apt-get install -y --no-install-recommends gcc iproute2 postgresql-client && \
    rm -rf /var/lib/apt/lists/*

# Définir le répertoire de travail
WORKDIR /app

# Copier et installer les dépendances
COPY requirements.txt .

# Mettre à jour pip, setuptools, wheel
RUN pip install --upgrade pip setuptools wheel

# Installer une version compatible de SQLAlchemy en premier
RUN pip install sqlalchemy==1.4.46

# Installer le reste des dépendances
RUN pip install --no-cache-dir -r requirements.txt

# Copier le reste du code
COPY . .

# Exposer le port
EXPOSE 5040

# Définir les variables d'environnement nécessaires pour Flask
ENV FLASK_APP=app.py
ENV FLASK_RUN_HOST=0.0.0.0
ENV FLASK_RUN_PORT=5040

# Copier le script de démarrage
COPY start_production.sh /start_production.sh
RUN chmod +x /start_production.sh

# Lancer le conteneur via le script
ENTRYPOINT ["/start_production.sh"]

