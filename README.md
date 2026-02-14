# YouTube Watch Behavior Analysis

This project analyzes my personal YouTube watch history exported via Google Takeout.

The goal is to:
- Understand viewing patterns
- Track long-term behavior changes
- Build a dashboard for trend analysis
- Version monthly snapshots

---

## Structure

youtube-watch-analysis/
│
├── data/
│   ├── raw/        # Google Takeout JSON files (ignored in git)
│   ├── processed/  # Generated CSV files (ignored in git)
│
├── scripts/
│   └── parse_takeout.py
│
├── dashboard/
│   └── streamlit_app.py
│
├── requirements.txt
└── README.md

---

## Setup

Create virtual environment:

python3 -m venv venv
source venv/bin/activate

Install dependencies:

pip install -r requirements.txt

---

## Workflow

1. Export YouTube data via Google Takeout
2. Place watch-history-YYYY-MM.json into:

   data/raw/

3. Run parser:

   cd scripts
   python parse_takeout.py

4. Launch dashboard:

   cd dashboard
   streamlit run streamlit_app.py

---

## Monthly Update

1. Add new Takeout JSON to data/raw/
2. Run parse_takeout.py
3. Commit code changes
4. Tag release:

   git tag 2026-02
   git push --tags
