"""Streamlit interface for the ProductPulse AI Product Manager capstone."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from services.reporting import save_approved_report
from services.workflow import (
    WorkflowRuntimeError,
    is_api_key_available,
    run_ai_workflow,
    run_demo_workflow,
)


DEFAULT_GOAL = (
    "Create a two-week roadmap for StudyBuddy, an AI study-planning app. "
    "Prioritise reducing missed deadlines and improving study consistency."
)


st.set_page_config(page_title="ProductPulse", page_icon="🧭", layout="wide")


ACCENT = "#0F766E"

HEADER_HTML = """
<div style="background:linear-gradient(120deg,#0F766E,#1E3A8A);
            padding:1.4rem 1.8rem;border-radius:14px;margin-bottom:1rem;">
  <h1 style="color:#FFFFFF;margin:0;padding:0;">🧭 ProductPulse</h1>
  <p style="color:#E0F2F1;margin:0.4rem 0 0;">
    From customer feedback to an approved, capacity-aware roadmap.
  </p>
</div>
"""


def reset_approval() -> None:
    st.session_state.approved_report = None
    st.session_state.report_content = None


def render_feedback(result: object) -> None:
    feedback = result.feedback
    st.metric("Feedback items analysed", feedback.total_feedback_items)
    st.metric("Average rating", f"{feedback.average_rating}/5")
    st.info(feedback.key_insight)
    rows = [
        {
            "Theme": item.theme,
            "Signals": item.frequency,
            "Sentiment": item.sentiment.title(),
            "Evidence": item.evidence,
            "Recommendation": item.recommendation,
        }
        for item in feedback.top_themes
    ]
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")


def render_competitors(result: object) -> None:
    st.write(result.competitor.positioning_statement)
    for insight in result.competitor.insights:
        with st.expander(insight.competitor, expanded=True):
            st.write(f"**Strength:** {insight.strength}")
            st.write(f"**Gap:** {insight.gap}")
            st.success(f"**ProductPulse opportunity:** {insight.opportunity_for_us}")


def render_priorities(result: object) -> None:
    rows = [
        {
            "Feature": item.feature,
            "Source": item.source,
            "Reach": item.reach,
            "Impact": item.impact,
            "Confidence": f"{item.confidence:.0%}",
            "Effort": item.effort,
            "RICE score": item.rice_score,
            "Rationale": item.rationale,
        }
        for item in result.prioritization.ranked_features
    ]
    table = pd.DataFrame(rows).sort_values("RICE score", ascending=False)
    st.bar_chart(table, x="Feature", y="RICE score", color=ACCENT, horizontal=True)
    st.dataframe(table, hide_index=True, width="stretch")
    st.download_button(
        "Download backlog (CSV)",
        data=table.to_csv(index=False),
        file_name="rice_backlog.csv",
        mime="text/csv",
    )
    st.success("Build now: " + " · ".join(result.prioritization.recommended_now))
    st.caption("Defer: " + " · ".join(result.prioritization.deferred_features))
    st.write(result.prioritization.decision_summary)


def render_prd(result: object) -> None:
    prd = result.prd
    st.subheader(prd.title)
    st.write(prd.problem_statement)
    left, right = st.columns(2)
    with left:
        st.markdown("**Goals**")
        for item in prd.goals:
            st.write(f"- {item}")
    with right:
        st.markdown("**Non-goals**")
        for item in prd.non_goals:
            st.write(f"- {item}")
    st.markdown("**User stories and acceptance criteria**")
    for story in prd.user_stories:
        with st.expander(story.story):
            for criterion in story.acceptance_criteria:
                st.write(f"- {criterion}")
    st.markdown("**Success metrics**")
    st.write("\n".join(f"- {metric}" for metric in prd.success_metrics))
    st.markdown("**Risks and mitigations**")
    st.write("\n".join(f"- {risk}" for risk in prd.risks_and_mitigations))


def render_sprint(result: object) -> None:
    sprint = result.sprint
    st.subheader(sprint.sprint_goal)
    st.progress(min(sprint.committed_points / sprint.capacity_points, 1.0))
    st.caption(
        f"{sprint.committed_points} of {sprint.capacity_points} capacity points committed"
    )
    rows = [
        {
            "Task": task.task,
            "Feature": task.linked_feature,
            "Owner": task.owner,
            "Points": task.estimate_points,
            "Definition of done": task.done_when,
        }
        for task in sprint.tasks
    ]
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    if sprint.stretch_tasks:
        st.markdown("**Stretch tasks (not committed)**")
        st.write(
            "\n".join(
                f"- {task.task} — {task.estimate_points} points"
                for task in sprint.stretch_tasks
            )
        )
    st.markdown("**Dependencies**")
    st.write("\n".join(f"- {note}" for note in sprint.dependency_notes))


def main() -> None:
    if "workflow_result" not in st.session_state:
        st.session_state.workflow_result = None
    if "approved_report" not in st.session_state:
        st.session_state.approved_report = None
    if "report_content" not in st.session_state:
        st.session_state.report_content = None

    st.markdown(HEADER_HTML, unsafe_allow_html=True)

    with st.sidebar:
        st.header("Run settings")
        execution_mode = st.radio(
            "Execution mode",
            options=["Demo Mode", "AI-Assisted Mode"],
            help="Demo Mode is deterministic and needs no API key. AI-Assisted Mode runs the Agents SDK.",
        )
        capacity = st.slider("Sprint capacity (story points)", min_value=8, max_value=30, value=20)
        if execution_mode == "AI-Assisted Mode":
            if is_api_key_available():
                st.success("OPENAI_API_KEY found.")
            else:
                st.warning("No API key found. Add one to .env before using this mode.")
        st.divider()
        st.caption("Human approval is required before a report can be exported.")

    with st.form("roadmap_form"):
        goal = st.text_area("Product goal", value=DEFAULT_GOAL, height=110)
        submitted = st.form_submit_button("Generate product roadmap", type="primary")

    if submitted:
        reset_approval()
        try:
            with st.spinner("ProductPulse is analysing the roadmap..."):
                if execution_mode == "AI-Assisted Mode":
                    st.session_state.workflow_result = run_ai_workflow(goal, capacity)
                else:
                    st.session_state.workflow_result = run_demo_workflow(goal, capacity)
            st.success("Roadmap generated.")
        except WorkflowRuntimeError as error:
            st.error(str(error))
        except Exception as error:
            st.error(f"Unable to generate the roadmap: {error}")

    result = st.session_state.workflow_result
    if result is None:
        st.info("Enter a product goal and select **Generate product roadmap** to begin.")
        return

    st.caption(f"Showing **{result.mode}** results")
    st.subheader("Executive decision")
    st.write(result.coordinator.executive_summary)
    st.success(result.coordinator.recommended_next_action)

    tabs = st.tabs(
        [
            "Feedback Analysis",
            "Competitor Insights",
            "RICE Prioritisation",
            "PRD",
            "Sprint Plan",
            "Approval & Export",
        ]
    )
    with tabs[0]:
        render_feedback(result)
    with tabs[1]:
        render_competitors(result)
    with tabs[2]:
        render_priorities(result)
    with tabs[3]:
        render_prd(result)
    with tabs[4]:
        render_sprint(result)
    with tabs[5]:
        st.markdown("### Human approval gate")
        st.write(
            "Review the roadmap above. Export is intentionally disabled until a human explicitly "
            "approves the proposed plan."
        )
        approved = st.checkbox("I approve this roadmap for export.")
        if approved and st.button("Approve and prepare report", type="primary"):
            report_path, content = save_approved_report(result)
            st.session_state.approved_report = str(report_path)
            st.session_state.report_content = content
            st.success("Approved report prepared.")
        if st.session_state.report_content:
            st.download_button(
                "Download approved Markdown report",
                data=st.session_state.report_content,
                file_name="productpulse_roadmap_report.md",
                mime="text/markdown",
            )
            st.caption(f"Local copy: {st.session_state.approved_report}")
        st.markdown("**Coordinator reasoning trace**")
        for index, step in enumerate(result.coordinator.reasoning_trace, start=1):
            st.write(f"{index}. {step}")


if __name__ == "__main__":
    main()

