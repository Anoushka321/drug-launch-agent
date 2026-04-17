import requests
from datetime import datetime, timedelta
from db import get_conn

CT_BASE = "https://clinicaltrials.gov/api/v2/studies"

def fetch_trials(condition="cancer", days_back=14):
    since = (datetime.today() - timedelta(days=days_back)).strftime("%Y-%m-%d")
    params = {
        "query.cond": condition,
        "filter.advanced": f"AREA[LastUpdatePostDate]RANGE[{since}, MAX]",
        "pageSize": 100,
        "format": "json"
    }
    resp = requests.get(CT_BASE, params=params, timeout=20)
    studies = resp.json().get("studies", [])
    conn = get_conn()

    for s in studies:
        proto = s.get("protocolSection", {})
        ident = proto.get("identificationModule", {})
        status = proto.get("statusModule", {})
        design = proto.get("designModule", {})
        sponsor_info = proto.get("sponsorCollaboratorsModule", {})

        nct_id = ident.get("nctId", "")
        conn.execute("""
            INSERT OR IGNORE INTO clinical_trials
            (nct_id, title, status, phase, condition, sponsor, start_date, primary_completion, fetched_at)
            VALUES (?,?,?,?,?,?,?,?,?)
        """, (
            nct_id,
            ident.get("briefTitle", ""),
            status.get("overallStatus", ""),
            str(design.get("phases", [])),
            condition,
            sponsor_info.get("leadSponsor", {}).get("name", ""),
            status.get("startDateStruct", {}).get("date", ""),
            status.get("primaryCompletionDateStruct", {}).get("date", ""),
            datetime.now().isoformat()
        ))

    conn.commit()
    conn.close()
    print(f"Trials: saved {len(studies)} records for '{condition}'")
