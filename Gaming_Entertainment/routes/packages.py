from flask import Blueprint, render_template, request

from models.package import Package

packages_bp = Blueprint("packages", __name__)


@packages_bp.route("/packages")
def list_packages():
    query = Package.query.filter_by(is_active=True)
    category = (request.args.get("category") or "").strip()
    search = (request.args.get("q") or "").strip()
    if category:
        query = query.filter_by(category=category)
    if search:
        like = f"%{search}%"
        query = query.filter(
            Package.title.ilike(like) | Package.description.ilike(like)
        )
    packages = query.order_by(Package.featured.desc(), Package.price.asc()).all()
    categories = [
        row[0]
        for row in Package.query.with_entities(Package.category)
        .filter_by(is_active=True)
        .distinct()
        .all()
    ]
    return render_template(
        "packages.html",
        packages=packages,
        categories=categories,
        selected_category=category,
        search=search,
    )


@packages_bp.route("/packages/<slug>")
def detail(slug):
    package = Package.query.filter_by(slug=slug, is_active=True).first_or_404()
    related = (
        Package.query.filter(
            Package.category == package.category,
            Package.id != package.id,
            Package.is_active.is_(True),
        )
        .limit(3)
        .all()
    )
    return render_template("package_detail.html", package=package, related=related)
