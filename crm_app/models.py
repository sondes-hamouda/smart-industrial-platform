from flask_sqlalchemy import SQLAlchemy
from datetime import date

db = SQLAlchemy()

class Client(db.Model):
    __tablename__ = 'client'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    telephone = db.Column(db.String(20), nullable=True)

    def __repr__(self):
        return f"<Client {self.id} - {self.nom}>"

class Commande(db.Model):
    __tablename__ = 'commande'
    
    id = db.Column(db.Integer, primary_key=True)
    produit = db.Column(db.String(100), nullable=False)
    quantite = db.Column(db.Integer, nullable=False)
    date = db.Column(db.Date, nullable=False)  # type Date plus approprié
    statut = db.Column(db.String(50), default="en_cours")
    client_id = db.Column(db.Integer, db.ForeignKey('client.id'), nullable=False)

    client = db.relationship("Client", backref="commandes")

    def __repr__(self):
        return f"<Commande {self.id} - Produit: {self.produit}, Client: {self.client.nom}>"

