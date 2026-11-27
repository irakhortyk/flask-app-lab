import unittest
from sqlalchemy import select
from app import create_app, db
from app.models import User


class AuthTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config.update(
            TESTING=True,
            SQLALCHEMY_DATABASE_URI="sqlite:///:memory:",
            WTF_CSRF_ENABLED=False,
        )
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_register_and_login_pages_load(self):
        res_reg = self.client.get("/users/register")
        self.assertEqual(res_reg.status_code, 200)
        self.assertIn("Реєстрація".encode("utf-8"), res_reg.data)

        res_login = self.client.get("/users/login")
        self.assertEqual(res_login.status_code, 200)
        self.assertIn("ВХІД".encode("utf-8"), res_login.data)

    def test_user_registration_saves_to_db(self):
        response = self.client.post(
            "/users/register",
            data={
                "username": "testuser",
                "email": "testuser@example.com",
                "password": "password123",
                "confirm_password": "password123",
            },
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)

        user = db.session.scalars(
            select(User).where(User.email == "testuser@example.com")
        ).first()
        self.assertIsNotNone(user)
        self.assertEqual(user.username, "testuser")
        self.assertTrue(user.check_password("password123"))

    def test_user_login_and_logout(self):
        user = User(username="loginuser", email="login@example.com")
        user.hash_password("mypassword")
        db.session.add(user)
        db.session.commit()

        login_res = self.client.post(
            "/users/login",
            data={"email": "login@example.com", "password": "mypassword"},
            follow_redirects=True,
        )
        self.assertEqual(login_res.status_code, 200)
        self.assertIn(b"Welcome, loginuser!", login_res.data)

        logout_res = self.client.get("/users/logout", follow_redirects=True)
        self.assertEqual(logout_res.status_code, 200)
        self.assertIn(b"You have successfully logged out.", logout_res.data)


if __name__ == "__main__":
    unittest.main()