from db import init_db
from collectors.fda import fetch_fda_approvals
from collectors.trials import fetch_trials
from collectors.news import fetch_rss_feeds
from brief_generator import generate_brief, save_brief_to_markdown, save_brief_to_pdf

CONDITIONS = ["oncology", "cardiology", "diabetes", "rare disease", "immunology"]

def run_pipeline():
    print("=== Drug Launch Intelligence Pipeline ===")
    init_db()

    print("\n[1/4] Collecting FDA approvals...")
    fetch_fda_approvals(days_back=7)

    print("\n[2/4] Collecting clinical trials...")
    for condition in CONDITIONS:
        fetch_trials(condition=condition, days_back=14)

    print("\n[3/4] Collecting industry news...")
    fetch_rss_feeds()

    print("\n[4/4] Running AI agent to generate brief...")
    brief = generate_brief()
    save_brief_to_markdown(brief)
    save_brief_to_pdf(brief)

    print("\n=== Pipeline complete ===")

if __name__ == "__main__":
    run_pipeline()
