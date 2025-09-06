import os
import click
from app import create_app
from app.extensions import db
from app.models import User, Channel, SponsoredPost, BlogPost, MarketplaceListing

app = create_app()

if __name__ == "__main__":
    # For local dev convenience
    app.run(debug=True)


@app.cli.command("seed")
def seed_command():
    """Seed initial data (admin user). Idempotent."""
    admin_email = os.getenv("ADMIN_EMAIL")
    admin_password = os.getenv("ADMIN_PASSWORD")
    if not admin_email or not admin_password:
        click.echo("Set ADMIN_EMAIL and ADMIN_PASSWORD in your env before seeding.")
        return
    with app.app_context():
        # Admin user (ensure blog_author role too)
        existing = User.query.filter_by(email=admin_email.lower()).first()
        if not existing:
            user = User(email=admin_email.lower(), username="admin", roles="admin,member,blog_author")
            user.set_password(admin_password)
            db.session.add(user)
            click.echo("Seeded admin user.")
        else:
            roles = set((existing.roles or "").split(","))
            if "blog_author" not in roles:
                roles.add("blog_author")
                existing.roles = ",".join(sorted(r for r in roles if r))
                click.echo("Updated admin roles to include blog_author.")

        # Channels
        defaults = [
            ("Q&A", "qna", "Questions and answers about chicken care"),
            ("Stories", "stories", "Share your experiences and flock updates"),
            ("Marketplace", "marketplace", "Free listings for buying/selling/trading")
        ]
        for name, slug, desc in defaults:
            if not Channel.query.filter_by(slug=slug).first():
                db.session.add(Channel(name=name, slug=slug, description=desc))
        # Sponsored post
        if not SponsoredPost.query.first():
            db.session.add(SponsoredPost(
                title="Premium Feed — Healthy Chickens Start Here",
                body="Try our all-natural chicken feed. Strong shells, happy hens.",
                image_url=None,
                link_url="https://example.com/feed",
                position_hint=1,
                is_active=True,
            ))
            click.echo("Seeded a sponsored post.")

        # Sample blog draft by admin
        admin_user = User.query.filter(User.roles.contains("admin")).first()
        if admin_user and not BlogPost.query.first():
            db.session.add(BlogPost(
                author_id=admin_user.id,
                title="Welcome to the Chicken Community Blog",
                body="This is a draft. Edit and publish from the blog editor.",
                slug="welcome-to-the-chicken-community-blog",
                status="draft",
                meta_description="Our new blog shares tips and stories for chicken keepers.",
            ))
            click.echo("Seeded a sample blog draft.")

        # Sample marketplace listing
        if admin_user and not MarketplaceListing.query.first():
            db.session.add(MarketplaceListing(
                seller_id=admin_user.id,
                title="Free Chicken Coop (Pickup Only)",
                description="Used coop in good shape, fits 4-6 hens.",
                category="Coops",
                price="$0",
                location="Springfield",
                images="",
                contact_method="DM me",
            ))
            click.echo("Seeded a sample marketplace listing.")

        # Sample users
        demo = User.query.filter_by(email="demo@example.com").first()
        if not demo:
            demo = User(email="demo@example.com", username="demo", roles="member")
            demo.set_password("password123")
            demo.avatar_url = "https://i.pravatar.cc/80?img=12"
            db.session.add(demo)
            click.echo("Seeded demo user.")

        alice = User.query.filter_by(email="alice@example.com").first()
        if not alice:
            alice = User(email="alice@example.com", username="alice", roles="member")
            alice.set_password("password123")
            alice.avatar_url = "https://i.pravatar.cc/80?img=32"
            db.session.add(alice)
            click.echo("Seeded alice user.")

        db.session.commit()

        # Sample posts with images/comments/likes
        from app.models import Post, Comment, Like
        qna = Channel.query.filter_by(slug="qna").first()
        if qna and not Post.query.filter_by(channel_id=qna.id).first():
            p1 = Post(
                author_id=demo.id,
                channel_id=qna.id,
                title="How often should I clean the coop?",
                body="New keeper here! What's a good schedule for cleaning?",
                images="https://images.unsplash.com/photo-1601758124279-9fbb67d3c0dc?auto=format&fit=crop&w=800&q=60",
                slug="qna-clean-coop",
            )
            p2 = Post(
                author_id=alice.id,
                channel_id=qna.id,
                title="Best feeders for reducing waste?",
                body="Looking for recommendations that keep the run tidy.",
                images="",
                slug="qna-best-feeders",
            )
            db.session.add_all([p1, p2])
            db.session.commit()

            c1 = Comment(post_id=p1.id, author_id=admin_user.id if admin_user else demo.id, body="Weekly spot clean, deep clean monthly works for me!")
            c2 = Comment(post_id=p1.id, author_id=alice.id, body="Agree — vinegar + hot water helps a lot.")
            db.session.add_all([c1, c2])
            db.session.commit()

            # Likes
            if not Like.query.filter_by(post_id=p1.id, user_id=alice.id).first():
                db.session.add(Like(post_id=p1.id, user_id=alice.id))
            if not Like.query.filter_by(post_id=p1.id, user_id=demo.id).first():
                db.session.add(Like(post_id=p1.id, user_id=demo.id))
            db.session.commit()

        click.echo("Seeded demo content for channels (if missing).")

        # Stories channel demo posts
        stories = Channel.query.filter_by(slug="stories").first()
        if stories and not Post.query.filter_by(channel_id=stories.id).first():
            s1 = Post(
                author_id=alice.id,
                channel_id=stories.id,
                title="Meet Pepper, our friendliest hen",
                body="Pepper follows me around the yard. Such a sweetheart!",
                images="https://images.unsplash.com/photo-1518791841217-8f162f1e1131?auto=format&fit=crop&w=800&q=60",
                slug="stories-meet-pepper",
            )
            s2 = Post(
                author_id=demo.id,
                channel_id=stories.id,
                title="First egg!",
                body="We found our first egg today. Kids are thrilled!",
                images="https://images.unsplash.com/photo-1517959105821-eaf2591984b8?auto=format&fit=crop&w=800&q=60",
                slug="stories-first-egg",
            )
            db.session.add_all([s1, s2])
            db.session.commit()
            click.echo("Seeded demo Stories posts.")
