import os
from datetime import datetime
from agent import run_agent
from fpdf import FPDF

WEEKLY_PROMPT = """
Generate a complete weekly drug launch intelligence brief covering the last 7 days.

Include:
1. Any new FDA drug approvals or NDA/BLA submissions
2. Significant clinical trial phase changes (Phase 2 -> 3, trial completions)
3. Major competitor press releases or product launches
4. Market access or payer coverage changes if any
5. 3-5 key strategic implications for a pharma brand team

Be specific, data-driven, and business-focused.
"""

def generate_brief() -> str:
    print("Running agent to generate weekly brief...")
    return run_agent(WEEKLY_PROMPT)

def save_brief_to_markdown(content: str) -> str:
    date_str = datetime.today().strftime("%Y-%m-%d")
    filename = f"briefs/weekly_brief_{date_str}.md"
    os.makedirs("briefs", exist_ok=True)
    with open(filename, "w") as f:
        f.write(f"# Drug Launch Intelligence Brief — {date_str}\n\n")
        f.write(content)
    print(f"Brief saved to {filename}")
    return filename

def save_brief_to_pdf(content: str) -> str:
    date_str = datetime.today().strftime("%Y-%m-%d")
    filename = f"briefs/weekly_brief_{date_str}.pdf"
    os.makedirs("briefs", exist_ok=True)
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, f"Drug Launch Intelligence Brief — {date_str}", ln=True)
    pdf.set_font("Helvetica", size=11)
    pdf.ln(4)
    for line in content.split("\n"):
        pdf.multi_cell(0, 7, line)
    pdf.output(filename)
    print(f"PDF saved to {filename}")
    return filename

if __name__ == "__main__":
    brief = generate_brief()
    save_brief_to_markdown(brief)
    save_brief_to_pdf(brief)
