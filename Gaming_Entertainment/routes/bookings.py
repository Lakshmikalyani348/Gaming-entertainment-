from datetime import date

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from extensions import db
from models.booking import Booking, Payment
from models.package import Package
from services.email import send_notice
from services.payment import create_transaction_id, verify_sandbox_card

bookings_bp = Blueprint("bookings", __name__)
TIME_SLOTS = ["10:00", "12:00", "14:00", "16:00", "18:00", "20:00"]


@bookings_bp.route("/book/<slug>", methods=["GET", "POST"])
@login_required
def book(slug):
    package = Package.query.filter_by(slug=slug, is_active=True).first_or_404()

    if request.method == "POST":
        raw_date = request.form.get("booking_date") or ""
        time_slot = request.form.get("time_slot") or ""
        notes = (request.form.get("notes") or "").strip()
        try:
            players = int(request.form.get("players") or 1)
            booking_date = date.fromisoformat(raw_date)
        except (ValueError, TypeError):
            flash("Enter a valid date and player count.", "error")
            return render_template(
                "booking.html", package=package, time_slots=TIME_SLOTS, today=date.today()
            )

        if booking_date < date.today():
            flash("Booking date cannot be in the past.", "error")
        elif time_slot not in TIME_SLOTS:
            flash("Choose a valid time slot.", "error")
        elif players < 1 or players > package.max_players:
            flash(f"Players must be between 1 and {package.max_players}.", "error")
        else:
            booking = Booking(
                user_id=current_user.id,
                package_id=package.id,
                booking_date=booking_date,
                time_slot=time_slot,
                players=players,
                notes=notes,
                status="pending",
                total_amount=package.price,
            )
            db.session.add(booking)
            db.session.flush()
            payment = Payment(
                booking_id=booking.id,
                amount=package.price,
                status="pending",
            )
            db.session.add(payment)
            db.session.commit()
            send_notice(
                "Booking created",
                f"{current_user.email} booked {package.title} on {booking_date} {time_slot}.",
            )
            flash("Booking saved. Complete payment to confirm your slot.", "info")
            return redirect(url_for("bookings.pay", booking_id=booking.id))

    return render_template(
        "booking.html", package=package, time_slots=TIME_SLOTS, today=date.today()
    )


@bookings_bp.route("/pay/<int:booking_id>", methods=["GET", "POST"])
@login_required
def pay(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.user_id != current_user.id and not current_user.is_admin:
        abort(403)
    if booking.status in {"confirmed", "completed"}:
        flash("This booking is already confirmed.", "info")
        return redirect(url_for("bookings.my_bookings"))

    payment = booking.payment
    if request.method == "POST":
        ok, message = verify_sandbox_card(
            request.form.get("card_number", ""),
            request.form.get("expiry", ""),
            request.form.get("cvv", ""),
        )
        if not ok:
            flash(message, "error")
            return render_template("payment.html", booking=booking)
        payment.status = "paid"
        payment.transaction_id = create_transaction_id()
        payment.method = "sandbox_card"
        booking.status = "confirmed"
        db.session.commit()
        send_notice(
            "Payment confirmed",
            f"Booking #{booking.id} paid. TXN {payment.transaction_id}.",
        )
        flash("Payment verified. Your session is confirmed.", "success")
        return redirect(url_for("bookings.my_bookings"))

    return render_template("payment.html", booking=booking)


@bookings_bp.route("/my-bookings")
@login_required
def my_bookings():
    items = (
        Booking.query.filter_by(user_id=current_user.id)
        .order_by(Booking.created_at.desc())
        .all()
    )
    return render_template("my_bookings.html", bookings=items)


@bookings_bp.route("/bookings/<int:booking_id>/cancel", methods=["POST"])
@login_required
def cancel(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.user_id != current_user.id:
        abort(403)
    if booking.status == "completed":
        flash("Completed sessions cannot be cancelled.", "error")
    else:
        booking.status = "cancelled"
        if booking.payment and booking.payment.status == "pending":
            booking.payment.status = "cancelled"
        db.session.commit()
        flash("Booking cancelled.", "info")
    return redirect(url_for("bookings.my_bookings"))
