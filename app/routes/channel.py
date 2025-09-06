from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user

from ..extensions import db, limiter
from ..services.storage import save_uploaded_images
from ..models import Channel, Post, Comment, Like, SponsoredPost, slugify
from ..forms.post import PostForm, CommentForm


bp = Blueprint("channel", __name__, url_prefix="/channels")


@bp.get("")
def list_channels():
    channels = Channel.query.filter_by(is_active=True).order_by(Channel.name.asc()).all()
    return render_template("channel/list.html", channels=channels)


@bp.route("/<slug>", methods=["GET", "POST"])
@limiter.limit("15/minute")
def channel_detail(slug):
    channel = Channel.query.filter_by(slug=slug, is_active=True).first_or_404()
    form = PostForm()
    q = request.args.get("q", "").strip()
    content_type = request.args.get("type", "all").lower()
    page = max(1, int(request.args.get("page", 1)))
    per_page = 10
    query = Post.query.filter_by(channel_id=channel.id, is_published=True)
    if q:
        like = f"%{q}%"
        query = query.filter(db.or_(Post.title.ilike(like), Post.body.ilike(like)))
    if content_type == "media":
        query = query.filter(db.and_(Post.images.isnot(None), Post.images != ""))
    # Basic sort handling (hot/new default)
    sort = request.args.get("sort", "hot")
    if sort in ("hot", "new", "top"):
        query = query.order_by(Post.created_at.desc())
    posts = query.limit(per_page).offset((page - 1) * per_page).all()

    if form.validate_on_submit():
        if not current_user.is_authenticated:
            flash("Please log in to post.", "error")
            return redirect(url_for("auth.login", next=request.path))
        post = Post(
            author_id=current_user.id,
            channel_id=channel.id,
            title=form.title.data,
            body=form.body.data,
            images=form.images.data or None,
            slug=slugify(f"{channel.slug}-{form.title.data}-{int(Post.query.count())+1}")[:220],
        )
        # Save uploaded images securely
        uploaded = save_uploaded_images(form.upload_images.data or [])
        urls = []
        if form.images.data:
            urls.extend([u.strip() for u in (form.images.data or '').split(',') if u.strip()])
        if uploaded:
            urls.extend(uploaded)
        post.images = ",".join(urls) if urls else None
        db.session.add(post)
        db.session.commit()
        flash("Post created", "success")
        return redirect(url_for("channel.post_detail", slug=channel.slug, post_slug=post.slug))

    sponsored = SponsoredPost.query.filter_by(is_active=True).order_by(SponsoredPost.position_hint.asc(), SponsoredPost.created_at.desc()).first()
    return render_template("channel/detail.html", channel=channel, posts=posts, form=form, q=q, page=page, sponsored=sponsored)


@bp.route("/<slug>/<post_slug>", methods=["GET", "POST"])
@limiter.limit("15/minute")
def post_detail(slug, post_slug):
    channel = Channel.query.filter_by(slug=slug, is_active=True).first_or_404()
    post = Post.query.filter_by(channel_id=channel.id, slug=post_slug).first_or_404()
    form = CommentForm()
    if form.validate_on_submit():
        if not current_user.is_authenticated:
            flash("Please log in to comment.", "error")
            return redirect(url_for("auth.login", next=request.path))
        comment = Comment(post_id=post.id, author_id=current_user.id, body=form.body.data)
        db.session.add(comment)
        db.session.commit()
        flash("Comment added", "success")
        return redirect(request.path)
    # Build nested comments tree (depth-first)
    comments = post.comments
    nodes = {c.id: {"c": c, "children": []} for c in comments}
    roots = []
    for c in comments:
        if c.parent_id and c.parent_id in nodes:
            nodes[c.parent_id]["children"].append(nodes[c.id])
        else:
            roots.append(nodes[c.id])
    return render_template("channel/post.html", channel=channel, post=post, form=form, comment_tree=roots)


@bp.post("/<slug>/<post_slug>/like")
@login_required
def like_post(slug, post_slug):
    channel = Channel.query.filter_by(slug=slug, is_active=True).first_or_404()
    post = Post.query.filter_by(channel_id=channel.id, slug=post_slug).first_or_404()
    existing = Like.query.filter_by(post_id=post.id, user_id=current_user.id).first()
    if existing:
        db.session.delete(existing)
        db.session.commit()
        flash("Like removed", "info")
    else:
        like = Like(post_id=post.id, user_id=current_user.id)
        db.session.add(like)
        db.session.commit()
        flash("Liked", "success")
    return redirect(url_for("channel.post_detail", slug=slug, post_slug=post_slug))
