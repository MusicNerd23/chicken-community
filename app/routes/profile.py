from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user

from ..extensions import db
from ..forms.profile import ProfileForm


bp = Blueprint("profile", __name__, url_prefix="/profile")


@bp.route("/edit", methods=["GET", "POST"])
@login_required
def edit():
    form = ProfileForm(obj=current_user)
    if form.validate_on_submit():
        current_user.bio = form.bio.data
        current_user.is_public_profile = bool(form.is_public_profile.data)
        current_user.avatar_url = form.avatar_url.data or None
        db.session.commit()
        flash("Profile updated", "success")
        return redirect(url_for("profile.edit"))
    return render_template("profile/edit.html", form=form)
