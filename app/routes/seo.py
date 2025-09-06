from flask import Blueprint, Response, url_for

bp = Blueprint("seo", __name__)


@bp.get("/robots.txt")
def robots():
    return Response("User-agent: *\nAllow: /\nSitemap: /sitemap.xml\n", mimetype="text/plain")


@bp.get("/sitemap.xml")
def sitemap():
    # Minimal static sitemap entries; can be extended to query DB
    urls = [
        url_for("home.index", _external=True),
        url_for("channel.list_channels", _external=True),
        url_for("blog.index", _external=True),
        url_for("marketplace.index", _external=True),
    ]
    items = "".join(f"<url><loc>{u}</loc></url>" for u in urls)
    xml = f"<?xml version='1.0' encoding='UTF-8'?><urlset xmlns='http://www.sitemaps.org/schemas/sitemap/0.9'>{items}</urlset>"
    return Response(xml, mimetype="application/xml")

