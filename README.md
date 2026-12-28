# 🧭 ProductPulse

A multi-agent AI product manager. It turns customer feedback, competitor research and feature requests into a RICE-ranked backlog, a short PRD and a capacity-aware sprint plan, with human approval before export.

## Features

- Feedback theme analysis and competitor gap insights
- RICE prioritisation with a ranked bar chart and CSV export
- Auto-generated PRD with user stories and acceptance criteria
- Sprint plan that respects your story-point capacity
- Approval gate before the Markdown report can be downloaded
- Demo Mode that needs no API key

## Tech stack

| Layer | Technology | Why |
| --- | --- | --- |
| Interface | Streamlit | Fast business dashboard with tabs, tables, approval control, and downloads |
| Agent orchestration | OpenAI Agents SDK | Specialised agents, function tools, manager-style coordination, and a handoff router |
| Language | Python 3.10+ | Readable and ideal for a student capstone |
| Data | Local CSV + JSON | Reproducible demo with no external data dependency |
| Validation | Pydantic | Structured outputs between agents |
| Analysis | Pandas | Dashboard tables |

## Quick start

~~~bash
python -m venv .venv
source .venv/bin/activate        # Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
~~~

For **AI-Assisted Mode**, copy `.env.example` to `.env`, add your `OPENAI_API_KEY` and restart the app.

Run the tests with `python -m pytest`.

## Architecture

~~~mermaid
flowchart LR
    U["Product manager enters goal"] --> UI["Streamlit dashboard"]
    UI --> C["ProductPulse Coordinator"]
    C --> F["Feedback Analyst"]
    C --> M["Competitor Analyst"]
    C --> P["Feature Prioritisation Agent"]
    P --> W["PRD Writer"]
    W --> S["Sprint Planner"]
    F --> D1[("feedback.csv")]
    M --> D2[("competitors.json")]
    P --> D3[("feature_requests.csv")]
    S --> A["Human approval gate"]
    A --> R["Downloadable roadmap report"]
~~~

The AI-Assisted Mode runs specialists sequentially with typed context, so each agent receives verified output from the previous step. The Coordinator is also configured as a manager agent with specialist agents available as tools. An Intake Router demonstrates direct SDK handoffs for focused one-agent questions.

## Agent team

| Agent | Responsibility | Output |
| --- | --- | --- |
| Coordinator | Synthesises specialist results into an executive decision | Executive summary and decision trace |
| Feedback Analyst | Finds recurring user problems | Feedback themes |
| Competitor Analyst | Finds market gaps and positioning | Competitor comparison |
| Feature Prioritisation Agent | Calculates RICE and chooses what to build | Ranked feature backlog |
| PRD Writer | Creates product requirements and acceptance criteria | PRD |
| Sprint Planner | Converts work into a capacity-aware plan | Two-week sprint backlog |

## Tools

| Tool | Purpose |
| --- | --- |
| fetch_customer_feedback | Reads local customer feedback |
| fetch_feature_requests | Reads feature requests and RICE inputs |
| fetch_competitor_research | Reads competitor research |
| score_feature_with_rice | Calculates feature priority |
| validate_sprint_capacity | Confirms planned points fit capacity |
| save_approved_report | Saves a Markdown report after approval |

## Project layout

~~~text
ProductPulse/
├── app.py
├── .streamlit/          # Theme colors
├── productpulse_agents/ # SDK agent definitions
├── data/                # Reproducible local demo data
├── models/              # Pydantic structured-output schemas
├── services/            # Workflow and report generation
├── tools/               # Local function tools for agents
├── tests/               # Offline tests
├── PROJECT_REPORT.md    # Business analysis and presentation outline
└── requirements.txt
~~~

