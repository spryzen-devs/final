"""Streamlit app for Education Fair Aid - Schema-agnostic fairness engine."""

import sys
from pathlib import Path

# Ensure project root is on path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st
import pandas as pd
import numpy as np

from app.config import ConceptualRole
from src.fairness import get_fairness_band
from app.models import ParsedDataset, FairnessReport, RegionResult
from src.csv_reader import read_csv
from src.semantic_mapping import map_columns_to_roles, get_role_to_column
from src.pipeline import run_pipeline
from src.allocation import conservative_reallocation

st.set_page_config(
    page_title="Education Fair Aid",
    page_icon="📚",
    layout="wide",
)

# Custom CSS - policy-tool aesthetic, clean, neutral
st.markdown("""
<style>
    .main { background-color: #f8f9fa; }
    h1 { color: #2c3e50; font-weight: 600; }
    h2, h3 { color: #34495e; }
    .metric-card {
        background: white;
        padding: 1rem 1.5rem;
        border-radius: 8px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.08);
        margin-bottom: 1rem;
    }
    .critical { color: #c0392b; font-weight: 600; }
    .needs-improvement { color: #d35400; font-weight: 600; }
    .fair { color: #27ae60; font-weight: 600; }
    .stDataFrame { font-size: 0.9rem; }
</style>
""", unsafe_allow_html=True)


def render_upload():
    """Screen 1: CSV Upload."""
    st.title("📚 Education Fair Aid")
    st.markdown("Schema-agnostic fairness engine for education aid distribution.")
    
    uploaded = st.file_uploader("Upload CSV", type=["csv"], help="Any CSV with region, aid, population, and education indicators.")
    
    if uploaded:
        try:
            parsed = read_csv(uploaded)
            st.session_state["parsed"] = parsed
            st.session_state["uploaded_file"] = uploaded
            st.success(f"Loaded {len(parsed.df)} rows, {len(parsed.raw_columns)} columns.")
            st.dataframe(parsed.df.head(10), use_container_width=True)
        except Exception as e:
            st.error(f"Could not parse CSV: {e}")


def render_column_confirmation():
    """Screen 2: Column Meaning Confirmation."""
    parsed: ParsedDataset | None = st.session_state.get("parsed")
    if not parsed:
        return
    
    st.title("Column Meaning Confirmation")
    st.markdown("Review and override automatic column-to-concept mapping.")
    
    mappings = map_columns_to_roles(parsed)
    role_to_col = get_role_to_col_with_defaults(mappings, parsed)
    
    overrides = {}
    cols = st.columns(2)
    for i, role in enumerate(ConceptualRole):
        with cols[i % 2]:
            options = ["(Auto)"] + list(parsed.raw_columns)
            current = role_to_col.get(role.value) or "(Auto)"
            idx = options.index(current) if current in options else 0
            sel = st.selectbox(
                f"**{role.value}**",
                options,
                index=idx,
                help=f"Which column represents {role.value.lower()}?",
            )
            if sel != "(Auto)":
                overrides[role.value] = sel
    
    st.session_state["role_overrides"] = overrides if any(v != "(Auto)" for v in [overrides.get(r.value) for r in ConceptualRole]) else {}
    
    if st.button("Confirm & Run Analysis"):
        st.session_state["step"] = "dashboard"


def get_role_to_col_with_defaults(mappings: dict, parsed: ParsedDataset) -> dict:
    """Get role -> column with fallbacks for UI display."""
    rtc = get_role_to_column(mappings)
    for role in ConceptualRole:
        if role.value not in rtc and parsed.raw_columns:
            rtc[role.value] = "(Auto)"
    return rtc


def run_analysis():
    """Run pipeline; re-runs when overrides or disaster_mode change."""
    uploaded = st.session_state.get("uploaded_file")
    overrides = st.session_state.get("role_overrides", {})
    disaster = st.session_state.get("disaster_mode", False)
    
    if not uploaded:
        return None
    
    uploaded.seek(0)
    try:
        parsed, report, role_used = run_pipeline(
            uploaded,
            role_overrides=overrides if overrides else None,
            disaster_mode=disaster,
        )
        st.session_state["report"] = report
        st.session_state["role_used"] = role_used
        st.session_state["parsed_final"] = parsed
        return report
    except Exception as e:
        st.error(f"Pipeline error: {e}")
        import traceback
        st.code(traceback.format_exc())
        return None


def render_dashboard():
    """Screen 3: Bias & Fairness Dashboard."""
    report = run_analysis()
    if not report:
        st.warning("Run analysis first (confirm column mapping).")
        return
    
    st.title("Fairness Dashboard")
    
    # Overall metrics
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Total Budget", f"{report.total_budget:,.0f}")
    with c2:
        band = get_fairness_band(report.overall_fairness)
        st.metric("Overall Fairness", f"{report.overall_fairness:.1f} ({band})")
    with c3:
        st.metric("Regions", len(report.region_results))
    with c4:
        st.metric("Left-Out Regions", len(report.left_out_regions))
    
    # Fairness score distribution
    scores = [r.fairness_score for r in report.region_results]
    st.bar_chart(pd.Series(scores, index=[r.region_name for r in report.region_results]))
    
    # Table
    df_dash = pd.DataFrame([
        {
            "Region": r.region_name,
            "Population": f"{r.population:,.0f}",
            "Aid": f"{r.aid:,.0f}",
            "Aid/Student": f"{r.aid_per_student:.2f}",
            "Need": f"{r.education_need:.2f}",
            "Fairness": f"{r.fairness_score:.1f}",
            "Band": get_fairness_band(r.fairness_score),
            "Left-Out": "⚠️" if r.is_left_out else "",
        }
        for r in report.region_results
    ])
    st.dataframe(df_dash, use_container_width=True, hide_index=True)


