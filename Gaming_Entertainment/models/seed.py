from extensions import db
from models.package import Package
from models.user import User


PACKAGES = [
    {
        "title": "PC Arena Battle Pass",
        "slug": "pc-arena-battle-pass",
        "category": "PC",
        "price": 799,
        "duration_hours": 2,
        "max_players": 4,
        "featured": True,
        "image_url": "https://images.unsplash.com/photo-1542751371-adc38448a05e?auto=format&fit=crop&w=1400&q=80",
        "description": "High-refresh esports PCs, premium peripherals, and ranked-ready titles. Perfect for squads who want a competitive 2-hour session.",
    },
    {
        "title": "PlayStation Lounge",
        "slug": "playstation-lounge",
        "category": "Console",
        "price": 699,
        "duration_hours": 2,
        "max_players": 4,
        "featured": True,
        "image_url": "https://images.unsplash.com/photo-1606144042614-b2417e99c4e3?auto=format&fit=crop&w=1400&q=80",
        "description": "4K OLED screens, DualSense controllers, and a private lounge for FIFA, GTA, and co-op adventures.",
    },
    {
        "title": "VR Immersion Lab",
        "slug": "vr-immersion-lab",
        "category": "VR",
        "price": 1299,
        "duration_hours": 1,
        "max_players": 2,
        "featured": True,
        "image_url": "https://images.unsplash.com/photo-1622979135225-d2ba269cf1ac?auto=format&fit=crop&w=1400&q=80",
        "description": "Standalone and PC VR rigs with guided onboarding. Beat saber, horror, racing, and social worlds.",
    },
    {
        "title": "Arcade Night Pass",
        "slug": "arcade-night-pass",
        "category": "Arcade",
        "price": 499,
        "duration_hours": 3,
        "max_players": 6,
        "featured": False,
        "image_url": "https://images.unsplash.com/photo-1511512578047-dfb367046420?auto=format&fit=crop&w=1400&q=80",
        "description": "Classic cabinets, racing pods, and redemption games. Bring friends and play until the neon fades.",
    },
    {
        "title": "Birthday Boss Battle",
        "slug": "birthday-boss-battle",
        "category": "Party",
        "price": 4999,
        "duration_hours": 3,
        "max_players": 12,
        "featured": True,
        "image_url": "https://images.unsplash.com/photo-1511882150382-421056c89033?auto=format&fit=crop&w=1400&q=80",
        "description": "Private hall, cake table, host, and mixed-station gameplay. The signature party package for celebrations.",
    },
    {
        "title": "Tournament Night",
        "slug": "tournament-night",
        "category": "Esports",
        "price": 999,
        "duration_hours": 4,
        "max_players": 8,
        "featured": False,
        "image_url": "https://images.unsplash.com/photo-1542751110-97427bbecf20?auto=format&fit=crop&w=1400&q=80",
        "description": "Bracket play, live overlay, and prize pool eligibility. Weekly Valorant, BGMI, and FIFA cups.",
    },
]


def seed_data() -> None:
    if User.query.filter_by(email="admin@playarena.com").first() is None:
        admin = User(
            name="Arena Admin",
            email="admin@playarena.com",
            phone="9999900000",
            is_admin=True,
        )
        admin.set_password("Admin@123")
        db.session.add(admin)

    if Package.query.count() == 0:
        for item in PACKAGES:
            db.session.add(Package(**item))

    db.session.commit()
