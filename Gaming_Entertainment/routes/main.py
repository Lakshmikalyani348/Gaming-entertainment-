from flask import Blueprint, flash, redirect, render_template, request, url_for

from models.package import Package
from services.email import send_notice

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def home():
    featured = Package.query.filter_by(is_active=True, featured=True).all()
    categories = (
        Package.query.with_entities(Package.category)
        .filter_by(is_active=True)
        .distinct()
        .all()
    )
    return render_template(
        "index.html",
        featured=featured,
        categories=[row[0] for row in categories],
    )


@main_bp.route("/about")
def about():
    return render_template("about.html")


@main_bp.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        email = (request.form.get("email") or "").strip()
        message = (request.form.get("message") or "").strip()
        if not name or not email or not message:
            flash("Please fill in all contact fields.", "error")
            return render_template("contact.html")
        send_notice(
            f"Contact from {name}",
            f"Email: {email}\n\n{message}",
        )
        flash("Message received. Our crew will reply soon.", "success")
        return redirect(url_for("main.contact"))
    return render_template("contact.html")
