from functools import wraps

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import func

from extensions import db
from models.booking import Booking, Payment
from models.package import Package
from models.user import User

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def admin_required(view):
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if not current_user.is_admin:
            abort(403)
        return view(*args, **kwargs)

    return wrapped


def slugify(value: str) -> str:
    cleaned = "".join(ch.lower() if ch.isalnum() else "-" for ch in value).strip("-")
    while "--" in cleaned:
        cleaned = cleaned.replace("--", "-")
    return cleaned or "package"


@admin_bp.route("/")
@admin_required
def dashboard():
    stats = {
        "users": User.query.count(),
        "packages": Package.query.count(),
        "bookings": Booking.query.count(),
        "revenue": db.session.query(func.coalesce(func.sum(Payment.amount), 0))
        .filter(Payment.status == "paid")
        .scalar(),
        "pending_payments": Payment.query.filter_by(status="pending").count(),
    }
    recent = Booking.query.order_by(Booking.created_at.desc()).limit(8).all()
    return render_template("admin/dashboard.html", stats=stats, recent=recent)


@admin_bp.route("/packages", methods=["GET", "POST"])
@admin_required
def manage_packages():
    edit_id = request.args.get("edit", type=int)
    editing = Package.query.get(edit_id) if edit_id else None

    if request.method == "POST":
        title = (request.form.get("title") or "").strip()
        description = (request.form.get("description") or "").strip()
        category = (request.form.get("category") or "").strip()
        image_url = (request.form.get("image_url") or "").strip()
        package_id = request.form.get("package_id")
        try:
            price = float(request.form.get("price") or 0)
            duration_hours = int(request.form.get("duration_hours") or 1)
            max_players = int(request.form.get("max_players") or 1)
        except ValueError:
            flash("Price, duration, and players must be numbers.", "error")
            return redirect(url_for("admin.manage_packages"))

        if not title or not description or not category or price <= 0:
            flash("Title, description, category, and a valid price are required.", "error")
        else:
            if package_id:
                package = Package.query.get_or_404(int(package_id))
            else:
                package = Package(slug=slugify(title))
                db.session.add(package)
            package.title = title
            package.description = description
            package.category = category
            package.price = price
            package.duration_hours = duration_hours
            package.max_players = max_players
            package.image_url = image_url
            package.featured = request.form.get("featured") == "on"
            package.is_active = request.form.get("is_active") == "on"
            if not package.slug:
                package.slug = slugify(title)
            db.session.commit()
            flash("Package saved.", "success")
            return redirect(url_for("admin.manage_packages"))

    packages = Package.query.order_by(Package.created_at.desc()).all()
    return render_template(
        "admin/manage_packages.html", packages=packages, editing=editing
    )


@admin_bp.route("/packages/<int:package_id>/delete", methods=["POST"])
@admin_required
def delete_package(package_id):
    package = Package.query.get_or_404(package_id)
    if package.bookings:
        package.is_active = False
        db.session.commit()
        flash("Package has bookings, so it was hidden instead of deleted.", "info")
    else:
        db.session.delete(package)
        db.session.commit()
        flash("Package deleted.", "info")
    return redirect(url_for("admin.manage_packages"))


@admin_bp.route("/bookings", methods=["GET", "POST"])
@admin_required
def manage_bookings():
    if request.method == "POST":
        booking = Booking.query.get_or_404(int(request.form.get("booking_id")))
        status = request.form.get("status") or booking.status
        booking.status = status
        db.session.commit()
        flash("Booking updated.", "success")
        return redirect(url_for("admin.manage_bookings"))

    bookings = Booking.query.order_by(Booking.created_at.desc()).all()
    return render_template("admin/manage_bookings.html", bookings=bookings)


@admin_bp.route("/users")
@admin_required
def manage_users():
    users = User.query.order_by(User.created_at.desc()).all()
    return render_template("admin/manage_users.html", users=users)


@admin_bp.route("/users/<int:user_id>/toggle-admin", methods=["POST"])
@admin_required
def toggle_admin(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash("You cannot change your own admin role.", "error")
    else:
        user.is_admin = not user.is_admin
        db.session.commit()
        flash("User role updated.", "success")
    return redirect(url_for("admin.manage_users"))
