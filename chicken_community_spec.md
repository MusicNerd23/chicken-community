# Chicken Community — Flask + Tailwind PWA (Developer Spec)

You are an expert full-stack engineer **and teacher**. Build an MVP in **phases** so a beginner can review code between steps. Use **Flask (Python)**, **HTML + Tailwind CSS**, and **vanilla JS**. Keep it **production-minded** but **developer-friendly** (SQLite now, easy to upgrade to Postgres/S3 later).

## Teaching Mode (Follow These Rules Throughout)
1. **Explain briefly** after each step what changed and why (2–5 sentences).
2. **Comment non-obvious code** and configs.
3. **Pause for confirmation** before starting each milestone and any destructive change.
4. When something may confuse a beginner, add a one-line hint in the terminal output:  
   `_Hint: Open templates/base.html to see how Tailwind classes are applied._`
5. Output **next steps** after each milestone (clear commands/checklist).

---

## Goals & Vision (for context)
- Public can **read** all content; **sign-up required** to post/comment/like.
- Feeds (like Reddit channels / FB groups): **Q&A**, **Personal Stories**, **Marketplace** (free listings), **Blog** (curated; authors approved by admin).
- **Admin-led moderation**; members can **flag** posts/comments to create a review queue.
- **Profiles**: username, avatar, bio, flock size/breeds, badges; user can choose public/private.
- **Monetization** (later): admin-placed **Sponsored Posts** that blend into feeds tastefully, clearly labeled.
- **PWA** from day one: installable, basic offline shell.
- **SEO-forward**: clean URLs, SSR content, meta tags, sitemap/robots, JSON-LD where applicable.
- **Design**: modern + farm aesthetic (greens/browns), accessible, mobile-first.

---

## Stack & Key Packages
- **Backend:** Flask, SQLAlchemy, Flask-Login, Flask-WTF, Flask-Migrate, Flask-Limiter, python-dotenv
- **DB:** SQLite (dev) with clean swap path to Postgres
- **Frontend:** Jinja2 templates, Tailwind CLI, vanilla JS
- **PWA:** `manifest.json`, `service-worker.js` (cache static assets + shell)
- **Security:** CSRF, password hashing, input validation, simple rate limiting, safe file uploads

> **Later for prod:** Postgres, S3 (images), real email provider for password reset, CI/CD, logging/monitoring, CDN.

---

## Repository Structure (scaffold)
```
chicken-community/
  README.md
  .gitignore
  .env.example
  requirements.txt
  manage.py
  package.json
  tailwind.config.js
  static/
    src/input.css
    css/main.css        # built
    js/app.js
    images/
  app/
    __init__.py
    extensions.py       # db, migrate, login_manager, csrf, limiter
    models.py
    pwa/manifest.json
    pwa/service-worker.js
    routes/
      auth.py
      home.py
      channel.py
      blog.py
      marketplace.py
      profile.py
      admin.py
    forms/
      auth.py
      post.py
      blog.py
      marketplace.py
      admin.py
    services/
      moderation.py
      seo.py
      storage.py        # stub for local/S3
    utils/
      security.py
      filters.py        # jinja filters
    templates/
      base.html
      partials/
        nav.html
        flash.html
      home/index.html
      auth/login.html
      auth/register.html
      profile/edit.html
      channel/list.html
      channel/detail.html
      blog/index.html
      blog/post.html
      marketplace/index.html
      marketplace/detail.html
      admin/dashboard.html
  migrations/           # alembic
```

---

## Environment & Scripts

### Python / Flask
```
python3 -m venv .venv
source .venv/bin/activate           # Windows: .\.venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
flask --app manage.py db init       # first time only
flask --app manage.py db migrate -m "init"
flask --app manage.py db upgrade
flask --app manage.py run
```

### Tailwind
```
npm install -D tailwindcss
npx tailwindcss init
npx tailwindcss -i ./static/src/input.css -o ./static/css/main.css --watch
```

**package.json (add scripts):**
```json
{
  "name": "chicken-community",
  "private": true,
  "scripts": {
    "dev:css": "tailwindcss -i ./static/src/input.css -o ./static/css/main.css --watch",
    "build:css": "tailwindcss -i ./static/src/input.css -o ./static/css/main.css --minify"
  },
  "devDependencies": {
    "tailwindcss": "^3.4.0"
  }
}
```

