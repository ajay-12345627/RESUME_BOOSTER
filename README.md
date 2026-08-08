# Resume Booster

A small Flask web app that checks a resume for completeness. Paste your
resume text or upload a PDF/TXT/DOCX file, and get:

- A 0–100 completeness score
- Section-by-section detection (Contact, Summary, Experience, Education, Skills, Projects, Achievements)
- A short list of specific fixes

## Features

- Paste-text or file-upload analysis
- JSON API endpoint for integration with other tools
- Best-practices / tips page
- Health check endpoint for hosting platforms
- Ready-to-deploy config for Render (free tier)

## Tech stack

Python · Flask · pdfplumber (PDF parsing) · python-docx (DOCX parsing) · Gunicorn (production server)

## Run it locally

```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux

pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5000**

## Routes

| Route          | Method | Purpose                                  |
|-----------------|--------|--------------------------------------------|
| `/`             | GET/POST | Home page / analyze pasted text         |
| `/analyze`      | POST   | Analyze an uploaded file                   |
| `/api/check`    | POST   | JSON API — send `{ "resume_text": "" }`   |
| `/tips`         | GET    | Best-practice checklist page               |
| `/status`       | GET    | Health check                               |

## Deploy

This repo includes `render.yaml` and a `Procfile`, so it deploys straight to
[Render](https://render.com) as a free web service — connect this GitHub
repo and Render picks up the config
