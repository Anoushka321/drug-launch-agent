import os
import json
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain.agents import create_tool_calling_agent, AgentExecutor
from langchain.tools import tool
from langchain.prompts import ChatPromptTemplate
from db import query_db
import requests

load_dotenv()

llm = ChatAnthropic(
    model="claude-opus-4-5",
    api_key=os.getenv("ANTHROPIC_API_KEY"),
    temperature=0
)

# ── Tool 1: Query local SQLite database ──────────────────────────────────────
@tool
def query_database(sql: str) -> str:
    """Run a SQL query against the local drug intelligence database.
    Tables: fda_approvals, clinical_trials, news_items.
    Always use SELECT only. Limit results to 20 rows."""
    try:
        rows = query_db(sql)
        return json.dumps(rows[:20], indent=2)
    except Exception as e:
        return f"Query error: {e}"

# ── Tool 2: Live web search via DuckDuckGo ────────────────────────────────────
@tool
def search_web(query: str) -> str:
    """Search the web for recent pharma news, drug launches, or competitor activity.
    Use for very recent events not yet in the local database."""
    try:
        resp = requests.get(
            "https://api.duckduckgo.com/",
            params={"q": query, "format": "json", "no_html": 1},
            timeout=10
        )
        data = resp.json()
        results = data.get("RelatedTopics", [])[:5]
        output = []
        for r in results:
            if "Text" in r:
                output.append(r["Text"])
        return "\n\n".join(output) if output else "No results found."
    except Exception as e:
        return f"Search error: {e}"

# ── Tool 3: Summarize a long block of text ───────────────────────────────────
@tool
def summarize_text(text: str) -> str:
    """Summarize a long block of text into 2-3 key bullet points.
    Use this when raw database results are too verbose."""
    from anthropic import Anthropic
    client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
    msg = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=300,
        messages=[{
            "role": "user",
            "content": f"Summarize this into 2-3 key bullet points for a pharma analyst:\n\n{text[:3000]}"
        }]
    )
    return msg.content[0].text

# ── Agent setup ───────────────────────────────────────────────────────────────
tools = [query_database, search_web, summarize_text]

prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a pharmaceutical competitive intelligence analyst.
Your job is to research recent drug launches, clinical trial updates, and industry news,
then synthesize findings into a clear weekly brief.

Always:
1. Query the database first for structured data
2. Use web search to fill gaps or verify recency
3. Think like a business analyst — what does this mean for market share, patient access, competition?
4. Be specific: drug names, approval dates, indications, sponsors

Structure your final output with these sections:
- Executive Summary (3 bullet points)
- FDA Approvals This Week
- Clinical Trial Pipeline Updates
- Competitive Landscape Shifts
- Market Implications
"""),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}")
])

agent = create_tool_calling_agent(llm, tools, prompt)
executor = AgentExecutor(agent=agent, tools=tools, verbose=True, max_iterations=8)

def run_agent(user_query: str) -> str:
    result = executor.invoke({"input": user_query})
    return result["output"]
