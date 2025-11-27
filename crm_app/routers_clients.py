from flask import Blueprint, request, render_template, redirect, url_for
from models import db, Client

clients_bp = Blueprint('clients_bp', __name__, template_folder='templates/clients')

@clients_bp.route('/clients')
def list_clients():
    clients = Client.query.all()
    return render_template('clients/list.html', clients=clients)

@clients_bp.route('/clients/add', methods=['GET', 'POST'])
def add_client():
    if request.method == 'POST':
        nom = request.form.get('nom')
        email = request.form.get('email')
        telephone = request.form.get('telephone')
        if not nom or not email:
            return render_template('clients/form.html', error="Nom et email sont requis")
        client = Client(nom=nom, email=email, telephone=telephone)
        db.session.add(client)
        db.session.commit()
        return redirect(url_for('clients_bp.list_clients'))
    return render_template('clients/form.html')

@clients_bp.route('/clients/edit/<int:client_id>', methods=['GET', 'POST'])
def edit_client(client_id):
    client = Client.query.get_or_404(client_id)
    if request.method == 'POST':
        client.nom = request.form.get('nom')
        client.email = request.form.get('email')
        client.telephone = request.form.get('telephone')
        if not client.nom or not client.email:
            return render_template('clients/form.html', client=client, error="Nom et email sont requis")
        db.session.commit()
        return redirect(url_for('clients_bp.list_clients'))
    return render_template('clients/form.html', client=client)

@clients_bp.route('/clients/delete/<int:client_id>', methods=['POST'])
def delete_client(client_id):
    client = Client.query.get_or_404(client_id)
    db.session.delete(client)
    db.session.commit()
    return redirect(url_for('clients_bp.list_clients'))

