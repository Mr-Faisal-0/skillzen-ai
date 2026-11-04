# SkillZen AI

Flask app for internship recommendations, student profiles, company management,
skill trends, and learning paths.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run.py
```

Open <http://localhost:5001>. `run.py` uses port 5001 by default because macOS
may reserve port 5000 for AirPlay Receiver. To choose another port, use
`PORT=5002 python run.py`.

## Free hosting on Render

This project includes `render.yaml` for a free Render web service. Push this
repository to GitHub, then in Render choose **New → Blueprint** and connect the
repository. Render will ask for `ADMIN_PASSWORD`; enter it in Render's setup
form. Passwords and `.env` values do not belong in Git.

The free web service sleeps after 15 minutes without traffic and its local
SQLite files are temporary. This setup is suitable for a demo; records created
on the hosted app can be lost when the service restarts or redeploys. Durable
data requires a persistent database, which may not remain free indefinitely.
