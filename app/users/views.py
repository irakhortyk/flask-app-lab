from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from sqlalchemy import select
from app import db, bcrypt
from app.models import User
from app.posts.models import Post
from app.users.forms import RegistrationForm, LoginForm, UpdateProfileForm
from app.utils import save_picture

users_bp = Blueprint("users", __name__, template_folder="templates")


@users_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("users.account"))
    form = RegistrationForm()
    if form.validate_on_submit():
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode("utf-8")
        user = User(username=form.username.data, email=form.email.data, password=hashed_password)
        db.session.add(user)
        db.session.commit()
        flash("Акаунт створено! Тепер увійдіть.", "success")
        return redirect(url_for("users.login"))
    return render_template("register.html", form=form)


@users_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("users.account"))
    form = LoginForm()
    if form.validate_on_submit():
        user = db.session.scalars(select(User).where(User.email == form.email.data)).first()
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            next_page = request.args.get("next")
            return redirect(next_page) if next_page else redirect(url_for("users.user_profile", username=user.username))
        flash("Невірний email або пароль.", "danger")
    return render_template("login.html", form=form)


@users_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("users.login"))


@users_bp.route("/account")
@login_required
def account():
    return redirect(url_for("users.user_profile", username=current_user.username))


@users_bp.route("/profile/<username>")
@login_required
def user_profile(username):
    user = db.session.scalars(select(User).where(User.username == username)).first_or_404()
    page = request.args.get("page", 1, type=int)
    posts_pagination = db.paginate(
        select(Post).where(Post.user_id == user.id).order_by(Post.posted.desc()),
        page=page,
        per_page=5,
    )
    return render_template("profile.html", user=user, posts=posts_pagination)


@users_bp.route("/account/edit", methods=["GET", "POST"])
@login_required
def edit_profile():
    form = UpdateProfileForm()
    if form.validate_on_submit():
        if form.avatar.data:
            current_user.avatar = save_picture(form.avatar.data, "avatars", (300, 300))
        current_user.username = form.username.data
        current_user.email = form.email.data
        current_user.bio = form.bio.data
        db.session.commit()
        flash("Профіль оновлено!", "success")
        return redirect(url_for("users.user_profile", username=current_user.username))
    elif request.method == "GET":
        form.username.data = current_user.username
        form.email.data = current_user.email
        form.bio.data = current_user.bio
    return render_template("edit_profile.html", form=form)


@users_bp.route("/follow/<username>", methods=["POST"])
@login_required
def follow(username):
    user = db.session.scalars(select(User).where(User.username == username)).first_or_404()
    if user != current_user:
        current_user.follow(user)
        db.session.commit()
        flash(f"Ви підписалися на @{username}.", "success")
    return redirect(request.referrer or url_for("users.user_profile", username=username))


@users_bp.route("/unfollow/<username>", methods=["POST"])
@login_required
def unfollow(username):
    user = db.session.scalars(select(User).where(User.username == username)).first_or_404()
    current_user.unfollow(user)
    db.session.commit()
    flash(f"Ви відписалися від @{username}.", "info")
    return redirect(request.referrer or url_for("users.user_profile", username=username))


@users_bp.route("/users")
@login_required
def users_list():
    users = db.session.scalars(select(User).order_by(User.id)).all()
    return render_template("users_list.html", users=users)