def render_left_out():
    """Screen 4: Left-Out Regions Panel."""
    report = run_analysis()
    if not report or not report.left_out_regions:
        st.info("No left-out regions detected, or run analysis first.")
        return
    
    st.title("Left-Out Regions")
    st.markdown("Regions with high need, low fairness, and uncertain data.")
    
    for r in report.left_out_regions:
        with st.expander(f"⚠️ {r.region_name} - Need: {r.education_need:.2f}, Fairness: {r.fairness_score:.1f}"):
            st.write(f"- Population: {r.population:,.0f}")
            st.write(f"- Current Aid: {r.aid:,.0f}")
            st.write(f"- Ideal Aid: {r.ideal_aid:,.0f}" if r.ideal_aid else "-")
            st.write(f"- Aid Gap: {r.aid_gap:,.0f}" if r.aid_gap else "-")


def render_reallocation():
    """Screen 5: Reallocation Suggestions."""
    report = run_analysis()
    if not report:
        return

    st.title("Reallocation Suggestions")
    st.markdown("Move aid from overserved regions to underserved ones. Limits: up to 25% of surplus reallocated; no region loses more than 10%.")

    if st.button("Compute Reallocation"):
        new_report, summary = conservative_reallocation(report)
        st.session_state["realloc_report"] = new_report
        st.session_state["realloc_summary"] = summary

    if "realloc_summary" in st.session_state:
        s = st.session_state["realloc_summary"]
        nr = st.session_state.get("realloc_report")
        orig_report = st.session_state.get("report")

        if nr and orig_report:
            before_aid = {r.region_id: r.aid for r in orig_report.region_results}
            surplus_ids = {r.region_id for r in orig_report.region_results if r.aid_gap and r.aid_gap < 0}
            deficit_ids = {r.region_id for r in orig_report.region_results if r.aid_gap and r.aid_gap > 0}

            # --- Summary ---
            amount = s.get("reallocated_amount", 0)
            raw_before = s.get("worst_aid_per_need_before", 0)
            raw_after = s.get("worst_aid_per_need_after", 0)
            pct = s.get("raw_pct_improvement", 0)

            st.success(
                f"**Reallocated {amount:,.0f}** from {s.get('surplus_regions', 0)} overserved regions "
                f"to {s.get('deficit_regions', 0)} underserved regions."
            )
            st.markdown(
                f"The most underserved region's aid-per-need ratio improved from **{raw_before:.2f}** to **{raw_after:.2f}** "
                f"({'+' if pct >= 0 else ''}{pct:.1f}% improvement)."
            )

            # --- Metrics ---
            c1, c2, c3 = st.columns(3)
            with c1:
                st.metric("Amount moved", f"{amount:,.0f}")
            with c2:
                st.metric("Donors (gave aid)", s.get("surplus_regions", 0))
            with c3:
                st.metric("Recipients (received aid)", s.get("deficit_regions", 0))

            # --- Tables (separate donors vs recipients) ---
            st.subheader("Regions that gave aid (donors)")
            donor_rows = [
                {
                    "Region": r.region_name,
                    "Before": f"{before_aid.get(r.region_id, r.aid):,.0f}",
                    "After": f"{r.aid:,.0f}",
                    "Change": f"{r.aid - before_aid.get(r.region_id, r.aid):,.0f}",
                }
                for r in nr.region_results if r.region_id in surplus_ids
            ]
            if donor_rows:
                st.dataframe(pd.DataFrame(donor_rows), use_container_width=True, hide_index=True)

            st.subheader("Regions that received aid (recipients)")
            recipient_rows = [
                {
                    "Region": r.region_name,
                    "Before": f"{before_aid.get(r.region_id, r.aid):,.0f}",
                    "After": f"{r.aid:,.0f}",
                    "Change": f"+{r.aid - before_aid.get(r.region_id, r.aid):,.0f}",
                }
                for r in nr.region_results if r.region_id in deficit_ids
            ]
            if recipient_rows:
                st.dataframe(pd.DataFrame(recipient_rows), use_container_width=True, hide_index=True)


def render_disaster_toggle():
    """Disaster mode toggle in sidebar."""
    st.sidebar.header("Settings")
    disaster = st.sidebar.checkbox(
        "Disaster Mode",
        value=st.session_state.get("disaster_mode", False),
        help="Reprioritize crisis-hit regions (if disaster/crisis column exists)",
    )
    st.session_state["disaster_mode"] = disaster
    if disaster:
        st.sidebar.caption("Adjusted need = need × (1 + disaster severity)")


def main():
    render_disaster_toggle()
    
    step = st.session_state.get("step", "upload")
    
    if step == "upload":
        render_upload()
        if st.session_state.get("parsed"):
            if st.button("Next: Confirm Columns"):
                st.session_state["step"] = "confirm"
                st.rerun()
    
    elif step == "confirm":
        render_column_confirmation()
    
    elif step == "dashboard":
        # Clear report cache when switching
        if "report" in st.session_state and st.session_state.get("prev_step") != "dashboard":
            pass
        st.session_state["prev_step"] = "dashboard"
        
        tabs = st.tabs(["Dashboard", "Left-Out Regions", "Reallocation"])
        with tabs[0]:
            render_dashboard()
        with tabs[1]:
            render_left_out()
        with tabs[2]:
            render_reallocation()
        
        if st.sidebar.button("← Back to Column Mapping"):
            st.session_state["step"] = "confirm"
            if "report" in st.session_state:
                del st.session_state["report"]
            st.rerun()


if __name__ == "__main__":
    main()
