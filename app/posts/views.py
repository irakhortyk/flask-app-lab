from flask import render_template, redirect, url_for, flash
from sqlalchemy import select
from app import db
from app.models import User
from app.posts import post_bp
from app.posts.forms import PostForm
from app.posts.models import Post, Tag


@post_bp.route("/")
@post_bp.route("/posts")
def all_posts():
    posts = db.session.scalars(select(Post).order_by(Post.id.desc())).all()
    return render_template("posts.html", posts=posts)


@post_bp.route("/<int:id>")
def detail_post(id):
    post = db.session.get(Post, id)
    if not post:
        flash("Post not found", "danger")
        return redirect(url_for("posts.all_posts"))
    return render_template("detail_post.html", post=post)


@post_bp.route("/create", methods=["GET", "POST"])
@post_bp.route("/add_post", methods=["GET", "POST"])
def create_post():
    form = PostForm()

    authors = db.session.scalars(select(User).order_by(User.id)).all()
    form.author_id.choices = [(author.id, author.username) for author in authors]

    all_tags = db.session.scalars(select(Tag).order_by(Tag.id)).all()
    form.tags.choices = [(tag.id, tag.name) for tag in all_tags]

    if form.validate_on_submit():
        selected_tags = db.session.scalars(
            select(Tag).where(Tag.id.in_(form.tags.data))
        ).all()

        new_post = Post(
            title=form.title.data,
            content=form.content.data,
            is_active=form.is_active.data,
            posted=form.publish_date.data,
            category=form.category.data,
            user_id=form.author_id.data,
            tags=selected_tags,
        )
        db.session.add(new_post)
        db.session.commit()
        flash("Post created successfully!", "success")
        return redirect(url_for("posts.all_posts"))

    return render_template("add_post.html", form=form)


@post_bp.route("/<int:id>/update", methods=["GET", "POST"])
def update_post(id):
    post = db.session.get(Post, id)
    if not post:
        return redirect(url_for("posts.all_posts"))

    form = PostForm(obj=post)
    authors = db.session.scalars(select(User).order_by(User.id)).all()
    form.author_id.choices = [(author.id, author.username) for author in authors]

    all_tags = db.session.scalars(select(Tag).order_by(Tag.id)).all()
    form.tags.choices = [(tag.id, tag.name) for tag in all_tags]

    if form.validate_on_submit():
        post.title = form.title.data
        post.content = form.content.data
        post.is_active = form.is_active.data
        post.posted = form.publish_date.data
        post.category = form.category.data
        post.user_id = form.author_id.data
        post.tags = db.session.scalars(
            select(Tag).where(Tag.id.in_(form.tags.data))
        ).all()
        db.session.commit()
        flash("Post updated!", "success")
        return redirect(url_for("posts.detail_post", id=post.id))

    form.publish_date.data = post.posted
    form.author_id.data = post.user_id
    form.tags.data = [tag.id for tag in post.tags]
    return render_template("add_post.html", form=form, title="Update Post")


@post_bp.route("/<int:id>/delete")
def delete_post(id):
    post = db.session.get(Post, id)
    if post:
        db.session.delete(post)
        db.session.commit()
        flash("Post deleted!", "info")
    return redirect(url_for("posts.all_posts"))