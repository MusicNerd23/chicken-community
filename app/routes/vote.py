from flask import Blueprint, redirect, request, url_for, flash
from flask_login import login_required, current_user

from ..extensions import db, limiter
from ..models import Vote, Post, Comment


bp = Blueprint("vote", __name__, url_prefix="/vote")


def _toggle_vote(target_type: str, target_id: int, value: int):
    v = Vote.query.filter_by(target_type=target_type, target_id=target_id, user_id=current_user.id).first()
    if v:
        if v.value == value:
            db.session.delete(v)
        else:
            v.value = value
    else:
        db.session.add(Vote(target_type=target_type, target_id=target_id, user_id=current_user.id, value=value))
    db.session.commit()


@bp.post("/post/<int:post_id>/up")
@login_required
@limiter.limit("30/minute")
def upvote_post(post_id):
    Post.query.get_or_404(post_id)
    _toggle_vote("post", post_id, 1)
    flash("Vote updated", "info")
    return redirect(request.referrer or url_for("home.index"))


@bp.post("/post/<int:post_id>/down")
@login_required
@limiter.limit("30/minute")
def downvote_post(post_id):
    Post.query.get_or_404(post_id)
    _toggle_vote("post", post_id, -1)
    flash("Vote updated", "info")
    return redirect(request.referrer or url_for("home.index"))


@bp.post("/comment/<int:comment_id>/up")
@login_required
@limiter.limit("30/minute")
def upvote_comment(comment_id):
    Comment.query.get_or_404(comment_id)
    _toggle_vote("comment", comment_id, 1)
    flash("Vote updated", "info")
    return redirect(request.referrer or url_for("home.index"))


@bp.post("/comment/<int:comment_id>/down")
@login_required
@limiter.limit("30/minute")
def downvote_comment(comment_id):
    Comment.query.get_or_404(comment_id)
    _toggle_vote("comment", comment_id, -1)
    flash("Vote updated", "info")
    return redirect(request.referrer or url_for("home.index"))

