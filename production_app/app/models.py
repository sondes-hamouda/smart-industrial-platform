from app import db
from datetime import datetime

class Machine(db.Model):
    __tablename__ = 'machines'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(50), nullable=False, default="En marche")

    # Relation avec les ordres
    orders = db.relationship(
        'Order',
        backref='machine',
        lazy=True,
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Machine id={self.id} name='{self.name}' status='{self.status}'>"

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "status": self.status
        }


class Order(db.Model):
    __tablename__ = 'orders'

    id = db.Column(db.Integer, primary_key=True)
    product_name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    start_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    end_date = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.String(50), nullable=False, default="En production")

    machine_id = db.Column(db.Integer, db.ForeignKey('machines.id'), nullable=False)

    def __repr__(self):
        return (
            f"<Order id={self.id} product='{self.product_name}' "
            f"quantity={self.quantity} status='{self.status}'>"
        )

    def to_dict(self):
        return {
            "id": self.id,
            "product_name": self.product_name,
            "quantity": self.quantity,
            "start_date": self.start_date.isoformat(),
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "status": self.status,
            "machine_id": self.machine_id
        }

