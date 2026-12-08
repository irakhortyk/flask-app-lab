from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, BooleanField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError
from flask_login import current_user
from sqlalchemy import select
from app import db
from app.models import User


class RegistrationForm(FlaskForm):
    username = StringField("Ім'я користувача", validators=[DataRequired(), Length(min=3, max=64)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Пароль", validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField("Підтвердіть пароль", validators=[DataRequired(), EqualTo("password")])
    submit = SubmitField("Зареєструватися")

    def validate_username(self, username):
        user = db.session.scalars(select(User).where(User.username == username.data)).first()
        if user:
            raise ValidationError("Це ім'я користувача вже зайняте.")

    def validate_email(self, email):
        user = db.session.scalars(select(User).where(User.email == email.data)).first()
        if user:
            raise ValidationError("Цей email вже зареєстрований.")


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Пароль", validators=[DataRequired()])
    remember = BooleanField("Запам'ятати мене")
    submit = SubmitField("Увійти")


class UpdateProfileForm(FlaskForm):
    username = StringField("Ім'я користувача", validators=[DataRequired(), Length(min=3, max=64)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    bio = TextAreaField("Про себе (Bio)", validators=[Length(max=500)])
    avatar = FileField("Оновити аватар", validators=[FileAllowed(["jpg", "jpeg", "png", "webp"], "Тільки зображення!")])
    submit = SubmitField("Зберегти зміни")

    def validate_username(self, username):
        if username.data != current_user.username:
            user = db.session.scalars(select(User).where(User.username == username.data)).first()
            if user:
                raise ValidationError("Це ім'я користувача вже зайняте.")

    def validate_email(self, email):
        if email.data != current_user.email:
            user = db.session.scalars(select(User).where(User.email == email.data)).first()
            if user:
                raise ValidationError("Цей email вже використовується.")