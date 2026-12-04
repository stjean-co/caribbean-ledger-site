"""One-step publish for the Earl Bousquet Big Read.
Run from your caribbean-ledger-site folder:  python3 publish_bousquet.py
It needs bousquet-entry.json and apply_bousquet.py in the same folder.
It applies the story, runs the build (stops if QC fails), commits, and pushes to origin main.
"""
import subprocess, sys

TITLE = "Publish Earl Bousquet Big Read and replace Venezuela as Big Read"
BODY = (
"Adds 'Why 2027 will be a year of hope or hopelessness for Caribbean CIP jurisdictions' by Earl Bousquet, "
"filed December 4, 2026, with a CASTRIES dateline. It is now the single Big Read on the home page, and the "
"previous Big Read is cleared. The article is justified, uses the approved cover image, and includes two "
"IMF-sourced charts (St. Kitts and Nevis CBI share of GDP, and Dominica CBI inflows in US$ millions), each "
"with a source note. Three subheads are added (The fiscal squeeze, Who gets more time, Europe's own passports). "
"Headline is in sentence case for house style. Corrections: St. Kitts and Nevis CBI at 5.3% of GDP, St. Kitts "
"and Nevis and Antigua end January 1, 2030, Dominica's 2025 figure at US$229.7 million, the June 1, 2028 EU "
"deadline, and the UK described as a European state. Unverified figures remain as the author wrote them."
)

def run(cmd):
    print("$ " + " ".join(cmd))
    r = subprocess.run(cmd)
    if r.returncode != 0:
        sys.exit(f"Stopped: '{' '.join(cmd)}' failed with exit code {r.returncode}. Nothing was pushed.")

run([sys.executable, "apply_bousquet.py", "bousquet-entry.json"])
run([sys.executable, "build.py"])
run(["git", "add", "content/articles.json"])
run(["git", "commit", "-m", TITLE, "-m", BODY])
run(["git", "push", "origin", "HEAD:main"])
print("Done: committed and pushed to main.")
