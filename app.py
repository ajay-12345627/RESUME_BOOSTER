# ============================================================
# app.py
# PROJECT : Resume Booster
# PURPOSE : Upload / paste a resume, get a score + suggestions
# ============================================================

import os
import uuid
import traceback
from datetime import datetime

from flask import (
    Flask, render_template, request,
    jsonify, redirect, url_for, flash
)
from werkzeug.utils import secure_filename

# ── App Setup ──────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = os.environ.get("APP_SECRET", "resume-booster-secret")

BASE_DIR      = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR    = os.path.join(BASE_DIR, "uploads")
ALLOWED_TYPES = {"pdf", "txt", "docx"}

app.config["UPLOAD_DIR"]         = UPLOAD_DIR
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Sections we look for and the keywords that identify them
SECTION_KEYWORDS = {
    "contact":     ["email", "phone", "linkedin", "github"],
    "summary":     ["summary", "objective", "profile"],
    "experience":  ["experience", "work history", "employment"],
    "education":   ["education", "degree", "university", "college"],
    "skills":      ["skill", "technical", "tools"],
    "projects":    ["project", "portfolio"],
    "achievements":["certification", "certificate", "award", "achievement"],
}


# ── Helpers ────────────────────────────────────────────────
def is_allowed(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_TYPES


def remove_temp_file(path: str) -> None:
    try:
        if path and os.path.exists(path):
            os.remove(path)
    except Exception:
        pass


def scan_sections(text: str) -> dict:
    """Bucket each line of the resume into a detected section."""
    found = {key: [] for key in SECTION_KEYWORDS}
    for raw_line in text.split("\n"):
        line = raw_line.lower().strip()
        if not line:
            continue
        for section, keywords in SECTION_KEYWORDS.items():
            if any(k in line for k in keywords):
                found[section].append(raw_line.strip())
                break
    return found


def score_resume(sections: dict, word_count: int) -> int:
    """Simple 0-100 quality score based on completeness."""
    score = 0
    weights = {
        "contact": 15, "summary": 10, "experience": 25,
        "education": 15, "skills": 15, "projects": 10, "achievements": 10,
    }
    for key, weight in weights.items():
        if len(sections.get(key, [])) > 0:
            score += weight

    if 400 <= word_count <= 900:
        score = min(100, score + 0)  # ideal length, no penalty
    elif word_count < 400:
        score = max(0, score - 10)
    elif word_count > 1400:
        score = max(0, score - 10)

    return min(100, score)


def build_suggestions(sections: dict, word_count: int) -> list:
    tips = []
    if not sections["contact"]:
        tips.append(("error", "Add contact details — email, phone, and a LinkedIn/GitHub link."))
    if not sections["summary"]:
        tips.append(("error", "Add a short professional summary near the top."))
    if len(sections["experience"]) < 2:
        tips.append(("warn", "List at least 2-3 roles under work experience."))
    if not sections["education"]:
        tips.append(("error", "Add your educational background."))
    if len(sections["skills"]) < 5:
        tips.append(("warn", "List more technical skills — aim for 10 or more keywords."))
    if not sections["projects"]:
        tips.append(("tip", "Add 1-2 projects that show what you've built."))
    if word_count < 400:
        tips.append(("warn", "Resume is quite short — aim for 400-900 words."))
    if word_count > 1400:
        tips.append(("warn", "Resume is too long — trim it down for readability."))
    if not tips:
        tips.append(("ok", "Looks solid! Fine-tune wording and keep it updated."))
    return tips


def read_pdf(path: str) -> str:
    import pdfplumber
    text = ""
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() or ""
    return text


def read_docx(path: str) -> str:
    from docx import Document
    doc = Document(path)
    return "\n".join(p.text for p in doc.paragraphs)


def package_result(sections, tips, word_count, char_count, source, full_text=None) -> dict:
    return {
        "sections": sections,
        "tips": tips,
        "score": score_resume(sections, word_count),
        "word_count": word_count,
        "char_count": char_count,
        "source": source,
        "full_text": full_text,
        "checked_at": datetime.now().strftime("%d %b %Y, %I:%M %p"),
    }


# ============================================================
# ROUTE — Home page (GET) + text-paste analysis (POST)
# ============================================================
@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "GET":
        return render_template("index.html")

    resume_text = request.form.get("resume_text", "").strip()
    if len(resume_text) < 100:
        flash("Paste at least 100 characters of resume text.", "danger")
        return render_template("index.html", resume_text=resume_text)

    try:
        sections = scan_sections(resume_text)
        tips = build_suggestions(sections, len(resume_text.split()))
        result = package_result(
            sections, tips,
            len(resume_text.split()), len(resume_text),
            "Pasted Text", resume_text
        )
        return render_template("result.html", result=result)
    except Exception as exc:
        traceback.print_exc()
        flash(f"Something went wrong: {exc}", "danger")
        return render_template("index.html", resume_text=resume_text)


# ============================================================
# ROUTE — File upload analysis
# ============================================================
@app.route("/analyze", methods=["POST"])
def analyze_file():
    saved_path = None
    try:
        upload = request.files.get("resume_file")
        if not upload or upload.filename == "":
            flash("Choose a file first.", "danger")
            return redirect(url_for("home"))

        if not is_allowed(upload.filename):
            flash("Only PDF, TXT, or DOCX files are supported.", "danger")
            return redirect(url_for("home"))

        upload.seek(0, 2)
        size = upload.tell()
        upload.seek(0)
        if size > app.config["MAX_CONTENT_LENGTH"]:
            flash("File is larger than 10 MB.", "danger")
            return redirect(url_for("home"))

        safe_name  = secure_filename(upload.filename)
        stored_name = f"{uuid.uuid4().hex[:8]}_{safe_name}"
        saved_path = os.path.join(app.config["UPLOAD_DIR"], stored_name)
        upload.save(saved_path)

        ext = safe_name.rsplit(".", 1)[1].lower()
        if ext == "pdf":
            resume_text = read_pdf(saved_path)
        elif ext == "docx":
            resume_text = read_docx(saved_path)
        else:
            with open(saved_path, "r", encoding="utf-8", errors="ignore") as fh:
                resume_text = fh.read()

        if len(resume_text) < 100:
            flash("Couldn't read enough text from that file.", "danger")
            return redirect(url_for("home"))

        sections = scan_sections(resume_text)
        tips = build_suggestions(sections, len(resume_text.split()))
        result = package_result(
            sections, tips,
            len(resume_text.split()), len(resume_text),
            f"File: {safe_name}", resume_text
        )
        return render_template("result.html", result=result)

    except Exception as exc:
        flash(f"Error processing file: {exc}", "danger")
        return redirect(url_for("home"))
    finally:
        remove_temp_file(saved_path)


# ============================================================
# ROUTE — JSON API
# ============================================================
@app.route("/api/check", methods=["POST"])
def api_check():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"status": "error", "message": "Invalid JSON body"}), 400

    resume_text = data.get("resume_text", "").strip()
    if len(resume_text) < 100:
        return jsonify({"status": "error", "message": "Text too short"}), 400

    sections = scan_sections(resume_text)
    tips = build_suggestions(sections, len(resume_text.split()))
    return jsonify({
        "status": "success",
        "score": score_resume(sections, len(resume_text.split())),
        "sections": sections,
        "tips": tips,
        "word_count": len(resume_text.split()),
    }), 200


