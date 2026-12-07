# Learning Management System

> Project #66 - [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol)

A Django + SQLite LMS for short vocational courses. Publish courses and lessons,
enroll students, and let each learner tick lessons off while the app tracks the
completion percentage.

## Features

- Course catalogue with level, instructor and lesson count
- Lessons ordered inside each course with duration and written content
- Student registry with email addresses
- Enrollment from the course page with duplicate protection
- Personal learning page with a completion bar and per-lesson toggles
- Progress percentage recalculated from completed lessons
- Student profile listing every enrollment and its progress
- Dashboard, demo seeder and Django admin

## Install and run

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate      # macOS / Linux
pip install -r requirements.txt
python manage.py migrate --run-syncdb
python manage.py seed
python manage.py runserver
```

Open http://127.0.0.1:8000.

## Demo data and login

`python manage.py seed` creates three courses with four lessons each, six
students, enrollments and some completed lessons. It is safe to run twice.
Public pages need no login. The Django admin at `/admin/` needs your own
`createsuperuser` account.

## Test

```bash
python manage.py test
```

## Structure

| Path | Purpose |
|------|---------|
| `manage.py` | Django entry point |
| `config/settings.py` | Settings and SQLite database |
| `app/models.py` | Student, Course, Lesson, Enrollment, Progress |
| `app/views.py` | Catalogue, enrollment and progress |
| `app/urls.py` | App routes |
| `app/tests.py` | Model and view tests |
| `app/management/commands/seed.py` | Demo data seeder |
| `templates/` | Server-rendered pages |
| `app/static/style.css` | Styling |

---

Built by [Manzi](https://github.com/Manzi-ol) - Phase 4: Full Stack & Impact.

## Deploy

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Manzi-ol/learning-management-system)

The repo ships a `render.yaml` blueprint, a `Procfile`, and a `Dockerfile`, so it can run on any container host:

```bash
docker build -t learning-management-system .
docker run -p 8000:8000 -e PORT=8000 learning-management-system
```
