import pytest
from app import create_app, db
from app.models import User


@pytest.fixture
def app():
    app = create_app()
    app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "WTF_CSRF_ENABLED": False,
    })

    with app.app_context():
        db.create_all()

        user1 = User(username="alice", email="alice@example.com")
        user1.set_password("password123")

        user2 = User(username="bob", email="bob@example.com")
        user2.set_password("password123")

        db.session.add_all([user1, user2])
        db.session.commit()

        yield app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def auth_client(client):
    """Клієнт, уже авторизований під користувачем alice."""
    client.post(
        "/login",
        data={"email": "alice@example.com", "password": "password123"},
        follow_redirects=True,
    )
    return client