### Git & GitHub
```
git init
echo -e ".venv/\n__pycache__/\n*.pyc\n.env\nnode_modules/\nstatic/css/main.css\nmigrations/versions/*" >> .gitignore
git add .
git commit -m "chore: initial scaffold"
# Create repo on GitHub, then:
git branch -M main
git remote add origin <YOUR_GITHUB_REPO_URL>
git push -u origin main
```

> _Hint:_ Use feature branches per milestone: `git checkout -b feat/m2-auth`.

---

## Config Files (starter content)

**requirements.txt**
```
flask
flask_sqlalchemy
flask_login
flask_wtf
flask_migrate
flask_limiter
python-dotenv
email-validator
werkzeug
```

**.env.example**
```
FLASK_ENV=development
SECRET_KEY=change-me
DATABASE_URL=sqlite:///app.db
```

**tailwind.config.js**
```js
module.exports = {
  content: ["./templates/**/*.html", "./app/**/*.py", "./static/js/**/*.js"],
  theme: { extend: {} },
  plugins: []
}
```

**static/src/input.css**
```css
@tailwind base;
@tailwind components;
@tailwind utilities;
```

**templates/base.html** (minimal, mobile-first shell)
```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{% block title %}Chicken Community{% endblock %}</title>
  <link rel="manifest" href="{{ url_for('static', filename='../app/pwa/manifest.json') }}">
  <link rel="stylesheet" href="{{ url_for('static', filename='css/main.css') }}">
  <meta name="description" content="{% block meta_description %}{% endblock %}">
  {% block meta %}{% endblock %}
</head>
<body class="min-h-screen bg-stone-50 text-stone-900">
  {% include 'partials/nav.html' %}
  <main class="max-w-5xl mx-auto p-4">
    {% include 'partials/flash.html' %}
    {% block content %}{% endblock %}
  </main>
  <script src="{{ url_for('static', filename='js/app.js') }}"></script>
  <script>
    if ('serviceWorker' in navigator) {
      navigator.serviceWorker.register('/app/pwa/service-worker.js').catch(console.error);
    }
  </script>
</body>
</html>
```

---

## Data Model (SQLAlchemy — propose, then implement)
- **User**(id, email, password_hash, username, avatar_url, bio, flock_size, flock_breeds, is_public_profile, roles, created_at)
- **Channel**(id, name, slug, description, is_active, meta_keywords, meta_description, created_at)
- **Tag**(id, name, slug)
- **Post**(id, author_id, channel_id, title, body, slug, is_published, meta_keywords, meta_description, created_at, updated_at)
- **PostTag**(post_id, tag_id)
- **Comment**(id, post_id, author_id, body, created_at, updated_at)
- **Like**(id, post_id, user_id, created_at)
- **Report**(id, reporter_id, target_type, target_id, reason, status, created_at, resolved_by, resolution_note)
- **BlogPost**(id, author_id, title, body, slug, hero_image_url, status, published_at, meta_keywords, meta_description)
- **MarketplaceListing**(id, seller_id, title, description, category, price, location, images, contact_method, is_active, created_at)
- **SponsoredPost**(id, title, body, image_url, link_url, position_hint, is_active, created_at)
- **Badge**(id, name, description, icon)
- **UserBadge**(user_id, badge_id, awarded_at)
- **SiteSetting**(key, value)

> _Hint:_ Start with `User`, `Channel`, `Post`, `Comment`. Add others in later milestones.

---

## Milestones (Phased Build — pause before each)

### Milestone 1 — Bootstrap & Hello World
**Tasks**
- Scaffold repo structure & files above.
- Minimal Flask app factory, Tailwind wired into `base.html`.
- Add PWA placeholders (`manifest.json`, `service-worker.js` with simple cache of `/static/css/main.css` and `/`).
- Home route and page (`/` → `home/index.html`).

**Acceptance**
- App runs (`flask --app manage.py run`).
- Tailwind classes render.
- Service worker registers (check devtools).

**Next**
- Commit: `feat: M1 scaffold`.
- Ask to proceed to **M2**.

