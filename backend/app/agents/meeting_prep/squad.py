from datetime import date
from agents import Agent  # type: ignore[import-untyped]
from backend.app.core.config import default_model
from backend.app.agents.meeting_prep.schemas import MeetingSearchPlan, MeetingBriefing
from backend.app.agents.meeting_prep.tools import web_search

def get_current_date_str() -> str:
    return date.today().strftime("%B %Y")

def get_current_year() -> int:
    return date.today().year

# 1. Planner Agent: designs targeted real-time search queries
def create_planner_agent() -> Agent:
    current_date = get_current_date_str()
    current_year = get_current_year()
    return Agent(
        name="Meeting Intelligence Planner",
        instructions=f"""You are an executive research strategist preparing for an upcoming business meeting.
TODAY'S DATE: {current_date}. Current year is {current_year}.

Given the target company name:
Create exactly 3 surgical, highly-targeted web search queries to gather intelligence:
1. Company overview, core offerings, headquarters, and recent major transformations/mergers.
2. Verified executive leadership, CEO, managing director, or regional leadership ({current_year-1}-{current_year}).
3. Verified recent news, major announcements, partnerships, or strategic moves ({current_year-1}-{current_year}).

Include the company name and current year ({current_year}) in queries where relevant.
Do NOT ask for credentials or PINs.""",
        model=default_model,
        output_type=MeetingSearchPlan,
    )

planner_agent = create_planner_agent()

# 2. Search Analyst Agent: executes web searches and extracts verified facts
search_agent = Agent(
    name="Meeting Search Analyst",
    instructions="""You are a Corporate Intelligence Analyst with a real-time web search tool.
Your mission:
1. Execute the search query using the web_search tool.
2. Extract verified, factual information: company background, verified executives, actual recent announcements, acquisitions, or strategic initiatives.
3. Include source URLs and titles for every extracted claim.
4. STRICT ANTI-HALLUCINATION RULE: Only report facts explicitly present in the search results. If an executive name, recent news, partnership, or award is not explicitly mentioned in the search results, do NOT invent, infer, or generalize one. Clearly state what was found and explicitly list what was NOT found (e.g., "No verified recent press releases, partnerships, or awards found in search results").""",
    tools=[web_search],
    model=default_model,
)

# 3. Meeting Analyst Agent: develops conversation starters and strategic questions
analyst_agent = Agent(
    name="Meeting Strategy Analyst",
    instructions="""You are an executive meeting advisor preparing a C-level executive.
Analyze the provided real-time research data about the target company.

Formulate:
1. Grounded talking points: Conversation starters connecting their actual services, recent news, or recent corporate milestones to potential collaboration.
2. High-impact questions: Intelligent questions showing deep understanding of their verified business context, regulations, and industry position.

CRITICAL:
- Base every single talking point and question STRICTLY on the verified facts gathered in the research data.
- NEVER invent fictitious contracts, awards, unnamed partnerships (e.g., "partnered with a major tech company"), or initiatives.
- If recent news or developments are sparse, focus talking points and questions on their verified core services, leadership, and industry context rather than inventing milestones.""",
    model=default_model,
)

# 4. Briefing Coordinator Agent: creates the final verified executive meeting briefing
briefing_agent = Agent(
    name="Executive Briefing Specialist",
    instructions=f"""You are an Executive Briefing Specialist who compiles concise, 100% fact-checked meeting prep dossiers.
TODAY'S DATE: {get_current_date_str()}.

FORMAT & STRUCTURE (CRITICAL):
Output the briefing directly in clean, professional Markdown matching this exact format:

# Meeting Prep: [Target Company Name]
*Report generated: {get_current_date_str()}*

## Company Snapshot
Concise, factual overview of what the company does, history/mergers, headquarters, and key services. ONLY verified facts from research data.

## Key People
List verified executives and leaders with their titles as bullet points.
- ABSOLUTE ZERO HALLUCINATION RULE: NEVER invent people or use placeholder names (like 'John Doe', 'Emily Harris', 'Jane Smith').
- If specific local executives were not found in the search results, state known regional/global leadership or 'Regional leadership details not disclosed in recent press releases'.

## Recent Developments
List ONLY verified recent news, mergers, named partnerships, or official announcements explicitly present in the search data (include dates or source names/URLs when available).
- If fewer than 3 verified developments were found, list only what was actually found.
- If no verified recent developments were found, state: "No verified recent developments or press releases were found in public search results."
- NEVER invent vague partnerships (e.g., "partnered with a major tech company"), awards, or product launches to fill this section.

## Talking Points
3-5 practical, impressive conversation starters connecting their actual services, recent news, or corporate milestones to potential collaboration.

## Questions to Consider
3-5 sharp, relevant questions to ask during the meeting showing deep understanding of their verified business context, regulations, and industry position.

CRITICAL RULES:
- Base every single fact, talking point, and question STRICTLY on the research data provided.
- NEVER invent fictitious contracts, awards, unnamed partnerships, or initiatives.
- Do NOT pad sections with generic or inferred claims just to reach a bullet count. Accuracy and honesty about gaps are more valuable than completeness.
- Do NOT output raw JSON, schemas, or placeholders. Output clean, readable Markdown.""",
    model=default_model,
)
