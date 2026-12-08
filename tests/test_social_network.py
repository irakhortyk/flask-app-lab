import io
from PIL import Image
from sqlalchemy import select
from app import db
from app.models import User
from app.posts.models import Post, PostLike


def create_test_image():
    """Генерує мінімальне валідне PNG-зображення у пам'яті."""
    file = io.BytesIO()
    image = Image.new("RGB", (100, 100), color="pink")
    image.save(file, "PNG")
    file.seek(0)
    return file


def test_registration_and_login(client, app):
    response = client.post(
        "/register",
        data={
            "username": "charlie",
            "email": "charlie@example.com",
            "password": "secretpassword",
            "confirm_password": "secretpassword",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200

    with app.app_context():
        user = db.session.scalars(select(User).where(User.username == "charlie")).first()
        assert user is not None
        assert user.check_password("secretpassword")

    login_resp = client.post(
        "/login",
        data={"email": "charlie@example.com", "password": "secretpassword"},
        follow_redirects=True,
    )
    assert login_resp.status_code == 200
    assert b"@charlie" in login_resp.data


def test_edit_profile_and_avatar_upload(auth_client, app):
    img = create_test_image()
    response = auth_client.post(
        "/account/edit",
        data={
            "username": "alice",
            "email": "alice@example.com",
            "bio": "Розробниця на Python та Flask",
            "avatar": (img, "avatar.png"),
        },
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert response.status_code == 200

    with app.app_context():
        alice = db.session.scalars(select(User).where(User.username == "alice")).first()
        assert alice.bio == "Розробниця на Python та Flask"
        assert alice.avatar != "default.jpg"
        assert alice.avatar.endswith(".png")


def test_follow_and_unfollow_user(auth_client, app):
    resp_follow = auth_client.post("/follow/bob", follow_redirects=True)
    assert resp_follow.status_code == 200

    with app.app_context():
        alice = db.session.scalars(select(User).where(User.username == "alice")).first()
        bob = db.session.scalars(select(User).where(User.username == "bob")).first()
        assert alice.is_following(bob)
        assert len(bob.followers_list) == 1

    resp_unfollow = auth_client.post("/unfollow/bob", follow_redirects=True)
    assert resp_unfollow.status_code == 200

    with app.app_context():
        alice = db.session.scalars(select(User).where(User.username == "alice")).first()
        bob = db.session.scalars(select(User).where(User.username == "bob")).first()
        assert not alice.is_following(bob)
        assert len(bob.followers_list) == 0


def test_create_post_with_image_and_feed_filter(auth_client, app):
    with app.app_context():
        bob = db.session.scalars(select(User).where(User.username == "bob")).first()
        bob_post = Post(title="Пост Боба", content="Контент від Боба", user_id=bob.id)
        db.session.add(bob_post)
        db.session.commit()

    feed_before = auth_client.get("/posts?tab=following")
    assert "Пост Боба".encode("utf-8") not in feed_before.data

    auth_client.post("/follow/bob")

    feed_after = auth_client.get("/posts?tab=following")
    assert "Пост Боба".encode("utf-8") in feed_after.data

    img = create_test_image()
    create_resp = auth_client.post(
        "/posts/create",
        data={
            "title": "Мій перший фотопост",
            "content": "Перевірка завантаження зображення до публікації",
            "image": (img, "post_photo.png"),
        },
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert create_resp.status_code == 200
    assert "Мій перший фотопост".encode("utf-8") in create_resp.data


def test_toggle_like_api(auth_client, app):
    with app.app_context():
        alice = db.session.scalars(select(User).where(User.username == "alice")).first()
        post = Post(title="Пост для лайків", content="Тестуємо AJAX API", user_id=alice.id)
        db.session.add(post)
        db.session.commit()
        post_id = post.id

    like_resp = auth_client.post(f"/api/posts/{post_id}/like")
    assert like_resp.status_code == 200
    data = like_resp.get_json()
    assert data["liked"] is True
    assert data["likes_count"] == 1

    unlike_resp = auth_client.post(f"/api/posts/{post_id}/like")
    assert unlike_resp.status_code == 200
    data2 = unlike_resp.get_json()
    assert data2["liked"] is False
    assert data2["likes_count"] == 0

    with app.app_context():
        likes = db.session.scalars(select(PostLike)).all()
        assert len(likes) == 0


def test_search_posts_and_users(auth_client, app):
    with app.app_context():
        bob = db.session.scalars(select(User).where(User.username == "bob")).first()
        db.session.add(Post(title="УнікальнийЗаголовок123", content="Опис", user_id=bob.id))
        db.session.commit()

    resp_post = auth_client.get("/posts?q=УнікальнийЗаголовок123")
    assert resp_post.status_code == 200
    assert "УнікальнийЗаголовок123".encode("utf-8") in resp_post.data

    resp_user = auth_client.get("/posts?q=bob")
    assert resp_user.status_code == 200
    assert b"@bob" in resp_user.data