---

### Milestone 2 — Auth & Profiles
**Tasks**
- Register/Login/Logout (Flask-Login; password hashing).
- Roles: `member`, `blog_author`, `admin` (seed one admin).
- Profile edit (bio, avatar upload with type/size checks), public/private toggle.
- Flash messages and form validation.

**Acceptance**
- New user can register, login, edit profile.
- Role checks protect admin/blog areas.

**Next**
- Commit: `feat: M2 auth & profiles`.
- Ask to proceed to **M3**.

---

### Milestone 3 — Channels, Posts, Comments, Likes
**Tasks**
- Seed channels: `qna`, `stories`, `marketplace` with descriptions + meta fields.
- CRUD for posts (author can edit own), comments, simple likes.
- Tags + basic search; pagination.

**Acceptance**
- Create/read posts in Q&A; comment; like updates count; channel pages list correctly.

**Next**
- Commit: `feat: M3 channels & posts`.
- Ask to proceed to **M4**.

---

### Milestone 4 — Moderation & Reports
**Tasks**
- “Report” button on posts/comments → creates `Report` item.
- Admin dashboard to review, resolve (delete content, warn/ban).
- Simple rate limits on login/post/report.

**Acceptance**
- Reports flow visible; admin actions persist.

**Next**
- Commit: `feat: M4 moderation`.
- Ask to proceed to **M5**.

---

### Milestone 5 — Blog & Sponsored Posts
**Tasks**
- `blog_author` can draft blog posts; `admin` publishes.
- Blog index + post pages with JSON-LD `BlogPosting`.
- Sponsored posts appear in home/channel feeds, labeled “Sponsored”.

**Acceptance**
- Blog post renders with SEO meta + JSON-LD; sponsored items render based on `position_hint`.

**Next**
- Commit: `feat: M5 blog & sponsored`.
- Ask to proceed to **M6**.

---

### Milestone 6 — Marketplace (Free)
**Tasks**
- Listing form (title, desc, category, price?, location, images, contact method).
- Listing index + detail, comments.
- No payments; just posts.

**Acceptance**
- Create listing; it displays and is searchable.

**Next**
- Commit: `feat: M6 marketplace`.
- Ask to proceed to **M7** (optional).

---

### Milestone 7 — SEO & Knowledge Base (Optional MVP+)
**Tasks**
- Admin SEO fields on Channel/Post/Blog.
- `robots.txt`, `sitemap.xml`, Open Graph/Twitter tags.
- Optional Knowledge Base (breeds/care/how-tos) with `FAQPage`/`HowTo` schema.

**Acceptance**
- Basic Lighthouse/SEO checks pass; JSON-LD validates.

**Next**
- Commit: `feat: M7 SEO & KB`.

---

## Seed Data (developer convenience)
Create a simple seed command:
```
flask --app manage.py seed
```
Seeds:
- Admin user (env-controlled email/password).
- Channels (Q&A, Stories, Marketplace).
- One sample post/comment, one sponsored post.

---

## Production-Ready Path (later)
- Swap SQLite → Postgres (use `DATABASE_URL` env).
- Move uploads to S3 (implement in `services/storage.py`).
- Add email provider (password reset).
- Configure logging/monitoring (Gunicorn, Sentry/OTEL).
- CI/CD (GitHub Actions) and deploy (Fly.io/Render/Heroku).
- CDN for static (Cloudflare).

---

## Developer Notes
- Keep dependencies minimal; document why each is used.
- Validate uploads (extensions, size, content-type).
- Use slugs; index frequently queried fields.
- Prefer SSR for SEO; keep JS light.
- Accessibility: semantic HTML, labels, focus states.

---

## Start Here (Codex checklist)
1. Confirm Python 3 and Node are installed.
2. Create venv, install `requirements.txt`.
3. Initialize Tailwind, run `npm run dev:css`.
4. Create Flask app factory and minimal routes/templates.
5. Run dev server; verify Tailwind + SW.
6. **Pause and wait for my confirmation before Milestone 2.**

> _Hint:_ After M1, show me which files to open first (`manage.py`, `app/__init__.py`, `templates/base.html`) and what to look for.

---

**End of README.**
