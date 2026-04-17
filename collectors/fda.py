import requests
from datetime import datetime, timedelta
from db import get_conn

FDA_BASE = "https://api.fda.gov/drug/drugsfda.json"

def fetch_fda_approvals(days_back=7):
    since = (datetime.today() - timedelta(days=days_back)).strftime("%Y%m%d")
    params = {
        "search": f"submissions.submission_status_date:[{since}+TO+{datetime.today().strftime('%Y%m%d')}]",
        "limit": 50
    }
    resp = requests.get(FDA_BASE, params=params, timeout=15)
    if resp.status_code != 200:
        print(f"FDA API error: {resp.status_code}")
        return []

    results = resp.json().get("results", [])
    conn = get_conn()
    saved = 0
    for drug in results:
        try:
            app_num = drug.get("application_number", "")
            brand = drug.get("openfda", {}).get("brand_name", [""])[0]
            generic = drug.get("openfda", {}).get("generic_name", [""])[0]
            sponsor = drug.get("sponsor_name", "")
            subs = drug.get("submissions", [{}])
            approval_date = subs[0].get("submission_status_date", "")
            indication = drug.get("products", [{}])[0].get("te_code", "")

            conn.execute("""
                INSERT OR IGNORE INTO fda_approvals
                (id, brand_name, generic_name, sponsor, approval_date, indication, action_type, fetched_at)
                VALUES (?,?,?,?,?,?,?,?)
            """, (app_num, brand, generic, sponsor, approval_date, indication,
                  subs[0].get("submission_type", ""), datetime.now().isoformat()))
            saved += 1
        except Exception:
            continue

    conn.commit()
    conn.close()
    print(f"FDA: saved {saved} records")
