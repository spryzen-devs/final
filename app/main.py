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


def render_sample_dashboard():
    """Screen 0: Sample Dashboard - Demo data showing disaster patterns in India."""
    from app import demo_data
    
    # Header
    st.title("🌏 Disaster Management in India")
    st.markdown("### Sample Analysis Dashboard")
    
    # Demo badge
    st.info("**📊 DEMO DATA** - This dashboard uses sample data to demonstrate disaster patterns in India. Upload your own dataset below to perform real analysis.")
    
    st.markdown("---")
    
    # Overview metrics
    overview = demo_data.get_sample_overview()
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Annual Disasters", f"{overview['total_disasters_annual']:,}")
    with col2:
        st.metric("Peak Month", overview['peak_month'])
    with col3:
        st.metric("Most Affected", overview['most_affected_state'])
    with col4:
        st.metric("People Affected", f"{overview['people_affected_millions']}M")
    
    st.markdown("---")
    
    # Interactive India Map: Disaster Frequency by State
    st.subheader("🗺️ Disaster-Prone Regions in India")
    
    # Load state disaster data
    state_data = demo_data.get_state_disaster_map_data()
    
    # Add approximate latitude/longitude for each state capital
    state_coords = {
        'Bihar': (25.5941, 85.1376),
        'Odisha': (20.9517, 85.0985),
        'Assam': (26.2006, 92.9376),
        'Uttar Pradesh': (26.8467, 80.9462),
        'West Bengal': (22.9868, 87.8550),
        'Maharashtra': (19.7515, 75.7139),
        'Kerala': (10.8505, 76.2711),
        'Gujarat': (22.2587, 71.1924),
        'Andhra Pradesh': (15.9129, 79.7400),
        'Tamil Nadu': (11.1271, 78.6569),
        'Madhya Pradesh': (22.9734, 78.6569),
        'Jharkhand': (23.6102, 85.2799),
        'Chhattisgarh': (21.2787, 81.8661),
        'Rajasthan': (27.0238, 74.2179),
        'Karnataka': (15.3173, 75.7139),
        'Punjab': (31.1471, 75.3412),
        'Haryana': (29.0588, 76.0856),
        'Uttarakhand': (30.0668, 79.0193),
        'Himachal Pradesh': (31.1048, 77.1734),
        'Jammu and Kashmir': (33.7782, 76.5762),
        'Telangana': (18.1124, 79.0193),
        'Goa': (15.2993, 74.1240),
        'Tripura': (23.9408, 91.9882),
        'Meghalaya': (25.4670, 91.3662),
        'Manipur': (24.6637, 93.9063),
        'Mizoram': (23.1645, 92.9376),
        'Nagaland': (26.1584, 94.5624),
        'Arunachal Pradesh': (28.2180, 94.7278),
        'Sikkim': (27.5330, 88.5122)
    }
    
    # Add coordinates to dataframe
    state_data['Latitude'] = state_data['State'].map(lambda x: state_coords.get(x, (0, 0))[0])
    state_data['Longitude'] = state_data['State'].map(lambda x: state_coords.get(x, (0, 0))[1])
    
    # Create color mapping based on risk level
    color_map = {'High': '#DC143C', 'Medium': '#FF8C00', 'Low': '#90EE90'}
    state_data['Color'] = state_data['Risk_Level'].map(color_map)
    
    try:
        import plotly.graph_objects as go
        
        # Create scatter map with sized circles
        fig = go.Figure()
        
        for risk_level in ['High', 'Medium', 'Low']:
            df_risk = state_data[state_data['Risk_Level'] == risk_level]
            
            fig.add_trace(go.Scattergeo(
                lon=df_risk['Longitude'],
                lat=df_risk['Latitude'],
                text=df_risk['State'],
                mode='markers+text',
                name=f'{risk_level} Risk',
                marker=dict(
                    size=df_risk['Disaster_Count'] / 2,  # Scale bubble size
                    color=color_map[risk_level],
                    line=dict(width=1, color='white'),
                    sizemode='diameter'
                ),
                textfont=dict(size=8, color='black'),
                textposition='top center',
                hovertemplate='<b>%{text}</b><br>' +
                             'Disasters: %{customdata[0]}<br>' +
                             'Risk: %{customdata[1]}<extra></extra>',
                customdata=df_risk[['Disaster_Count', 'Risk_Level']].values
            ))
        
        # Update layout for India view
        fig.update_geos(
            scope='asia',
            center=dict(lat=23, lon=78),
            projection_scale=4.5,
            showland=True,
            landcolor='rgb(243, 243, 243)',
            coastlinecolor='rgb(204, 204, 204)',
            showlakes=True,
            lakecolor='rgb(173, 216, 230)',
            showcountries=True,
            countrycolor='rgb(204, 204, 204)',
            countrywidth=0.5
        )
        
        fig.update_layout(
            height=600,
            margin=dict(l=0, r=0, t=30, b=0),
            showlegend=True,
            legend=dict(
                yanchor="top",
                y=0.99,
                xanchor="right",
                x=0.99,
                bgcolor='rgba(255,255,255,0.8)'
            ),
            title=dict(
                text='Hover over circles to see disaster data | Larger circles = More disasters',
                font=dict(size=12, color='gray'),
                x=0.5,
                xanchor='center'
            ),
            paper_bgcolor='rgba(0,0,0,0)'
        )
        
        # Display map
        st.plotly_chart(fig, use_container_width=True)
        
        # Color legend explanation  
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("🔴 **High Risk:** ≥50 disasters/year")
        with col2:
            st.markdown("🟠 **Medium Risk:** 30-49 disasters/year")
        with col3:
            st.markdown("🟢 **Low Risk:** <30 disasters/year")
        
    except Exception as e:
        st.error(f"Error loading map: {e}")
        st.info("Showing top affected states as fallback:")
        states_bar_data = demo_data.get_most_affected_states()
        st.bar_chart(states_bar_data.set_index('State'))
    
    # Insight
    insights = demo_data.get_disaster_insights()
    st.markdown(f"**💡 Insight:** {insights['map_visualization']}")
    
    st.markdown("---")
    
    # Precautions Section
    st.subheader("🛡️ Disaster Preparedness Measures")
    st.markdown("**Essential steps for disaster risk reduction and community resilience:**")
    st.markdown("")
    
    precautions = demo_data.get_precautions_list()
    for precaution in precautions:
        st.markdown(f"- {precaution}")
    
    st.markdown("---")
    
    # Overall insight
    st.info(f"📌 **Key Takeaway:** {insights['overall']}")
    
    st.markdown("---")
    
    # Call to action
    st.markdown("### 🚀 Analyze Your Own Data")
    st.markdown("Upload your disaster or aid allocation datasets to run fairness analysis and identify left-out regions.")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("📤 Upload Your Dataset", type="primary", use_container_width=True):
            st.session_state["step"] = "upload"
            st.rerun()


