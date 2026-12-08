from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from sqlalchemy import select, or_
from app import db
from app.models import User
from app.posts.models import Post, PostLike
from app.posts.forms import PostForm
from app.utils import save_picture

post_bp = Blueprint("posts", __name__, template_folder="templates")


@post_bp.route("/posts")
def all_posts():
    page = request.args.get("page", 1, type=int)
    feed_type = request.args.get("feed", "all")
    query_str = request.args.get("q", "").strip()

    stmt = select(Post).where(Post.is_active == True).order_by(Post.posted.desc())

    if feed_type == "following" and current_user.is_authenticated:
        followed_ids = [u.id for u in current_user.following] + [current_user.id]
        stmt = stmt.where(Post.user_id.in_(followed_ids))

    found_users = []
    if query_str:
        pattern = f"%{query_str}%"
        stmt = stmt.where(or_(Post.title.ilike(pattern), Post.content.ilike(pattern)))
        found_users = db.session.scalars(
            select(User).where(or_(User.username.ilike(pattern), User.bio.ilike(pattern))).limit(10)
        ).all()

    posts_pagination = db.paginate(stmt, page=page, per_page=6)
    return render_template(
        "posts/all_posts.html",
        posts=posts_pagination,
        feed_type=feed_type,
        query_str=query_str,
        found_users=found_users,
    )


@post_bp.route("/posts/create", methods=["GET", "POST"])
@login_required
def create_post():
    form = PostForm()
    if form.validate_on_submit():
        image_filename = None
        if form.image.data:
            image_filename = save_picture(form.image.data, "posts", (1000, 1000))

        post = Post(
            title=form.title.data.strip(),
            content=form.content.data.strip(),
            image=image_filename,
            user_id=current_user.id,
        )
        db.session.add(post)
        db.session.commit()
        flash("Публікацію створено!", "success")
        return redirect(url_for("posts.all_posts"))
    return render_template("posts/create_post.html", form=form)


@post_bp.route("/api/posts/<int:post_id>/like", methods=["POST"])
@login_required
def toggle_like(post_id):
    post = db.session.get(Post, post_id)
    if not post:
        return jsonify({"error": "Post not found"}), 404

    existing_like = db.session.scalars(
        select(PostLike).where(PostLike.post_id == post_id, PostLike.user_id == current_user.id)
    ).first()

    if existing_like:
        db.session.delete(existing_like)
        liked = False
    else:
        db.session.add(PostLike(user_id=current_user.id, post_id=post_id))
        liked = True

    db.session.commit()
    return jsonify({"liked": liked, "likes_count": len(post.likes)}), 200