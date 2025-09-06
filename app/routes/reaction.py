from flask import Blueprint, redirect, request, url_for, flash
from flask_login import login_required, current_user

from ..extensions import db, limiter
from ..models import Reaction, Post


bp = Blueprint("reaction", __name__, url_prefix="/react")


@bp.post("/post/<int:post_id>/<string:rtype>")
@login_required
@limiter.limit("60/minute")
def react_post(post_id, rtype):
    rtype = rtype.lower()
    if rtype not in {"like", "love", "haha", "wow", "sad", "angry"}:
        flash("Unknown reaction", "error")
        return redirect(request.referrer or url_for("home.index"))
    Post.query.get_or_404(post_id)
    existing = Reaction.query.filter_by(post_id=post_id, user_id=current_user.id).first()
    if existing:
        if existing.type == rtype:
            db.session.delete(existing)
        else:
            existing.type = rtype
    else:
        db.session.add(Reaction(post_id=post_id, user_id=current_user.id, type=rtype))
    db.session.commit()
    flash("Reaction updated", "info")
    return redirect(request.referrer or url_for("home.index"))