def render_upload():
    """Screen 1: CSV Upload - supports multiple files."""
    st.title("📚 Education Fair Aid")
    st.markdown("Schema-agnostic fairness engine for education aid distribution.")
    st.markdown("---")
    
    uploaded_files = st.file_uploader(
        "Upload CSV Files (1-5 files)",
        type=["csv"],
        accept_multiple_files=True,
        help="Upload one or more CSV files. Multiple files will be automatically merged using common columns (State, Year, etc.)."
    )
    
    if uploaded_files:
        try:
            from src import csv_merger
            
            # Store uploaded files in session state
            st.session_state["uploaded_files"] = uploaded_files
            
            # Read all CSVs
            parsed_dfs = []
            file_names = []
            
            st.subheader(f"📁 Uploaded {len(uploaded_files)} file(s)")
            
            for i, uploaded_file in enumerate(uploaded_files):
                file_names.append(uploaded_file.name)
                uploaded_file.seek(0)
                parsed = read_csv(uploaded_file)
                parsed_dfs.append(parsed.df)
                
                # Show preview of each file
                with st.expander(f"Preview: {uploaded_file.name} ({len(parsed.df)} rows, {len(parsed.df.columns)} columns)"):
                    st.dataframe(parsed.df.head(5), use_container_width=True)
            
            # Merge files if multiple
            if len(parsed_dfs) == 1:
                # Single file - use as-is
                merged_df = parsed_dfs[0]
                st.session_state["merge_metadata"] = {
                    'source_file_count': 1,
                    'join_keys': [],
                    'warnings': [],
                    'file_names': file_names
                }
                st.success(f"✓ Loaded single file: {len(merged_df)} rows, {len(merged_df.columns)} columns.")
            else:
                # Multiple files - merge them
                st.markdown("---")
                st.subheader("🔗 Merging Files...")
                
                try:
                    merged_df, metadata = csv_merger.merge_csv_files(parsed_dfs)
                    metadata['file_names'] = file_names
                    st.session_state["merge_metadata"] = metadata
                    
                    # Show merge info
                    st.success(f"✓ Successfully merged {len(parsed_dfs)} files!")
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Join Keys Used", ", ".join(metadata['join_keys']) if metadata['join_keys'] else "N/A")
                    with col2:
                        st.metric("Total Rows", metadata['merged_row_count'])
                    with col3:
                        st.metric("Total Columns", len(merged_df.columns))
                    
                    # Show warnings if any
                    if metadata.get('warnings'):
                        for warning in metadata['warnings']:
                            st.warning(f"⚠️ {warning}")
                    
                    # Validate merge quality
                    validation = csv_merger.validate_merge_quality(merged_df, metadata)
                    if not validation['is_valid']:
                        st.error("Merge quality is low. Please review the merged data carefully.")
                        for issue in validation['issues']:
                            st.warning(issue)
                    elif validation['issues']:
                        with st.expander("ℹ️ Merge Quality Notes"):
                            for issue in validation['issues']:
                                st.info(issue)
                    
                    # Show merged preview
                    st.markdown("**Merged Data Preview:**")
                    st.dataframe(merged_df.head(10), use_container_width=True)
                    
                except ValueError as e:
                    st.error(f"❌ Cannot merge files: {e}")
                    st.info("💡 Tip: Ensure your CSV files have at least one common column (e.g., State, Year, Region, District).")
                    return
            
            # Store merged data as parsed dataset
            from app.models import ParsedDataset, ColumnMetadata
            final_parsed = ParsedDataset(
                df=merged_df,
                column_metadata={},  # Will be populated if needed
                raw_columns=list(merged_df.columns)
            )
            st.session_state["parsed"] = final_parsed
            
        except Exception as e:
            st.error(f"Could not parse CSV files: {e}")
            import traceback
            st.code(traceback.format_exc())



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
    parsed = st.session_state.get("parsed")
    overrides = st.session_state.get("role_overrides", {})
    disaster = st.session_state.get("disaster_mode", False)
    
    if not parsed:
        return None
    
    try:
        # Use the merged DataFrame directly with the pipeline
        from io import StringIO
        
        # Convert DataFrame to CSV in-memory for pipeline
        csv_buffer = StringIO()
        parsed.df.to_csv(csv_buffer, index=False)
        csv_buffer.seek(0)
        
        parsed_result, report, role_used = run_pipeline(
            csv_buffer,
            role_overrides=overrides if overrides else None,
            disaster_mode=disaster,
        )
        st.session_state["report"] = report
        st.session_state["role_used"] = role_used
        st.session_state["parsed_final"] = parsed_result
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
    
    step = st.session_state.get("step", "sample_dashboard")
    
    if step == "sample_dashboard":
        render_sample_dashboard()
    
    elif step == "upload":
        render_upload()
        if st.session_state.get("parsed"):
            if st.button("Next: Confirm Columns"):
                st.session_state["step"] = "confirm"
                st.rerun()
        
        # Add back button to sample dashboard
        if st.sidebar.button("← Back to Sample Dashboard"):
            st.session_state["step"] = "sample_dashboard"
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
