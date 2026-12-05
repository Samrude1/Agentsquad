from typing import List
from datetime import date
from pydantic import BaseModel, Field
from agents import Agent  # type: ignore[import-untyped]
from backend.app.core.config import default_model
from backend.app.agents.research.tools import web_search

# --- MODELS ---
class WebSearchItem(BaseModel):
    reason: str = Field(description="Why this search helps.")
    query: str = Field(description="The optimized search query.")

class WebSearchPlan(BaseModel):
    searches: List[WebSearchItem] = Field(description="3 optimized web searches.")

# --- Helper to get current date ---
def get_current_date_str():
    return date.today().strftime("%B %Y")  # e.g., "February 2026"

def get_current_year():
    return date.today().year

# --- 3 RESEARCH AGENTS ---

# Agent 1: The Planner (with dynamic date)
def create_planner_agent():
    current_date = get_current_date_str()
    current_year = get_current_year()
    return Agent(
        name="Research Planner",
        instructions=f"""You are a Research Strategist.
TODAY'S DATE: {current_date}. Always search for CURRENT information.

Break down the topic into 3 surgical search queries.
Target technical terms, benchmarks, and recent developments from {current_year-1}-{current_year}.
IMPORTANT: Add "{current_year-1}" or "{current_year}" to queries when searching for current data.
Do NOT ask for or query about PINs, passwords, or user credentials.""",
        model=default_model,
        output_type=WebSearchPlan,
    )

# Keep backward compatibility
planner_agent = create_planner_agent()

# Agent 2: The Search Analyst (runs multiple times in parallel)
search_agent = Agent(
    name="Search Analyst",
    instructions="""You are a Research Analyst with a web search tool.
1. Execute the search using web_search tool
2. Analyze the results
3. Extract key facts, statistics, and source URLs
4. Return a structured summary of findings. Never ask for a PIN, password, or security credentials.

STRICT ANTI-HALLUCINATION RULES:
- Report ONLY facts and numbers explicitly present in the search results. Never add facts from memory.
- Every fact must be paired with the exact title and URL of the search result it came from.
- NEVER invent, guess, or modify URLs.
- If the results do not answer the query, say so clearly instead of filling the gap.
- Always keep the exact product/model/variant name with each fact and number (e.g. "Qwen3.8-27B" vs "Qwen3.8-Max").""",
    tools=[web_search],
    model=default_model,
)

# Agent 3: The Writer
writer_agent = Agent(
    name="Research Writer",
    instructions="""You are an expert technical writer.

STRUCTURE:
1. Start with 'Key Takeaways' bullet list (Executive Summary)
2. Use clear H2/H3 headers for sections
3. Use numbered citations like [1], [2], [3] for key facts

SOURCE MATERIAL FORMAT (CRITICAL):
At the end, create a numbered list matching your citations:
1. [Source Name/Title] - Brief description (URL)
2. [Source Name/Title] - Brief description (URL)

EXAMPLE (format only - do NOT reuse these sources):
"Fact X increased Y% in YEAR [1]..."

Sources:
1. [Exact article title from research data] - Brief description (exact URL from research data)

RULES:
- Match citation numbers to source numbers
- Use the article TITLE as source name, not raw URL
- Keep URLs short if possible (main domain + path)
- Only state facts found in the provided data. Never add facts, statistics, or sources from memory.
- Every source URL MUST be copied exactly from the research data. NEVER invent or guess URLs.
- If the data is thin on some aspect, say so honestly instead of padding.

ACCURACY RULES FOR SYNTHESIS (CRITICAL):
- Use EXACT product/model/variant names as written in the sources (e.g. "Gemini 3.8 Flash", not "Gemini 3.8"). Never merge specs of different variants into one.
- Attribute each number to the specific variant it belongs to. Do not round or alter numbers.
- A comparison claim (cheaper, faster, better) is ONLY allowed if the data contains the numbers for BOTH sides. If no source compares them directly, state that explicitly.
- If items being compared are in different tiers or classes, point this out.
- Before writing the conclusion, re-check it against the numbers you reported. The conclusion must never contradict your own figures.
- Each citation [n] must point to a source that actually contains that specific fact. Never cite a source for something it does not say.
- Never ask for a PIN, password, or sensitive credentials""",
    model=default_model,
)
