from flask import Blueprint, request, jsonify
from app import db
from app.models import Order, Machine
from sqlalchemy import or_

orders_bp = Blueprint('orders_bp', __name__, url_prefix='/api/orders')

# ✅ Statuts valides
VALID_STATUSES = ["En attente", "En cours", "Terminé", "Annulé"]

# 🔍 Obtenir tous les ordres
@orders_bp.route('', methods=['GET'])
def get_orders():
    orders = Order.query.all()
    return jsonify([order.to_dict() for order in orders]), 200

# 📄 Détails d’un ordre
@orders_bp.route('/<int:order_id>', methods=['GET'])
def get_order(order_id):
    order = Order.query.get(order_id)
    if not order:
        return jsonify({"error": "Ordre non trouvé"}), 404
    return jsonify(order.to_dict()), 200

# ➕ Créer un nouvel ordre
@orders_bp.route('', methods=['POST'])
def create_order():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Données JSON manquantes"}), 400

    # Vérification des champs requis
    required_fields = ['product_name', 'quantity', 'machine_id']
    missing_fields = [f for f in required_fields if f not in data or not str(data[f]).strip()]
    if missing_fields:
        return jsonify({"error": f"Champs requis manquants : {missing_fields}"}), 400

    # Validation quantité
    try:
        quantity = int(data['quantity'])
        if quantity <= 0:
            raise ValueError
    except (ValueError, TypeError):
        return jsonify({"error": "La quantité doit être un entier positif"}), 400

    # Validation machine_id
    try:
        machine_id = int(data['machine_id'])
    except (ValueError, TypeError):
        return jsonify({"error": "machine_id invalide"}), 400

    machine = Machine.query.get(machine_id)
    if not machine:
        return jsonify({"error": "Machine non trouvée"}), 404

    # Validation du statut
    status = data.get('status', 'En attente').strip()
    if status not in VALID_STATUSES:
        return jsonify({"error": f"Statut invalide, valeurs possibles : {VALID_STATUSES}"}), 400

    # Création de l’ordre
    order = Order(
        product_name=data['product_name'].strip(),
        quantity=quantity,
        machine_id=machine.id,
        status=status
    )

    try:
        db.session.add(order)
        db.session.commit()
        return jsonify({"message": "Ordre créé avec succès", "order": order.to_dict()}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"Erreur lors de l’ajout : {str(e)}"}), 500

# ✏️ Modifier un ordre
@orders_bp.route('/<int:order_id>', methods=['PUT'])
def update_order(order_id):
    order = Order.query.get(order_id)
    if not order:
        return jsonify({"error": "Ordre non trouvé"}), 404

    data = request.get_json()
    if not data:
        return jsonify({"error": "Données JSON manquantes"}), 400

    if 'product_name' in data and data['product_name'].strip():
        order.product_name = data['product_name'].strip()

    if 'quantity' in data:
        try:
            quantity = int(data['quantity'])
            if quantity <= 0:
                raise ValueError
            order.quantity = quantity
        except (ValueError, TypeError):
            return jsonify({"error": "Quantité invalide"}), 400

    if 'machine_id' in data:
        try:
            machine_id = int(data['machine_id'])
            machine = Machine.query.get(machine_id)
            if not machine:
                return jsonify({"error": "Machine non trouvée"}), 404
            order.machine_id = machine.id
        except (ValueError, TypeError):
            return jsonify({"error": "machine_id invalide"}), 400

    if 'status' in data and data['status'].strip():
        status = data['status'].strip()
        if status not in VALID_STATUSES:
            return jsonify({"error": f"Statut invalide, valeurs possibles : {VALID_STATUSES}"}), 400
        order.status = status

    try:
        db.session.commit()
        return jsonify({"message": "Ordre mis à jour", "order": order.to_dict()}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"Erreur lors de la mise à jour : {str(e)}"}), 500

# ❌ Supprimer un ordre
@orders_bp.route('/<int:order_id>', methods=['DELETE'])
def delete_order(order_id):
    order = Order.query.get(order_id)
    if not order:
        return jsonify({"error": "Ordre non trouvé"}), 404

    try:
        db.session.delete(order)
        db.session.commit()
        return jsonify({"message": "Ordre supprimé avec succès"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"Erreur lors de la suppression : {str(e)}"}), 500

# 🔎 Rechercher des ordres (par nom de produit ou statut)
@orders_bp.route('/search', methods=['GET'])
def search_orders():
    query = request.args.get('q', '').strip()
    if not query:
        return jsonify({"error": "Paramètre de recherche requis"}), 400

    orders = Order.query.filter(
        or_(
            Order.product_name.ilike(f"%{query}%"),
            Order.status.ilike(f"%{query}%")
        )
    ).all()

    return jsonify([order.to_dict() for order in orders]), 200

