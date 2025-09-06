from flask import Blueprint, redirect, url_for, flash, request
from flask_login import login_required, current_user

from ..extensions import db, limiter
from ..models import Post, Comment, Report
from ..forms.report import ReportForm


bp = Blueprint("report", __name__, url_prefix="/reports")


@bp.route("/post/<int:post_id>", methods=["POST"])
@login_required
@limiter.limit("5/minute")
def report_post(post_id):
    form = ReportForm()
    post = Post.query.get_or_404(post_id)
    if form.validate_on_submit():
        r = Report(
            reporter_id=current_user.id,
            target_type="post",
            target_id=post.id,
            reason=form.reason.data,
        )
        db.session.add(r)
        db.session.commit()
        flash("Report submitted. Thank you.", "success")
    else:
        flash("Please provide a reason.", "error")
    return redirect(request.referrer or url_for("channel.post_detail", slug=post.channel.slug, post_slug=post.slug))


@bp.route("/comment/<int:comment_id>", methods=["POST"])
@login_required
@limiter.limit("5/minute")
def report_comment(comment_id):
    form = ReportForm()
    c = Comment.query.get_or_404(comment_id)
    if form.validate_on_submit():
        r = Report(
            reporter_id=current_user.id,
            target_type="comment",
            target_id=c.id,
            reason=form.reason.data,
        )
        db.session.add(r)
        db.session.commit()
        flash("Report submitted. Thank you.", "success")
    else:
        flash("Please provide a reason.", "error")
    return redirect(request.referrer or url_for("channel.post_detail", slug=c.post.channel.slug, post_slug=c.post.slug))

