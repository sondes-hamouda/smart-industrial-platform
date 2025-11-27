from flask import Blueprint, request, render_template, redirect, url_for, flash, jsonify
from models import db, Commande
from datetime import datetime

commandes_bp = Blueprint('commandes_bp', __name__, template_folder='templates/commandes')

def parse_date(date_str):
    try:
        return datetime.fromisoformat(date_str).date()
    except (ValueError, TypeError):
        return None

def validate_commande_data(data):
    if not data:
        return False
    try:
        int(data.get("client_id", 0))
        int(data.get("quantite", 0))
    except (ValueError, TypeError):
        return False
    return all([
        data.get("client_id"),
        data.get("produit"),
        data.get("quantite"),
        data.get("date")
    ])

def commande_to_dict(c):
    if hasattr(c.date, 'isoformat'):
        date_str = c.date.isoformat()
    elif isinstance(c.date, str):
        date_str = c.date
    else:
        date_str = ""
    return {
        "id": c.id,
        "client_id": c.client_id,
        "produit": c.produit,
        "quantite": c.quantite,
        "date": date_str,
        "statut": c.statut
    }

# --- API JSON ---

@commandes_bp.route("/commandes", methods=["GET"])
def get_commandes():
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 10))
        statut = request.args.get('statut')
        query = Commande.query
        if statut:
            query = query.filter(Commande.statut == statut)
        total = query.count()
        commandes = query.offset((page - 1) * per_page).limit(per_page).all()
        result = [commande_to_dict(c) for c in commandes]
        return jsonify({"total": total, "page": page, "per_page": per_page, "commandes": result})
    except Exception as e:
        return jsonify({"message": "Erreur serveur", "error": str(e)}), 500

@commandes_bp.route("/commandes", methods=["POST"])
def create_commande():
    data = request.get_json()
    if not validate_commande_data(data):
        return jsonify({"message": "client_id, produit, quantite et date sont requis et doivent être valides"}), 400

    date_parsed = parse_date(data["date"])
    if not date_parsed:
        return jsonify({"message": "Date au format ISO attendu"}), 400

    try:
        c = Commande(
            client_id=int(data["client_id"]),
            produit=data["produit"],
            quantite=int(data["quantite"]),
            date=date_parsed,
            statut=data.get("statut", "en_cours")
        )
        db.session.add(c)
        db.session.commit()
        return jsonify({"message": "Commande ajoutée", "commande_id": c.id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Erreur serveur", "error": str(e)}), 500

@commandes_bp.route("/commandes/<int:commande_id>", methods=["GET"])
def get_commande_by_id(commande_id):
    c = Commande.query.get(commande_id)
    if not c:
        return jsonify({"message": "Commande non trouvée"}), 404
    return jsonify(commande_to_dict(c))

@commandes_bp.route("/commandes/<int:commande_id>", methods=["PUT"])
def update_commande(commande_id):
    data = request.get_json()
    c = Commande.query.get(commande_id)
    if not c:
        return jsonify({"message": "Commande non trouvée"}), 404
    try:
        if "produit" in data:
            c.produit = data["produit"]
        if "quantite" in data:
            try:
                c.quantite = int(data["quantite"])
            except (ValueError, TypeError):
                return jsonify({"message": "Quantité doit être un entier"}), 400
        if "date" in data:
            date_parsed = parse_date(data["date"])
            if not date_parsed:
                return jsonify({"message": "Date au format ISO attendu"}), 400
            c.date = date_parsed
        if "statut" in data:
            c.statut = data["statut"]
        if "client_id" in data:
            try:
                c.client_id = int(data["client_id"])
            except (ValueError, TypeError):
                return jsonify({"message": "client_id doit être un entier"}), 400
        db.session.commit()
        return jsonify({"message": "Commande mise à jour"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Erreur serveur", "error": str(e)}), 500

@commandes_bp.route("/commandes/<int:commande_id>", methods=["DELETE"])
def delete_commande(commande_id):
    c = Commande.query.get(commande_id)
    if not c:
        return jsonify({"message": "Commande non trouvée"}), 404
    try:
        db.session.delete(c)
        db.session.commit()
        return jsonify({"message": "Commande supprimée"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Erreur serveur", "error": str(e)}), 500

# --- VUES HTML ---

@commandes_bp.route("/commandes_html")
def list_commandes_html():
    commandes = Commande.query.order_by(Commande.id.desc()).all()
    return render_template("commandes/list.html", commandes=commandes)

@commandes_bp.route("/commandes/add", methods=["GET", "POST"])
def add_commande_html():
    if request.method == "POST":
        client_id = request.form.get("client_id")
        produit = request.form.get("produit")
        quantite = request.form.get("quantite")
        date_str = request.form.get("date")
        statut = request.form.get("statut")

        date = parse_date(date_str)
        if not (client_id and produit and quantite and date):
            flash("Tous les champs sont obligatoires et la date doit être valide.", "danger")
            return render_template("commandes/form.html", titre="Ajouter une commande", commande=request.form)

        try:
            c = Commande(
                client_id=int(client_id),
                produit=produit,
                quantite=int(quantite),
                date=date,
                statut=statut or "en_cours"
            )
            db.session.add(c)
            db.session.commit()
            flash("Commande ajoutée avec succès.", "success")
            return redirect(url_for("commandes_bp.list_commandes_html"))
        except Exception as e:
            db.session.rollback()
            flash(f"Erreur serveur : {e}", "danger")
            return render_template("commandes/form.html", titre="Ajouter une commande", commande=request.form)

    return render_template("commandes/form.html", titre="Ajouter une commande", commande=None)

@commandes_bp.route("/commandes/edit/<int:commande_id>", methods=["GET", "POST"])
def edit_commande_html(commande_id):
    c = Commande.query.get_or_404(commande_id)

    if request.method == "POST":
        client_id = request.form.get("client_id")
        produit = request.form.get("produit")
        quantite = request.form.get("quantite")
        date_str = request.form.get("date")
        statut = request.form.get("statut")

        date = parse_date(date_str)
        if not (client_id and produit and quantite and date):
            flash("Tous les champs sont obligatoires et la date doit être valide.", "danger")
            return render_template("commandes/form.html", titre="Modifier la commande", commande=request.form)

        try:
            c.client_id = int(client_id)
            c.produit = produit
            c.quantite = int(quantite)
            c.date = date
            c.statut = statut or "en_cours"
            db.session.commit()
            flash("Commande mise à jour avec succès.", "success")
            return redirect(url_for("commandes_bp.list_commandes_html"))
        except Exception as e:
            db.session.rollback()
            flash(f"Erreur serveur : {e}", "danger")
            return render_template("commandes/form.html", titre="Modifier la commande", commande=request.form)

    commande_dict = commande_to_dict(c)
    return render_template("commandes/form.html", titre="Modifier la commande", commande=commande_dict)

@commandes_bp.route("/commandes/delete/<int:commande_id>", methods=["POST"])
def delete_commande_html(commande_id):
    c = Commande.query.get_or_404(commande_id)
    try:
        db.session.delete(c)
        db.session.commit()
        flash("Commande supprimée.", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Erreur serveur : {e}", "danger")
    return redirect(url_for("commandes_bp.list_commandes_html"))

