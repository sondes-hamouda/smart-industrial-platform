from flask import Blueprint, render_template, request, redirect, url_for, flash
from app import db
from app.models import Machine, Order

index_bp = Blueprint('index_bp', __name__)

# ---------------- 🛠️ Fonctions utilitaires ----------------
def parse_positive_int(value):
    """Convertit en entier positif, retourne None si invalide."""
    try:
        ivalue = int(value)
        if ivalue <= 0:
            return None
        return ivalue
    except (ValueError, TypeError):
        return None

# ---------------- 🛠️ Machines ----------------
@index_bp.route('/machines', strict_slashes=False)
def machines_list():
    name = request.args.get('name', '').strip()
    status = request.args.get('status', '').strip()

    query = Machine.query
    if name:
        query = query.filter(Machine.name.ilike(f"%{name}%"))
    if status:
        query = query.filter(Machine.status == status)

    machines = query.all()
    return render_template('machines/list.html', machines=machines)

@index_bp.route('/machines/ajouter', methods=['GET', 'POST'])
def add_machine():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        status = request.form.get('status', 'Arrêtée').strip()

        if not name:
            flash("Le nom est obligatoire.", "danger")
            return redirect(url_for('index_bp.add_machine'))

        if Machine.query.filter_by(name=name).first():
            flash("Ce nom de machine existe déjà.", "danger")
            return redirect(url_for('index_bp.add_machine'))

        machine = Machine(name=name, status=status)
        try:
            db.session.add(machine)
            db.session.commit()
            flash("✅ Machine ajoutée avec succès.", "success")
            return redirect(url_for('index_bp.machines_list'))
        except Exception as e:
            db.session.rollback()
            flash(f"❌ Erreur lors de l'ajout : {str(e)}", "danger")
            return redirect(url_for('index_bp.add_machine'))

    return render_template('machines/add.html')

@index_bp.route('/machines/<int:machine_id>/edit', methods=['GET', 'POST'])
def edit_machine(machine_id):
    machine = Machine.query.get_or_404(machine_id)

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        status = request.form.get('status', '').strip()

        if not name:
            flash("Le nom est obligatoire.", "danger")
            return redirect(url_for('index_bp.edit_machine', machine_id=machine.id))

        # Vérification si le nom existe pour une autre machine
        if Machine.query.filter(Machine.name == name, Machine.id != machine.id).first():
            flash("Une autre machine porte déjà ce nom.", "danger")
            return redirect(url_for('index_bp.edit_machine', machine_id=machine.id))

        machine.name = name
        machine.status = status

        try:
            db.session.commit()
            flash("✅ Machine modifiée avec succès.", "success")
            return redirect(url_for('index_bp.machines_list'))
        except Exception as e:
            db.session.rollback()
            flash(f"❌ Erreur lors de la modification : {str(e)}", "danger")
            return redirect(url_for('index_bp.edit_machine', machine_id=machine.id))

    return render_template('machines/edit.html', machine=machine)

@index_bp.route('/machines/<int:machine_id>/delete', methods=['POST'])
def delete_machine(machine_id):
    machine = Machine.query.get_or_404(machine_id)
    try:
        db.session.delete(machine)
        db.session.commit()
        flash("✅ Machine supprimée avec succès.", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"❌ Erreur lors de la suppression : {str(e)}", "danger")
    return redirect(url_for('index_bp.machines_list'))


# ---------------- 📦 Ordres de production ----------------
@index_bp.route('/orders', strict_slashes=False)
def orders_list():
    orders = Order.query.all()
    return render_template('orders/list_orders.html', orders=orders)

@index_bp.route('/orders/<int:order_id>/view')
def view_order(order_id):
    order = Order.query.get_or_404(order_id)
    return render_template('orders/view.html', order=order)

@index_bp.route('/orders/ajouter', methods=['GET', 'POST'])
def add_order():
    machines = Machine.query.all()
    if request.method == 'POST':
        product_name = request.form.get('product_name', '').strip()
        quantity = parse_positive_int(request.form.get('quantity'))
        machine_id = request.form.get('machine_id')

        if not product_name or quantity is None or not machine_id:
            flash("Tous les champs sont obligatoires et la quantité doit être positive.", "danger")
            return redirect(url_for('index_bp.add_order'))

        machine = Machine.query.get(machine_id)
        if not machine:
            flash("Machine non trouvée.", "danger")
            return redirect(url_for('index_bp.add_order'))

        order = Order(product_name=product_name, quantity=quantity, machine_id=machine.id)
        try:
            db.session.add(order)
            db.session.commit()
            flash("✅ Ordre ajouté avec succès.", "success")
            return redirect(url_for('index_bp.orders_list'))
        except Exception as e:
            db.session.rollback()
            flash(f"❌ Erreur lors de l'ajout : {str(e)}", "danger")
            return redirect(url_for('index_bp.add_order'))

    return render_template('orders/ajouter_ordre.html', machines=machines)


@index_bp.route('/orders/<int:order_id>/edit', methods=['GET', 'POST'])
def edit_order(order_id):
    order = Order.query.get_or_404(order_id)
    machines = Machine.query.all()

    if request.method == 'POST':
        product_name = request.form.get('product_name', '').strip()
        quantity = parse_positive_int(request.form.get('quantity'))
        machine_id = request.form.get('machine_id')

        if not product_name or quantity is None or not machine_id:
            flash("Tous les champs sont obligatoires et la quantité doit être positive.", "danger")
            return redirect(url_for('index_bp.edit_order', order_id=order.id))

        machine = Machine.query.get(machine_id)
        if not machine:
            flash("Machine non trouvée.", "danger")
            return redirect(url_for('index_bp.edit_order', order_id=order.id))

        order.product_name = product_name
        order.quantity = quantity
        order.machine_id = machine.id

        try:
            db.session.commit()
            flash("✅ Ordre modifié avec succès.", "success")
            return redirect(url_for('index_bp.orders_list'))
        except Exception as e:
            db.session.rollback()
            flash(f"❌ Erreur lors de la modification : {str(e)}", "danger")
            return redirect(url_for('index_bp.edit_order', order_id=order.id))

    return render_template('orders/edit_ordre.html', order=order, machines=machines)


@index_bp.route('/orders/<int:order_id>/delete', methods=['POST'])
def delete_order(order_id):
    order = Order.query.get_or_404(order_id)
    try:
        db.session.delete(order)
        db.session.commit()
        flash("✅ Ordre supprimé avec succès.", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"❌ Erreur lors de la suppression : {str(e)}", "danger")
    return redirect(url_for('index_bp.orders_list'))



# ---------------- 🏠 Page d'accueil ----------------
@index_bp.route('/', strict_slashes=False)
def home():
    return render_template('index.html')