# ============================================================
# ROUTE — Tips / best-practices page
# ============================================================
@app.route("/tips")
def tips_page():
    guidance = {
        "checklist": [
            "Use action verbs: Built, Led, Shipped, Automated.",
            "Quantify results wherever possible (e.g. cut load time by 40%).",
            "Include a LinkedIn and/or GitHub link.",
            "Keep it to 1 page for early-career, 2 pages max otherwise.",
            "List certifications and continued learning.",
        ],
        "avg_score": 68,
        "common_gaps": ["Professional Summary", "Quantified Achievements", "Project Links"],
    }
    return render_template("tips.html", guidance=guidance)


# ============================================================
# ROUTE — Health/status check (used by hosting platforms)
# ============================================================
@app.route("/status")
def status():
    return jsonify({
        "status": "ok",
        "app": "Resume Booster",
        "version": "1.0.0",
        "time": datetime.now().isoformat(),
    }), 200


# ── Error Handlers ─────────────────────────────────────────
@app.errorhandler(404)
def not_found(_e):
    flash("That page doesn't exist.", "warning")
    return redirect(url_for("home"))


@app.errorhandler(413)
def too_large(_e):
    flash("File is larger than 10 MB.", "danger")
    return redirect(url_for("home"))


@app.errorhandler(500)
def server_error(_e):
    flash("Internal error — please try again.", "danger")
    return redirect(url_for("home"))


@app.context_processor
def inject_globals():
    return {"app_name": "Resume Booster", "app_version": "1.0.0", "year": datetime.now().year}


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "true").lower() == "true"
    print(f"Resume Booster running at http://127.0.0.1:{port}  (debug={debug})")
    app.run(host="0.0.0.0", port=port, debug=debug)
