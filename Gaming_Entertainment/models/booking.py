from datetime import datetime, timezone

from extensions import db


class Booking(db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    package_id = db.Column(db.Integer, db.ForeignKey("packages.id"), nullable=False)
    booking_date = db.Column(db.Date, nullable=False)
    time_slot = db.Column(db.String(20), nullable=False)
    players = db.Column(db.Integer, nullable=False, default=1)
    notes = db.Column(db.Text)
    status = db.Column(db.String(30), nullable=False, default="pending")
    total_amount = db.Column(db.Float, nullable=False)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )

    user = db.relationship("User", back_populates="bookings")
    package = db.relationship("Package", back_populates="bookings")
    payment = db.relationship(
        "Payment", back_populates="booking", uselist=False, cascade="all, delete-orphan"
    )


class Payment(db.Model):
    __tablename__ = "payments"

    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(
        db.Integer, db.ForeignKey("bookings.id"), unique=True, nullable=False
    )
    amount = db.Column(db.Float, nullable=False)
    method = db.Column(db.String(40), default="sandbox_card")
    status = db.Column(db.String(30), nullable=False, default="pending")
    transaction_id = db.Column(db.String(64), unique=True)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )

    booking = db.relationship("Booking", back_populates="payment")
