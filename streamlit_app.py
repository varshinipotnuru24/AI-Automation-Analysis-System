"""Streamlit interface for the AI Automation Analysis System."""

from html import escape

import streamlit as st

from modules.task_runner import run_task
from run_task1 import TASK_CONFIG as ECOMMERCE_TASK
from run_task2 import TASK_CONFIG as MEDICAL_TASK
from run_task3 import TASK_CONFIG as QUANTUM_TASK

st.set_page_config(
    page_title="AI Automation Analysis System",
    layout="wide",
    initial_sidebar_state="expanded",
)

TASKS = {
    "E-commerce AI Automation": {
        "criticality": "Medium criticality",
        "description": (
            "Evaluate AI automation opportunities in e-commerce operations, "
            "including benefits, risks and safeguards."
        ),
        "config": ECOMMERCE_TASK,
    },
    "Medical AI Automation": {
        "criticality": "High criticality",
        "description": (
            "Evaluate medical AI automation feasibility, patient safety, risks "
            "and the importance of human oversight."
        ),
        "config": MEDICAL_TASK,
    },
    "AI vs Quantum Computing": {
        "criticality": "Technology comparison",
        "description": (
            "Compare conventional AI and quantum computing across five dimensions "
            "and evaluate their potential applications."
        ),
        "config": QUANTUM_TASK,
    },
}

NAVIGATION_OPTIONS = ["Dashboard", *TASKS]


def select_task(task_name):
    """Select an allowlisted task from a dashboard card."""

    st.session_state.navigation = task_name


def invoke_task(task_config: dict):
    """Call run_task with only its supported keyword arguments."""

    return run_task(
        task_number=task_config["task_number"],
        report_name=task_config["report_name"],
        prompt_function=task_config["prompt_function"],
        validation_function=task_config["validation_function"],
    )


def _read_int_metric(source, key: str) -> int | None:
    """Safely read a non-boolean integer metric from a mapping or object."""

    if source is None:
        return None
    value = source.get(key) if isinstance(source, dict) else getattr(source, key, None)
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    return value


def _format_usage_summary(usage_metadata) -> dict[str, int]:
    """Extract safe, non-sensitive token counts for display."""

    if not usage_metadata:
        return {}

    summary: dict[str, int] = {}
    for field in ("input_tokens", "output_tokens", "total_tokens"):
        value = _read_int_metric(usage_metadata, field)
        if value is not None:
            summary[field] = value

    details = (
        usage_metadata.get("input_token_details")
        if isinstance(usage_metadata, dict)
        else getattr(usage_metadata, "input_token_details", None)
    )
    cache_read = _read_int_metric(details, "cache_read")
    if cache_read is not None:
        summary["cache_read"] = cache_read

    return summary


def render_validation_results(validation_results):
    """Show validation checks in a compact, readable form."""

    st.subheader("Report Quality Check")
    for item in validation_results or []:
        if not isinstance(item, (tuple, list)) or len(item) != 2:
            continue
        is_valid, message = item
        status = "Passed" if is_valid else "Failed"
        status_class = "passed" if is_valid else "failed"
        st.markdown(
            f"""<div class="quality-row">
            <span class="quality-status {status_class}">{status}</span>
            <span>{escape(str(message))}</span>
            </div>""",
            unsafe_allow_html=True,
        )

    st.caption("These structural checks do not verify the factual accuracy of the report.")


