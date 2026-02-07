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
    """Home Page: Interactive Disaster Map - Shows which regions in India face disasters."""
    from app import demo_data
    import plotly.express as px
    import json
    import requests
    
    # Header with clear labeling
    st.title("� Disaster Management Helper")
    st.markdown("### 🗺️ Which parts of India face the most disasters?")
    
    # DEMO badge - very prominent
    st.info("📊 **DEMO DATA** - This map uses sample data to show you how the system works. Upload real data to analyze your own regions!")
    
    st.markdown("---")
    
    # Risk filter in sidebar
    st.sidebar.header("🔍 Filter Map")
    risk_filter = st.sidebar.radio(
        "Show regions with:",
        ["All Risk Levels", "🔴 High Risk Only", "🟡 Medium Risk Only", "🟢 Low Risk Only"],
        help="Choose which regions to show on the map"
    )
    
    # Load disaster data
    state_data = demo_data.get_state_disaster_map_data()
    
    # Apply filter
    if risk_filter == "🔴 High Risk Only":
        state_data = state_data[state_data['Risk_Level'] == 'High']
    elif risk_filter == "🟡 Medium Risk Only":
        state_data = state_data[state_data['Risk_Level'] == 'Medium']
    elif risk_filter == "🟢 Low Risk Only":
        state_data = state_data[state_data['Risk_Level'] == 'Low']
    
    # Show filter summary
    st.markdown(f"**Showing {len(state_data)} states** out of 29 total Indian states")
    
    # Overview metrics
    st.markdown("### 📊 Quick Facts")
    overview = demo_data.get_sample_overview()
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Disasters per Year", f"{overview['total_disasters_annual']:,}", help="Total disasters across India annually")
    with col2:
        st.metric("Worst Month", overview['peak_month'], help="Month with most disasters")
    with col3:
        st.metric("Most Affected State", overview['most_affected_state'], help="State facing most disasters")
    with col4:
        st.metric("People Affected", f"{overview['people_affected_millions']}M", help="Millions of people impacted annually")
    
    st.markdown("---")
    
    # Interactive Map Section
    st.subheader("🗺️ Interactive Disaster Map of India")
    
    try:
        # Load India GeoJSON from public URL
        geojson_url = "https://gist.githubusercontent.com/jbrobst/56c13bbbf9d97d187fea01ca62ea5112/raw/e388c4cae20aa53cb5090210a42ebb9b765c0a36/india_states.geojson"
        
        with st.spinner("Loading India map..."):
            response = requests.get(geojson_url, timeout=10)
            response.raise_for_status()
            india_geojson = response.json()
        
        # Create choropleth map
        fig = px.choropleth(
            state_data,
            geojson=india_geojson,
            locations='State',
            featureidkey='properties.ST_NM',
            color='Disaster_Count',
            color_continuous_scale=[
                [0, '#90EE90'],       # Light green (low risk)
                [0.44, '#90EE90'],    # Green
                [0.45, '#FFD700'],    # Yellow (medium risk)
                [0.72, '#FFD700'],    # Yellow
                [0.73, '#FF6347'],    # Tomato red (high risk)
                [1, '#DC143C']        # Deep red
            ],
            hover_name='State',
            hover_data={
                'State': False,
                'Disaster_Count': ':,d',
                'Risk_Level': True
            },
            labels={
                'Disaster_Count': 'Disasters/Year',
                'Risk_Level': 'Risk Level'
            }
        )
        
        # Update layout for clean visualization
        fig.update_geos(
            fitbounds='locations',
            visible=False
        )
        
        fig.update_layout(
            margin=dict(l=0, r=0, t=30, b=0),
            height=550,
            coloraxis_colorbar=dict(
                title="Disasters<br>per Year",
                thicknessmode="pixels",
                thickness=15,
                lenmode="pixels",
                len=350,
                yanchor="middle",
                y=0.5,
                tickmode='linear',
                tick0=10,
                dtick=10
            )
        )
        
        # Display map
        st.plotly_chart(fig, use_container_width=True)
        
        # Color legend with emojis
        st.markdown("**🎨 Color Guide:**")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("🔴 **High Risk** - 50+ disasters/year")
        with col2:
            st.markdown("� **Medium Risk** - 30-49 disasters/year")
        with col3:
            st.markdown("🟢 **Low Risk** -Under 30 disasters/year")
        
    except requests.exceptions.RequestException as e:
        st.error("Could not load map from internet. Showing summary instead.")
        st.info("Make sure you're connected to the internet to see the interactive map!")
        
        # Fallback: Show bar chart
        top_states = demo_data.get_most_affected_states()
        st.bar_chart(top_states.set_index('State'))
    
    except Exception as e:
        st.error(f"Map error: {e}")
        # Fallback to bar chart
        top_states = demo_data.get_most_affected_states()
        st.bar_chart(top_states.set_index('State'))
    
    st.markdown("---")
    
    # Educational content - child-friendly
    st.markdown("### 🤔 Why do some regions have more disasters?")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        Some parts of India naturally face more challenges because of:
        
        **🌊 Rivers & Floods**  
        States near big rivers like Ganga and Brahmaputra (Bihar, Assam, Uttar Pradesh) get heavy floods during monsoon season.
        
        **🌀 Coastal Areas & Cyclones**  
        Coastal states like Odisha, West Bengal, Andhra Pradesh face cyclones and storm surges from the Bay of Bengal and Arabian Sea.
        
        **⛰️ Mountains & Landslides**  
        Hilly states like Uttarakhand and Himachal Pradesh face landslides when there's heavy rain or earthquakes.
        
        **☀️ Drought-Prone Regions**  
        Some states face long dry periods without rain, making it hard to grow food.
        """)
    
    with col2:
        st.info("""
        **💡 Why This Matters**
        
        By knowing which regions face the most challenges, we can:
        
        ✅ Prepare communities BEFORE disasters strike
        
        ✅ Send help where it's needed MOST
        
        ✅ Make sure everyone gets FAIR support
        
        ✅ Save more lives!
        """)
    
    st.markdown("---")
    
    # Disaster Preparedness Section
    st.subheader("🛡️ How Can We Prepare?")
    st.markdown("**These steps help communities stay safe during disasters:**")
    
    precautions = demo_data.get_precautions_list()
    
    # Display in two columns for better readability
    col1, col2 = st.columns(2)
    mid_point = len(precautions) // 2
    
    with col1:
        for precaution in precautions[:mid_point]:
            st.markdown(f"- {precaution}")
    
    with col2:
        for precaution in precautions[mid_point:]:
            st.markdown(f"- {precaution}")
    
    st.markdown("---")
    
    # Key takeaway in child-friendly language
    st.success("""
    **🌟 Remember:** Disasters can happen anywhere, but when we prepare together and help each other fairly, 
    we can protect more families and build stronger communities!
    """)
    
    st.markdown("---")
    
    # Call to action - navigate to aid analysis
    st.markdown("### 🚀 Want to Check if Aid is Being Shared Fairly?")
    st.markdown("Upload your own data to see if regions are getting help based on their actual needs, or try our demo analysis!")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("� Try Fairness Analysis", type="primary", use_container_width=True):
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
            
            # ===  AI MODEL PREDICTION ===
            # Predict ideal funding using AI model
            st.markdown("---")
            st.subheader("🤖 AI Aid Prediction")
            
            try:
                from src.ai_funding_model import predict_ideal_funding, get_funding_insights
                
                with st.spinner("Running AI model to predict ideal funding..."):
                    # Apply AI predictions
                    merged_df = predict_ideal_funding(merged_df)
                    
                    # Update parsed dataset with predictions
                    final_parsed.df = merged_df
                    
                    st.success("✓ AI aid prediction completed successfully!")
                    
                    # Show AI insights
                    insights = get_funding_insights(merged_df)
                    
                    if insights:
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            gap = insights.get('total_funding_gap', 0)
                            st.metric("Total Funding Gap", f"₹{gap:,.0f}" if gap > 0 else f"-₹{abs(gap):,.0f}")
                        with col2:
                            underfunded = insights.get('underfunded_regions', 0)
                            st.metric("Underfunded Regions", underfunded)
                        with col3:
                            avg_gap = insights.get('average_gap_percentage', 0)
                            st.metric("Avg Gap %", f"{avg_gap:.1f}%")
                        
                        # Show AI predictions preview
                        with st.expander("📊 View AI Predictions"):
                            pred_cols = ['Predicted_Ideal_Fund', 'Funding_Gap', 'Gap_Percentage']
                            available_cols = [c for c in pred_cols if c in merged_df.columns]
                            if available_cols:
                                display_df = merged_df[available_cols].head(10)
                                st.dataframe(display_df, use_container_width=True)
                    
            except ValueError as e:
                st.warning(f"⚠️ AI model skipped: {e}")
                st.info("The system will continue with rule-based fairness analysis.")
            except FileNotFoundError as e:
                st.warning(f"⚠️ AI model file not found: {e}")
                st.info("Using fallback predictions. Train and save your model to get AI-powered predictions.")
            except Exception as e:
                st.warning(f"⚠️ AI model error: {e}")
                st.info("Continuing with standard fairness analysis.")
            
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
    """Aid Fairness Dashboard - Shows if aid is being shared fairly."""
    from src.fairness import get_fairness_emoji, get_fairness_simple_text
    
    report = run_analysis()
    if not report:
        st.warning("Run analysis first (confirm column mapping).")
        return
    
    st.title("📊 Aid Fairness Dashboard")
    st.markdown("### Is aid being shared fairly based on need?")
    
    # Child-friendly explanation
    st.info("""
    **💡 What is "Fair Aid"?**
    
    Fair aid means every region gets help based on how much they NEED it, not just divided equally. 
    Regions with more challenges (higher poverty, lower education) should get more support.
    """)
    
    st.markdown("---")
    
    # Overall metrics - simplified
    st.markdown("### 📈 Overall Summary")
    c1, c2, c3, c4 = st.columns(4)
    
    with c1:
        st.metric("Total Aid Budget", f"₹{report.total_budget:,.0f}", help="Total aid money available")
    
    with c2:
        band = get_fairness_band(report.overall_fairness)
        emoji = get_fairness_emoji(report.overall_fairness)
        simple_text = get_fairness_simple_text(report.overall_fairness)
        st.metric(
            "Overall Fairness", 
            f"{emoji} {simple_text}", 
            f"{report.overall_fairness:.0f}/100",
            help="How fairly aid is distributed (100 = perfect)"
        )
    
    with c3:
        st.metric("Total Regions", len(report.region_results), help="Number of regions analyzed")
    
    with c4:
        left_out_count = len(report.left_out_regions)
        st.metric(
            "Needs Urgent Help", 
            left_out_count, 
            help="Regions with high need but low aid"
        )
    
    st.markdown("---")
    
    # Fairness explanation based on score
    if report.overall_fairness >= 70:
        st.success("""
        ✅ **Good News!** Aid is being shared pretty fairly. Most regions are getting help based on their needs.
        """)
    elif report.overall_fairness >= 40:
        st.warning("""
        ⚠️ **Needs Improvement.** Some regions are getting too much aid while others need more. 
        Check the reallocation page to see how to make it fairer.
        """)
    else:
        st.error("""
        ❌ **Not Fair.** Aid distribution has big problems. Some regions desperately need more help 
        while others are over-supported. Urgent reallocation is recommended.
        """)
    
    st.markdown("---")
    
    # Visual: Fairness Score Distribution
    st.subheader("🎨 Fairness by Region")
    st.markdown("**Higher bars = Fairer aid. Lower bars = Needs attention.**")
    
    # Create better visualization with colors
    fairness_df = pd.DataFrame({
        'Region': [r.region_name for r in report.region_results],
        'Fairness Score': [r.fairness_score for r in report.region_results]
    })
    
    st.bar_chart(fairness_df.set_index('Region'))
    
    # Color legend
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("✅ **Fair (70-100)** - Getting right amount")
    with col2:
        st.markdown("⚠️ **Needs Help (40-69)** - Could be better")
    with col3:
        st.markdown("❌ **Unfair (0-39)** - Serious problem")
    
    st.markdown("---")
    
    # Detailed table with child-friendly labels
    st.subheader("📋 Detailed Region Report")
    st.markdown("**Check how fair aid is for each region:**")
    
    df_dash = pd.DataFrame([
        {
            "Region": r.region_name,
            "People": f"{r.population:,.0f}",
            "Aid Received": f"₹{r.aid:,.0f}",
            "Help per Person": f"₹{r.aid_per_student:.2f}",
            "Need Level": f"{r.education_need:.0%}",
            "Fairness": f"{r.fairness_score:.0f}/100",
            "Status": get_fairness_emoji(r.fairness_score),
            "Urgent?": "⚠️ YES" if r.is_left_out else "✓ No",
        }
        for r in report.region_results
    ])
    
    st.dataframe(df_dash, use_container_width=True, hide_index=True)
    
    # Explanation of table columns
    with st.expander("ℹ️ What do these columns mean?"):
        st.markdown("""
        - **People**: How many students/people in this region
        - **Aid Received**: Total money this region got
        - **Help per Person**: How much aid each person got (₹)
        - **Need Level**: How much this region needs help (higher = more need)
        - **Fairness**: Score from 0-100 (100 = perfectly fair)
        - **Status**: ✅ Fair, ⚠️ Needs work, ❌ Unfair
        - **Urgent?**: Needs immediate attention due to high need + low aid
        """)
    
    st.markdown("---")
    
    # Next steps
    st.markdown("### 🚀 What's Next?")
    col1, col2 = st.columns(2)
    
    with col1:
        st.info("""
        **📜 Check Left-Out Regions**
        
        See which regions need urgent help because they have high needs but are getting very little aid.
        """)
    
    with col2:
        st.info("""
        **🔄 Try Reallocation**
        
        See how moving aid from over-supported regions to under-supported ones can make things fairer!
        """)



def render_left_out():
    """Regions That Need Urgent Help."""
    from src.fairness import get_fairness_emoji
    
    report = run_analysis()
    if not report:
        st.warning("Run analysis first (confirm column mapping).")
        return
    
    st.title("⚠️ Regions Needing Urgent Help")
    st.markdown("### These regions have high needs but are getting very little aid")
    
    # Explanation
    st.info("""
    **💡 What are "Left-Out Regions"?**
    
    These are regions that:
    - Have **high needs** (many challenges like poverty, low literacy)
    - Are getting **very little aid** compared to what they need
    - Might have **uncertain data** (making it hard to track their situation)
    
    These regions need **immediate attention** to ensure no child is left behind.
    """)
    
    st.markdown("---")
    
    if not report.left_out_regions:
        st.success("""
        ✅ **Good News!** 
        
        No regions are severely left out. All high-need regions are receiving appropriate aid based on their needs.
        """)
        return
    
    # Show count
    st.markdown(f"### 🔔 Found {len(report.left_out_regions)} region(s) that need urgent attention")
    
    st.markdown("**These regions should be prioritized for additional support:**")
    
    st.markdown("")
    
    # Display each left-out region as a card
    for i, r in enumerate(report.left_out_regions, 1):
        with st.expander(f"🚨 #{i}: {r.region_name} - Fairness: {r.fairness_score:.0f}/100", expanded=i==1):
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown("#### 📊 Key Information")
                st.markdown(f"- **Population**: {r.population:,.0f} people")
                st.markdown(f"- **Current Aid**: ₹{r.aid:,.0f}")
                st.markdown(f"- **Aid per Person**: ₹{r.aid_per_student:.2f}")
                st.markdown(f"- **Need Level**: {r.education_need:.0%} (Very High)")
                st.markdown(f"- **Fairness Score**: {get_fairness_emoji(r.fairness_score)} {r.fairness_score:.0f}/100")
                
                if r.ideal_aid:
                    st.markdown(f"- **Should Get**: ₹{r.ideal_aid:,.0f}")
                    if r.aid_gap and r.aid_gap > 0:
                        st.markdown(f"- **Missing Aid**: ₹{r.aid_gap:,.0f} 🔴")
            
            with col2:
                st.markdown("#### ⚠️ Why Urgent?")
                reasons = []
                
                if r.education_need > 0.7:
                    reasons.append("🔴 Very high education need")
                elif r.education_need > 0.6:
                    reasons.append("🟡 High education need")
                
                if r.fairness_score < 30:
                    reasons.append("🔴 Extremely unfair aid")
                elif r.fairness_score < 40:
                    reasons.append("🟡 Very unfair aid")
                
                if r.data_confidence < 0.7:
                    reasons.append("⚠️ Data might be incomplete")
                
                for reason in reasons:
                    st.markdown(f"- {reason}")
            
            st.markdown("---")
            st.markdown("**💡 Recommended Action:** Prioritize this region for additional funding and verify data accuracy.")
    
    st.markdown("---")
    
    # Summary actions
    st.markdown("### 🚀 Next Steps")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.info("""
        **1. Verify Data**
        
        Double-check the data for these regions. Sometimes low aid numbers mean data is missing, not that they're truly under-supported.
        """)
    
    with col2:
        st.info("""
        **2. Increase Aid**
        
        Consider reallocating aid to these regions from over-supported areas. Use the Reallocation tab to see options.
        """)
    
    # Export option
    st.markdown("---")
    if st.button("📥 Export Left-Out Regions List", use_container_width=True):
        left_out_df = pd.DataFrame([
            {
                "Region": r.region_name,
                "Population": r.population,
                "Current Aid": r.aid,
                "Need Level": f"{r.education_need:.1%}",
                "Fairness Score": f"{r.fairness_score:.1f}",
                "Ideal Aid": r.ideal_aid if r.ideal_aid else "N/A",
                "Aid Gap": r.aid_gap if r.aid_gap else "N/A"
            }
            for r in report.left_out_regions
        ])
        
        csv = left_out_df.to_csv(index=False)
        st.download_button(
            label="Download as CSV",
            data=csv,
            file_name="left_out_regions.csv",
            mime="text/csv"
        )



def render_reallocation():
    """Aid Reallocation - Make aid distribution fairer."""
    report = run_analysis()
    if not report:
        st.warning("Run analysis first (confirm column mapping).")
        return
    
    st.title("🔄 Make Aid Distribution Fairer")
    st.markdown("### How can we share aid better?")
    
    # Child-friendly explanation
    st.info("""
    **💡 What is "Reallocation"?**
    
    Reallocation means taking a little bit of extra money from regions that have plenty, 
    and giving it to regions that really need it. This makes the whole system fairer for everyone!
    """)
    
    # Rules of reallocation
    with st.expander("🛡️ Reallocation Rules (Keeping it Safe)"):
        st.markdown("""
        To make sure no region is hurt, we follow these rules:
        1. **Low Impact**: We only take from regions that have **extra** money.
        2. **Safety Net**: No region loses more than **10%** of what they have.
        3. **Fair Share**: We prioritize giving to regions with the **highest need**.
        """)
    
    st.markdown("---")
    
    if st.button("🚀 Calculate Fairer Distribution", type="primary", use_container_width=True):
        new_report, summary = conservative_reallocation(report)
        st.session_state["realloc_report"] = new_report
        st.session_state["realloc_summary"] = summary
    
    if "realloc_summary" in st.session_state:
        summary = st.session_state["realloc_summary"]
        new_report = st.session_state["realloc_report"]
        
        # Combined Metrics
        st.subheader("📊 Reallocation Results")
        
        # Improvement metric
        improvement = summary['improvement']
        st.balloons() if improvement > 10 else None
        
        c1, c2, c3 = st.columns(3)
        with c1:
            st.metric("Fairness Improved By", f"+{improvement:.1f} pts")
        with c2:
            st.metric("Money Reallocated", f"₹{summary['reallocated_amount']:,.0f}")
        with c3:
            st.metric("Regions Helped", summary['num_recipients'])
            
        st.success(f"🌟 **Great Work!** {summary['message']}")
        
        st.markdown("---")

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
=======
    
    st.title("🔄 Aid Reallocation Helper")
    st.markdown("### Make aid distribution fairer by balancing support")
    
    # Child-friendly explanation
    st.info("""
    **🤝 What is Reallocation?**
    
    Sometimes some regions are getting **more help than they need**, while others are getting **less than they need**.
    
    Reallocation means moving some aid from regions with extra to regions that need more. 
    This makes the system **fairer** for everyone!
    
    **Don't worry:** We only move a small amount, and no region loses too much help.
    """)
    
    st.markdown("---")
    
    # Compute reallocation button
    st.markdown("### 🧮 Step 1: Calculate Fair Distribution")
    st.markdown("Click the button below to see how aid can be redistributed more fairly:")
    
    if st.button("🔍 Calculate Reallocation", type="primary", use_container_width=True):
        with st.spinner("Calculating fair distribution..."):
            new_report, summary = conservative_reallocation(report)
            st.session_state["realloc_report"] = new_report
            st.session_state["realloc_summary"] = summary
    
    # Show results if calculated
    if "realloc_summary" in st.session_state:
        s = st.session_state["realloc_summary"]
        nr = st.session_state.get("realloc_report")
        
        st.markdown("---")
        st.markdown("### 📊 Results")
        
        # Summary message
        if s.get("reallocated_amount", 0) > 0:
            st.success(f"✅ {s.get('message', 'Reallocation calculated!')}")
            
            # Before/After Comparison - BIG and VISUAL
            st.markdown("### 📈 Before vs After")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric(
                    "Before Fairness",
                    f"{s['before_fairness']:.0f}/100",
                    help="Fairness score before reallocation"
                )
                if s['before_fairness'] < 40:
                    st.markdown("❌ **Unfair**")
                elif s['before_fairness'] < 70:
                    st.markdown("⚠️ **Needs Work**")
                else:
                    st.markdown("✅ **Pretty Fair**")
            
            with col2:
                st.markdown("### ➡️")
                st.markdown("**Moving Aid**")
                st.markdown(f"₹{s['reallocated_amount']:,.0f}")
            
            with col3:
                improvement = s.get('improvement', 0)
                st.metric(
                    "After Fairness",
                    f"{s['after_fairness']:.0f}/100",
                    f"+{improvement:.1f} points",
                    delta_color="normal",
                    help="Fairness score after reallocation"
                )
                if s['after_fairness'] >= 70:
                    st.markdown("✅ **Much Better!**")
                elif s['after_fairness'] >= 40:
                    st.markdown("⚠️ **Improved**")
                else:
                    st.markdown("❌ **Still Needs Work**")
            
            st.markdown("---")
            
            # Who gives and who receives
            st.markdown("### 🤝 How Aid is Redistributed")
            
            # Donors section
            if s.get('donors'):
                st.markdown("#### 💚 States Sharing Extra Help")
                st.markdown("*These states have more aid than they need, so they can share:*")
                
                donor_df = pd.DataFrame(s['donors'])
                donor_df.columns = ['Region', 'Before (₹)', 'After (₹)', 'Gave Away (₹)']
                st.dataframe(donor_df, use_container_width=True, hide_index=True)
                
                st.caption(f"📤 {len(s['donors'])} state(s) shared their extra aid")
            
            st.markdown("")
            
            # Recipients section
            if s.get('recipients'):
                st.markdown("#### 💙 States Receiving More Help")
                st.markdown("*These states need more support, so they receive:*")
                
                recipient_df = pd.DataFrame(s['recipients'])
                recipient_df.columns = ['Region', 'Before (₹)', 'After (₹)', 'Received (₹)']
                st.dataframe(recipient_df, use_container_width=True, hide_index=True)
                
                st.caption(f"📥 {len(s['recipients'])} state(s) got more aid based on their needs")
            
            st.markdown("---")
            
            # Detailed stats in expander
            with st.expander("📊 See Detailed Statistics"):
                st.json(s)
            
            # Child-friendly summary
            st.markdown("### 🌟 What This Means")
            
            if improvement > 10:
                st.success("""
                **Excellent!** By redistributing aid, we made things much fairer! 
                
                Now more regions are getting the help they actually need. This means:
                - ✅ Children in high-need areas get better support
                - ✅ Resources are used where they matter most
                - ✅ Everyone has a fairer chance at education
                """)
            elif improvement > 0:
                st.info("""
                **Good Progress!** Reallocation improved fairness. 
                
                While there's still room for improvement, moving aid based on actual need helps ensure 
                no region is left behind.
                """)
            else:
                st.warning("""
                **Already Well-Distributed!** Aid is already fairly balanced based on needs.
                
                No significant reallocation is needed right now.
                """)
            
            # Important disclaimer
            st.markdown("---")
            st.warning("""
            **⚠️ Important Reminder**
            
            This is a **suggestion** based on data. Final decisions should be made by people who know the local context.
            
            - Talk to communities about their real needs
            - Consider factors the data doesn't show
            - Make decisions together with local leaders
            
            **Technology helps, but humans decide.**
            """)
            
        else:
            st.info("""
            ℹ️ **No reallocation needed!**
            
            Aid is already distributed fairly based on the needs of each region. 
            All regions are getting appropriate support.
            """)
    
    else:
        st.markdown("---")
        st.markdown("*Click the button above to calculate how aid can be redistributed more fairly.*")

>>>>>>> origin/feature/india-disaster-map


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
