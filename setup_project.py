# ============================================================
# setup_project.py
# PURPOSE : Create needed folders and confirm required files exist
# USAGE   : python setup_project.py
# ============================================================

import os

print("=" * 55)
print("  Resume Booster — Setup")
print("=" * 55)

print("\nCreating folders...")
for folder in ["uploads", "downloads", "templates", "static/css", "static/js"]:
    os.makedirs(folder, exist_ok=True)
    print(f"  [ok] {folder}/")

print("\nChecking required files...")
required = [
    "app.py",
    "templates/base.html",
    "templates/index.html",
    "templates/result.html",
    "templates/tips.html",
    "static/css/style.css",
    "static/js/script.js",
    "requirements.txt",
]
for f in required:
    mark = "[ok]" if os.path.exists(f) else "[missing]"
    print(f"  {mark} {f}")

print("\nNext steps:")
print("  1. pip install -r requirements.txt")
print("  2. python app.py")
print("  3. Open http://127.0.0.1:5000")
print("=" * 55)