def render_result(task_key, task):
    """Render the most recent result for the currently selected task."""

    result = st.session_state.get("last_result")
    if not result or st.session_state.get("last_task_key") != task_key:
        return

    st.divider()
    st.header("Analysis results")

    if not getattr(result, "success", False):
        error_text = getattr(result, "error_message", None)
        st.error(
            error_text
            or "The analysis could not be completed. Please try again.",
        )
        return

    report_text = getattr(result, "report_text", None) or ""
    validation_results = getattr(result, "validation_results", None)
    usage_metadata = getattr(result, "usage_metadata", None)
    report_path = getattr(result, "report_path", None)
    report_name = task["config"].get("report_name", "task_report")

    st.caption(f"Report for: {task_key}")
    st.subheader("Generated report")
    st.markdown(report_text or "No report text was returned.")

    if report_path is None:
        st.warning(
            "The report was generated but could not be saved. "
            "You can still download it below."
        )

    render_validation_results(validation_results)

    usage_summary = _format_usage_summary(usage_metadata)
    if usage_summary or report_path:
        with st.expander("Technical Details", expanded=False):
            if usage_summary:
                cols = st.columns(len(usage_summary))
                for col, (label, value) in zip(cols, usage_summary.items()):
                    col.metric(label.replace("_", " ").title(), value)
            if report_path:
                saved_name = getattr(report_path, "name", str(report_path))
                st.caption(f"Saved report: {saved_name}")

    st.download_button(
        label="Download report (.txt)",
        data=report_text.encode("utf-8"),
        file_name=f"{report_name}_analysis_report.txt",
        mime="text/plain;charset=utf-8",
        use_container_width=True,
    )


st.markdown(
    """
    <style>
        .block-container {max-width: 1180px; padding-top: 2.25rem;}
        [data-testid="stSidebar"] {
            background-color: #102B4C;
        }
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] span {
            color: #F7FAFC;
        }
        .analysis-card {
            min-height: 186px;
            padding: 1.4rem;
            border: 1px solid #D8E0EA;
            border-radius: 10px;
            background-color: #FFFFFF;
            box-sizing: border-box;
        }
        .analysis-card h3 {
            margin: 0 0 .65rem;
            color: #172033;
            font-size: 1.1rem;
            line-height: 1.35;
        }
        .analysis-card .criticality {
            margin: 0 0 .8rem;
            color: #1F5FAA;
            font-size: .88rem;
            font-weight: 600;
        }
        .analysis-card .description {
            margin: 0;
            color: #5E6B7A;
            font-size: .94rem;
            line-height: 1.55;
        }
        .quality-row {
            display: flex;
            gap: .65rem;
            align-items: baseline;
            margin: .35rem 0;
            color: #5E6B7A;
            font-size: .9rem;
        }
        .quality-status {
            min-width: 3.75rem;
            font-weight: 700;
        }
        .quality-status.passed {color: #1B7F4B;}
        .quality-status.failed {color: #B42318;}
        .stButton > button {min-height: 2.7rem; font-weight: 600;}
        a.stHeadingAnchor {display: none !important;}
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.title("AI Automation Analysis System")
    st.caption("Structured automation feasibility assessments.")
    selected_task_key = st.radio(
        "Navigation",
        options=NAVIGATION_OPTIONS,
        label_visibility="collapsed",
        key="navigation",
    )

st.title("AI Automation Analysis System")
st.write(
    "Evaluate automation opportunities, safety considerations, and emerging technology applications."
)

if selected_task_key == "Dashboard":
    st.subheader("Available analyses")
    columns = st.columns(3)
    for column, (name, task) in zip(columns, TASKS.items()):
        with column:
            st.markdown(
                f"""<div class="analysis-card">
                <h3>{name} Analysis</h3>
                <p class="criticality">{task['criticality']}</p>
                <p class="description">{task['description']}</p>
                </div>""",
                unsafe_allow_html=True,
            )
            st.button(
                "Open analysis",
                key=f"open_{name}",
                on_click=select_task,
                args=(name,),
                use_container_width=True,
            )
else:
    selected_task = TASKS[selected_task_key]
    st.divider()
    st.header(selected_task_key)
    st.caption(selected_task["criticality"])
    st.write(selected_task["description"])

    if st.button("Run analysis", type="primary", use_container_width=True):
        with st.spinner("Generating the structured analysis with Gemini..."):
            st.session_state.last_result = invoke_task(selected_task["config"])
            st.session_state.last_task_key = selected_task_key

    render_result(selected_task_key, selected_task)