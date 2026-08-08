# Resume Booster — Setup Guide

A small Flask app: paste or upload a resume (PDF/TXT/DOCX), get a
completeness score (0–100), section detection, and a short fix-it list.

---

## 1. Run it locally

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt
python setup_project.py     # creates uploads/, downloads/ if missing
python app.py
```

Open **http://127.0.0.1:5000**

---

## 2. Project structure

```
resume_booster/
├── app.py                 Flask app (routes, scoring, parsing)
├── setup_project.py        Folder/file check script
├── requirements.txt
├── Procfile                 For gunicorn-based hosts
├── runtime.txt               Python version pin
├── render.yaml               Render.com deploy config
├── .gitignore
├── templates/
│   ├── base.html            Shared layout/header/footer
│   ├── index.html           Paste / upload form
│   ├── result.html          Score + suggestions
│   └── tips.html            Best-practices page
├── static/
│   ├── css/style.css
│   └── js/script.js
├── uploads/                 Temp storage for uploaded files (auto-cleared)
└── downloads/                Reserved for future export features
```

## 3. Routes

| Route          | Method | Purpose                              |
|-----------------|--------|---------------------------------------|
| `/`             | GET    | Home page                            |
| `/`             | POST   | Analyze pasted text                  |
| `/analyze`      | POST   | Analyze an uploaded file             |
| `/api/check`    | POST   | JSON API — send `{ "resume_text": "" }` |
| `/tips`         | GET    | Best-practice checklist page         |
| `/status`       | GET    | Health check for hosting platforms   |

## 4. Deploy for free on Render

1. Push this folder to a new GitHub repo.
2. Go to https://render.com → **New +** → **Web Service** → connect the repo.
3. Settings:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:app --workers 2 --timeout 120 --bind 0.0.0.0:$PORT`
   - Python Version: `3.11.9`
4. Add environment variables:
   - `APP_SECRET` → any random string
   - `FLASK_DEBUG` → `false`
5. Click **Create Web Service** and wait for the "Live" badge.

`render.yaml` in this repo already encodes the same settings, so Render
can also pick it up automatically as a "Blueprint".

## 5. Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` again |
| PDF text comes back empty | The PDF may be a scanned image — try a TXT/DOCX version |
| Port already in use | `set PORT=8000` (Windows) or `export PORT=8000` (Mac/Linux), then rerun |
| No `uploads/` folder | Run `python setup_project.py` |
| Template not found | Confirm the `templates/` folder has all four `.html` files |

## 6. Notes for your resume/portfolio write-up

You can describe this project as: *"Built a Flask web app that parses
resumes (PDF/TXT/DOCX), scores completeness against a weighted rubric,
and surfaces targeted improvement suggestions, with a REST API endpoint
and a free-tier cloud deployment config."*
