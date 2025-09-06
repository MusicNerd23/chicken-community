from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user

from ..extensions import db
from ..models import BlogPost, slugify
from ..forms.blog import BlogPostForm
from ..utils.security import role_required


bp = Blueprint("blog", __name__, url_prefix="/blog")


@bp.get("")
def index():
    posts = (
        BlogPost.query.filter_by(status="published")
        .order_by(BlogPost.published_at.desc())
        .all()
    )
    return render_template("blog/index.html", posts=posts)


@bp.get("/<slug>")
def post(slug):
    post = BlogPost.query.filter_by(slug=slug, status="published").first_or_404()
    return render_template("blog/post.html", post=post)


@bp.route("/new", methods=["GET", "POST"])
@login_required
@role_required("blog_author")
def new():
    form = BlogPostForm()
    if form.validate_on_submit():
        slug_base = slugify(form.title.data)
        slug = slug_base
        i = 1
        while BlogPost.query.filter_by(slug=slug).first():
            i += 1
            slug = f"{slug_base}-{i}"
        post = BlogPost(
            author_id=current_user.id,
            title=form.title.data,
            body=form.body.data,
            hero_image_url=form.hero_image_url.data or None,
            meta_description=form.meta_description.data or None,
            slug=slug,
            status="draft",
        )
        db.session.add(post)
        db.session.commit()
        flash("Draft saved", "success")
        return redirect(url_for("blog.edit", post_id=post.id))
    return render_template("blog/edit.html", form=form, mode="new")


@bp.route("/<int:post_id>/edit", methods=["GET", "POST"])
@login_required
@role_required("blog_author")
def edit(post_id):
    post = BlogPost.query.get_or_404(post_id)
    if post.author_id != current_user.id and not current_user.has_role("admin"):
        abort(403)
    form = BlogPostForm(obj=post)
    if form.validate_on_submit():
        post.title = form.title.data
        post.body = form.body.data
        post.hero_image_url = form.hero_image_url.data or None
        post.meta_description = form.meta_description.data or None
        db.session.commit()
        flash("Draft updated", "success")
        return redirect(url_for("blog.edit", post_id=post.id))
    return render_template("blog/edit.html", form=form, mode="edit", post=post)


@bp.post("/<int:post_id>/publish")
@login_required
@role_required("admin")
def publish(post_id):
    post = BlogPost.query.get_or_404(post_id)
    post.status = "published"
    post.published_at = datetime.utcnow()
    db.session.commit()
    flash("Post published", "success")
    return redirect(url_for("blog.post", slug=post.slug))

