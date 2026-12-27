# AthleteQ

Athlete technique scoring app: Django, HTML, CSS, JavaScript, Bootstrap, SQLite (or MySQL), MediaPipe pose estimation.

## Run

**Python 3.11 or 3.12** is needed (MediaPipe 0.10.21 has no wheels for 3.13+). The first install needs internet.

- Windows: double-click `run.bat`
- macOS / Linux: `./run.sh`

Then open http://127.0.0.1:8000/ . The camera works on 127.0.0.1 / localhost, or over HTTPS.

Tests: `python manage.py test`. Admin: `python manage.py createsuperuser`, then `/admin/`.

## How scoring works

MediaPipe measures shoulder, elbow, hip and torso-lean angles in your video. Their low, middle and high values are compared
with a reference clip (Cricket: the closest of the eight). 60° of average difference scores zero for that joint.
It does not compare timing frame by frame, and it is not a medical assessment.

## Know before you publish

- All eight clips in `static/videos/` show **cricket batting** and carry Getty Images watermarks. Replace them with footage
  you have rights to, one per sport (see `REFERENCE` in `analysis/services.py`), then run `python manage.py build_references`.
- The July points on the progress chart are sample data.
- No user logins: history is per browser session.
- Local setup only. For deployment set `DJANGO_DEBUG=0`, `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS` and serve static files properly.
