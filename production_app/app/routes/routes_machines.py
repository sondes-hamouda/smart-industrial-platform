from flask import Blueprint, request, jsonify
from app import db
from app.models import Machine
from prometheus_client import Counter

# Blueprint avec url_prefix /machines
machines_bp = Blueprint('machines_bp', __name__, url_prefix='/machines')

# Compteur Prometheus pour le nombre total de machines
machine_counter = Counter('machines_total', "Nombre total de machines enregistrées")


@machines_bp.route('', methods=['GET'])
def get_machines():
    """Retourne la liste des machines, avec filtres optionnels par nom et statut."""
    name = request.args.get('name', '').strip()
    status = request.args.get('status', '').strip()

    query = Machine.query
    if name:
        query = query.filter(Machine.name.ilike(f"%{name}%"))
    if status:
        query = query.filter(Machine.status == status)

    machines = query.all()
    return jsonify([m.to_dict() for m in machines]), 200


@machines_bp.route('/<int:machine_id>', methods=['GET'])
def get_machine(machine_id):
    """Retourne les détails d'une machine spécifique."""
    machine = Machine.query.get(machine_id)
    if not machine:
        return jsonify({"error": "Machine non trouvée"}), 404

    return jsonify(machine.to_dict()), 200


@machines_bp.route('', methods=['POST'])
def add_machine():
    """Ajoute une nouvelle machine via JSON."""
    data = request.get_json()
    if not data or not data.get('name'):
        return jsonify({"error": "Le champ 'name' est obligatoire"}), 400

    name = data['name'].strip()
    status = data.get('status', 'Arrêtée').strip()

    # Vérifier unicité du nom
    if Machine.query.filter_by(name=name).first():
        return jsonify({"error": "Une machine avec ce nom existe déjà."}), 400

    machine = Machine(name=name, status=status)

    try:
        db.session.add(machine)
        db.session.commit()
        machine_counter.inc()
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"Erreur lors de l'ajout de la machine : {str(e)}"}), 500

    return jsonify({"message": "Machine ajoutée", "id": machine.id}), 201


@machines_bp.route('/<int:machine_id>', methods=['PUT'])
def update_machine(machine_id):
    """Met à jour une machine existante via JSON."""
    machine = Machine.query.get(machine_id)
    if not machine:
        return jsonify({"error": "Machine non trouvée."}), 404

    data = request.get_json()
    if not data:
        return jsonify({"error": "Données JSON manquantes."}), 400

    name = data.get('name')
    status = data.get('status')

    if name:
        name = name.strip()
        existing = Machine.query.filter(Machine.name == name, Machine.id != machine.id).first()
        if existing:
            return jsonify({"error": "Une autre machine utilise déjà ce nom."}), 400
        machine.name = name

    if status:
        machine.status = status.strip()

    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"Erreur lors de la mise à jour : {str(e)}"}), 500

    return jsonify({
        "message": "Machine mise à jour avec succès.",
        "machine": {
            "id": machine.id,
            "name": machine.name,
            "status": machine.status
        }
    }), 200


@machines_bp.route('/<int:machine_id>', methods=['DELETE'])
def delete_machine(machine_id):
    """Supprime une machine."""
    machine = Machine.query.get(machine_id)
    if not machine:
        return jsonify({"error": "Machine non trouvée"}), 404

    try:
        db.session.delete(machine)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"Erreur lors de la suppression : {str(e)}"}), 500

    return jsonify({"message": "Machine supprimée avec succès"}), 200

