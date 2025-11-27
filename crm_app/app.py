from flask import Flask, render_template
import os
from flask_cors import CORS
from models import db
from routers_clients import clients_bp
from routers_commandes import commandes_bp

# Création de l'application Flask
app = Flask(__name__)

# 🔑 Clé secrète
app.secret_key = os.environ.get("SECRET_KEY", "change_this_default_secret_key")

# 📦 Configuration PostgreSQL via variables d'environnement
DB_USER = os.environ.get("DB_USER", "admin")
DB_PASS = os.environ.get("DB_PASS", "admin123")
DB_HOST = os.environ.get("DB_HOST", "postgres_db")
DB_NAME = os.environ.get("DB_NAME", "main_db")

app.config['SQLALCHEMY_DATABASE_URI'] = (
    f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:5432/{DB_NAME}"
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialisation extensions
db.init_app(app)
CORS(app)

# 📌 Enregistrement des blueprints
app.register_blueprint(clients_bp)
app.register_blueprint(commandes_bp)

# Route principale
@app.route("/")
def index():
    return render_template("index.html")

# 🔹 Lancement de l'application
if __name__ == "__main__":
    # Création des tables si elles n'existent pas
    with app.app_context():
        db.create_all()
    
    # Choix du debug selon l'environnement
    debug_mode = os.environ.get("FLASK_ENV") == "development"
    
    app.run(host="0.0.0.0", port=5056, debug=debug_mode)

