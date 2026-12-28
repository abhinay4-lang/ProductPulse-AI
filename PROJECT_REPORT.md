# ProductPulse — Capstone Project Report

## 1. Business context

StudyBuddy is an AI study-planning product for university students. Its users add academic work and study sessions, but feedback shows that many still miss deadlines and cannot easily tell whether their weekly study plan is on track. Product teams need a quick, explainable method for turning feedback and competitor information into an implementable roadmap.

## 2. Stakeholders

| Stakeholder | Need |
| --- | --- |
| Students | Fewer missed deadlines and a realistic study routine |
| Product manager | Evidence-based feature priority and a clear PRD |
| Engineering team | A small, capacity-aware sprint backlog |
| Academic mentors | A simpler way to guide students who are falling behind |

## 3. Problem statement

How might StudyBuddy help students act on deadlines and maintain study consistency, while helping the product team turn scattered signals into a defensible two-week roadmap?

## 4. Objectives

1. Find the most repeated customer pain points.
2. Identify a clear competitor gap.
3. Prioritise feature ideas objectively using RICE.
4. Produce a concise PRD and sprint plan.
5. Keep a human product manager in control of final approval.

## 5. Multi-agent design

ProductPulse uses a **manager-style orchestration** pattern because the coordinator must retain responsibility for the final business recommendation. Specialists handle bounded tasks, and their Pydantic-validated output becomes context for the next stage.

~~~mermaid
flowchart TD
    G["Product goal"] --> C["Coordinator"]
    C --> F["Feedback Analyst"]
    C --> K["Competitor Analyst"]
    F --> P["Prioritisation Agent"]
    K --> P
    P --> R["PRD Writer"]
    R --> S["Sprint Planner"]
    S --> H["Human approval"]
    H --> O["Final roadmap report"]
~~~

The code also has an **Intake Router** with SDK handoffs. It is useful for a live demonstration where a narrow request such as “analyse feedback only” is transferred directly to the relevant specialist.

## 6. Agent responsibilities

| Agent | Inputs | Decision / output |
| --- | --- | --- |
| Feedback Analyst | feedback.csv | Repeated themes, sentiment, evidence, recommendation |
| Competitor Analyst | competitors.json | Strength, gap, opportunity, positioning |
| Feature Prioritisation Agent | Feature requests + previous analysis | RICE-ranked feature list |
| PRD Writer | Goal + validated analysis | User stories, criteria, metrics, risks |
| Sprint Planner | PRD + capacity | Committed and stretch tasks |
| Coordinator | All validated results | Executive summary and next action |

## 7. Tools and data

The project exposes six local function tools to the Agents SDK. CSV/JSON are intentionally used instead of live external APIs: the demo is reproducible, explainable, and does not depend on network access.

| Tool | Input | Output |
| --- | --- | --- |
| Customer feedback loader | None | Feedback JSON |
| Feature request loader | None | Feature request JSON |
| Competitor loader | None | Competitor JSON |
| RICE calculator | Reach, impact, confidence, effort | RICE score |
| Capacity checker | Task list, capacity | Fit / remaining points |
| Approved report exporter | Approved Markdown | Saved report path |

## 8. Context, memory, and control

- **Short-term memory/context:** every stage receives validated Pydantic output from earlier stages.
- **Session persistence:** the current WorkflowResult is held in Streamlit session state until the page is refreshed.
- **Structured outputs:** every agent has a required Pydantic output schema.
- **Human-in-the-loop:** a report cannot be saved or downloaded until the user explicitly checks approval and clicks the approval button.
- **Error handling:** missing API key and invalid AI responses become clear UI errors. Demo Mode works without an API key.

## 9. Demonstration plan (5–7 minutes)

1. State the StudyBuddy problem and stakeholders.
2. Enter the product goal in Streamlit.
3. Run Demo Mode and explain that it provides a reproducible fallback.
4. Review the feedback themes and one competitor gap.
5. Explain the RICE table and why deadline reminders are highest priority.
6. Open the generated PRD and acceptance criteria.
7. Show the sprint capacity bar and stretch tasks.
8. Approve and download the final report.
9. Briefly show AI-Assisted Mode configuration and explain that it runs the same stages with OpenAI Agents SDK agents.

## 10. Suggested 10-slide presentation

1. Title: ProductPulse — AI Product Manager
2. StudyBuddy business problem
3. Stakeholders and objectives
4. Multi-agent architecture diagram
5. Agent roles and handoffs
6. Local tools and structured data
7. Feedback + competitor insights
8. RICE prioritisation result
9. PRD + sprint plan + human approval
10. Demo, limitations, and future scope

## 11. Limitations and future scope

- Current data is small and synthetic; connect real survey, support-ticket, and analytics sources next.
- Long-term user preference memory can be added with a database or vector store.
- Add role-based approval and audit logs for enterprise use.
- Add evaluation datasets to score the quality of priorities and PRDs across different product goals.

