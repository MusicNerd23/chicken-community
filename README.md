# Chicken Community — Flask + Tailwind PWA (MVP)

Beginner‑friendly project scaffold for a community site. Stack: Flask, SQLAlchemy, Tailwind CLI, vanilla JS, with PWA basics and light/dark theme (orange/teal/white; default background white).

## Prerequisites
- Python 3.10+
- Node.js 18+

## Quick Start (Dev)
1) Python env
```
python3 -m venv .venv
source .venv/bin/activate              # Windows: .\\.venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env
```
2) Tailwind (watch while you code)
```
npm install -D tailwindcss
npm run dev:css                        # or: npx tailwindcss -i ./static/src/input.css -o ./static/css/main.css --watch
```
3) Run Flask
```
flask --app manage.py run
```
Open http://127.0.0.1:5000 and use the Dark/Light toggle in the header.

## Theme & Dark Mode
- Colors: orange + teal accents on white by default.
- Dark mode: class‑based; when enabled, background turns dark and text switches to light for readability.
- Where: see `templates/base.html` and `static/js/app.js` for the toggle and persistence logic.

## PWA
- Minimal manifest and service worker included. SW caches `/` and `static/css/main.css` for a basic offline shell.
- Files: `app/pwa/manifest.json`, `app/pwa/service-worker.js`.

## Git & GitHub (Dev Flow)
```
git init
echo -e ".venv/\n__pycache__/\n*.pyc\n.env\nnode_modules/\nstatic/css/main.css\nmigrations/versions/*" >> .gitignore
git add .
git commit -m "chore: initial scaffold"
# Create a GitHub repo, then:
git branch -M main
git remote add origin <YOUR_GITHUB_REPO_URL>
git push -u origin main
```
Tip: Use feature branches per milestone, e.g., `git checkout -b feat/m2-auth`.

## Production Guide
Use this checklist before deploying. It assumes a single web dyno/VM with Gunicorn; adapt as needed.

- Build CSS (minified, no watcher)
```
npm install -D tailwindcss   # if not already installed
npm run build:css            # writes ./static/css/main.css
```
- Configure environment
```
export FLASK_ENV=production          # or FLASK_DEBUG=0
export SECRET_KEY='<strong-random>'
export DATABASE_URL='sqlite:///app.db'  # swap to Postgres when ready
```
- Run database migrations (when models exist)
```
flask --app manage.py db upgrade
```
- Start the app with a production WSGI server
```
# Example Gunicorn command (install with `pip install gunicorn`)
gunicorn 'manage:app' --bind 0.0.0.0:8000 --workers 2
```
- Service worker cache busting
  - The simple SW caches `static/css/main.css`. If styles don’t update, hard refresh or bump the `CACHE_NAME` in `app/pwa/service-worker.js`. A versioned filename strategy is recommended for a real deployment.

- Static files / CDN (optional)
  - You can serve `static/` via a CDN. Ensure `url_for('static', ...)` points to the correct path.

- Logging/Monitoring (later)
  - Add Gunicorn logging flags or integrate a service (Sentry/OTEL).

## Milestones
- M1: Scaffold + Hello World (this repo state)
- M2+: Auth, Profiles, Channels/Posts/Comments, Moderation, Blog/Sponsored, Marketplace, SEO

## Where To Look First
- `manage.py`: WSGI entry, creates the app via factory.
- `app/__init__.py`: App factory, PWA routes, blueprint registration.
- `templates/base.html`: Layout, Tailwind, dark‑mode classes and SW registration.
- `static/js/app.js`: Theme toggle + persistence.

_Hint: If CSS doesn’t change, ensure `npm run dev:css` is running in dev. In prod, use `npm run build:css` and hard refresh if the SW is caching the old file._

