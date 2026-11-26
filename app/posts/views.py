from flask import render_template, redirect, url_for, flash
from sqlalchemy import select
from app import db
from app.models import User
from app.posts import post_bp
from app.posts.forms import PostForm
from app.posts.models import Post


@post_bp.route('/add_post', methods=['GET', 'POST'])
def add_post():
    form = PostForm()

    authors = db.session.scalars(select(User).order_by(User.id)).all()
    form.author_id.choices = [(author.id, author.username) for author in authors]

    if form.validate_on_submit():
        new_post = Post(
            title=form.title.data,
            content=form.content.data,
            is_active=form.is_active.data,
            posted=form.publish_date.data,
            category=form.category.data,
            user_id=form.author_id.data,
        )
        db.session.add(new_post)
        db.session.commit()
        return redirect(url_for('posts.posts'))

    return render_template('add_post.html', form=form)