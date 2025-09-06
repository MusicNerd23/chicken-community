from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user

from ..extensions import db, limiter
from ..models import MarketplaceListing
from ..forms.marketplace import ListingForm


bp = Blueprint("marketplace", __name__, url_prefix="/marketplace")


@bp.get("")
def index():
    q = request.args.get("q", "").strip()
    query = MarketplaceListing.query.filter_by(is_active=True)
    if q:
        like = f"%{q}%"
        query = query.filter(db.or_(MarketplaceListing.title.ilike(like), MarketplaceListing.description.ilike(like)))
    listings = query.order_by(MarketplaceListing.created_at.desc()).all()
    return render_template("marketplace/index.html", listings=listings, q=q)


@bp.route("/new", methods=["GET", "POST"])
@login_required
@limiter.limit("10/minute")
def new():
    form = ListingForm()
    if form.validate_on_submit():
        listing = MarketplaceListing(
            seller_id=current_user.id,
            title=form.title.data,
            description=form.description.data,
            category=form.category.data or None,
            price=form.price.data or None,
            location=form.location.data or None,
            images=form.images.data or None,
            contact_method=form.contact_method.data or None,
        )
        db.session.add(listing)
        db.session.commit()
        flash("Listing created", "success")
        return redirect(url_for("marketplace.detail", listing_id=listing.id))
    return render_template("marketplace/new.html", form=form)


@bp.get("/<int:listing_id>")
def detail(listing_id):
    listing = MarketplaceListing.query.get_or_404(listing_id)
    return render_template("marketplace/detail.html", listing=listing)

