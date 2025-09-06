from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required

from ..extensions import db
from ..models import Report, Post, Comment, User
from ..forms.admin import ResolveReportForm
from ..utils.security import role_required


bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.get("/reports")
@login_required
@role_required("admin")
def reports():
    open_reports = Report.query.filter_by(status="open").order_by(Report.created_at.desc()).all()
    return render_template("admin/reports.html", reports=open_reports)


@bp.route("/reports/<int:report_id>", methods=["GET", "POST"])
@login_required
@role_required("admin")
def report_detail(report_id):
    r = Report.query.get_or_404(report_id)
    target = None
    if r.target_type == "post":
        target = Post.query.get(r.target_id)
    elif r.target_type == "comment":
        target = Comment.query.get(r.target_id)
    form = ResolveReportForm()
    if form.validate_on_submit():
        r.status = "resolved"
        r.resolution_note = form.resolution_note.data
        # For simplicity, set resolver to first admin user, or None if missing
        admin_user = User.query.filter(User.roles.contains("admin")).first()
        if admin_user:
            r.resolved_by = admin_user.id
        db.session.commit()
        flash("Report resolved.", "success")
        return redirect(url_for("admin.reports"))
    return render_template("admin/report_detail.html", report=r, target=target, form=form)

