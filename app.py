"""AI Data Analyst — Premium SaaS-style Data Analytics Platform."""

from utils.chart_agent import get_chart_request
from utils.chat_agent import ask_data_agent
from utils.ai_client import AIStatus

import streamlit as st

import json
import io
import plotly.express as px

from utils.analysis import (
    get_categorical_columns,
    get_dataset_overview,
    get_data_quality_score,
    get_descriptive_statistics,
    get_dtype_summary,
    get_missing_values,
    get_numeric_columns,
    prepare_dataframe,
)

from utils.charts import (
    build_auto_visualizations,
    create_bar_chart,
    create_line_chart,
    create_pie_chart,
    get_auto_chart_columns,
)

from utils.data_loader import load_uploaded_file
from utils.dashboard_service import DashboardService
from utils.dashboard_renderer import DashboardRenderer
from utils.ui_components import UIComponents
# ---------------------------------------------------------------------------
# Page configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="AI Data Analyst",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Load custom CSS
# ---------------------------------------------------------------------------
UIComponents.load_custom_css()

# Initialize session state
if "active_section" not in st.session_state:
    st.session_state.active_section = None
if "settings_panel" not in st.session_state:
    st.session_state.settings_panel = None
if "theme" not in st.session_state:
    st.session_state.theme = "dark"

# Apply theme to body
current_theme = st.session_state.get("theme", "dark")
theme_script = f"""
<script>
document.body.classList.remove('light-theme');
document.body.classList.add('{current_theme}-theme');
</script>
"""
st.markdown(theme_script, unsafe_allow_html=True)

def render_sidebar():
    """Render premium sidebar with logo, dataset status, and AI credits."""
    with st.sidebar:
        # Logo
        UIComponents.render_sidebar_logo()
        
        UIComponents.render_ai_status(st.session_state.get("ai_status", "🟡 AI Temporarily Unavailable"))
        
        st.markdown('<div style="margin-bottom: 1.5rem;"></div>', unsafe_allow_html=True)
        
        # File Upload
        uploaded_file = st.file_uploader(
            "📁 Upload Dataset",
            type=["csv", "xlsx", "xls"],
            help="Supported formats: .csv, .xlsx, .xls",
            label_visibility="collapsed",
        )
        
        st.markdown('<div style="margin: 1.5rem 0;"></div>', unsafe_allow_html=True)
        
        # Navigation
        st.markdown("**Navigation**")
        if st.button("🤖 Dashboard Builder", key="nav_dashboard", use_container_width=True):
            st.session_state["active_section"] = "dashboard"
            st.session_state["scroll_to"] = "dashboard"
            st.rerun()
        if st.button("💬 Chat with Data", key="nav_chat", use_container_width=True):
            st.session_state["active_section"] = "chat"
            st.session_state["scroll_to"] = "chat"
            st.rerun()
        if st.button("🧹 Data Cleaning", key="nav_cleaning", use_container_width=True):
            st.session_state["active_section"] = "cleaning"
            st.session_state["scroll_to"] = "cleaning"
            st.rerun()
        if st.button("💡 Insights", key="nav_insights", use_container_width=True):
            st.session_state["active_section"] = "insights"
            st.session_state["scroll_to"] = "insights"
            st.rerun()
        
        st.markdown('<div style="margin: 1.5rem 0;"></div>', unsafe_allow_html=True)
        
        # AI Credits (placeholder)
        UIComponents.render_ai_credits(used=0, total=100)
        
        st.markdown('<div style="margin: 1.5rem 0;"></div>', unsafe_allow_html=True)
        
        # Settings
        st.markdown("**Settings**")
        if st.button("⚙️ API Configuration", key="settings_api", use_container_width=True):
            st.session_state["settings_panel"] = "api"
            st.rerun()
        
        # Theme Toggle
        current_theme = st.session_state.get("theme", "dark")
        theme_label = "🌙 Dark" if current_theme == "light" else "☀️ Light"
        if st.button(f"{theme_label} Theme", key="settings_theme_toggle", use_container_width=True):
            st.session_state["theme"] = "light" if current_theme == "dark" else "dark"
            st.rerun()
        
        if st.button("📥 Export Settings", key="settings_export", use_container_width=True):
            st.session_state["settings_panel"] = "export"
            st.rerun()

    return uploaded_file


def render_overview_metrics(df) -> None:
    """Display row/column counts and memory usage using premium KPI cards."""
    overview = get_dataset_overview(df)
    
    quality_score = get_data_quality_score(df)
    kpis = [
        {
            "label": "Total Rows",
            "value": f"{overview['rows']:,}",
            "icon": "📊",
            "gradient": "purple",
        },
        {
            "label": "Columns",
            "value": overview["columns"],
            "icon": "📋",
            "gradient": "cyan",
        },
        {
            "label": "Data Quality",
            "value": f"{quality_score:.1f}%",
            "icon": "✅",
            "gradient": "success",
        },
        {
            "label": "Missing Values",
            "value": f"{int(df.isna().sum().sum()):,}",
            "icon": "⚠️",
            "gradient": "warning",
        },
    ]
    
    UIComponents.render_kpi_row(kpis)


def render_data_preview(df) -> None:
    """Show interactive data preview with glassmorphism styling."""
    UIComponents.render_section_header(
        "Dataset Preview",
        "Explore your data in detail",
        "📊"
    )
    st.dataframe(df, use_container_width=True, height=400)


def render_data_profile(df) -> None:
    """Show data types and missing values with premium styling."""
    UIComponents.render_section_header(
        "Data Profile",
        "Analyze data structure and quality",
        "🔍"
    )

    tab_dtypes, tab_missing = st.tabs(["Data Types", "Missing Values"])

    with tab_dtypes:
        st.dataframe(get_dtype_summary(df), use_container_width=True, hide_index=True)

    with tab_missing:
        missing_df = get_missing_values(df)
        st.dataframe(missing_df, use_container_width=True, hide_index=True)

        if missing_df["Missing Count"].sum() == 0:
            st.markdown("### ✅ Data Quality")
            st.markdown("No missing values detected in this dataset.")
        else:
            st.markdown("### ⚠️ Data Quality")
            st.markdown(f"{int(missing_df['Missing Count'].sum()):,} total missing values across all columns.")


def render_statistics(df) -> None:
    """Display descriptive statistics with premium styling."""
    UIComponents.render_section_header(
        "Descriptive Statistics",
        "Statistical summary of numeric columns",
        "📈"
    )

    result = get_descriptive_statistics(df)
    converted_columns = result.get("converted_columns", [])

    if converted_columns:
        st.markdown("### ⚡ Data Type Conversion")
        st.markdown(f"**Converted Columns:** {', '.join(converted_columns)}")

    if result.get("message"):
        UIComponents.render_error_state(result["message"])
        return

    stats_df = result.get("stats")
    if stats_df is not None and not stats_df.empty:
        st.dataframe(stats_df, use_container_width=True, hide_index=True)


def render_visualizations(df) -> None:
    """Render automatic and customizable Plotly charts with premium styling."""
    UIComponents.render_section_header(
        "Visualizations",
        "Create interactive charts and graphs",
        "📊"
    )

    suggestions = get_auto_chart_columns(df)
    auto_charts = build_auto_visualizations(df)

    if auto_charts:
        UIComponents.render_section_header("Automatic Insights", "AI-generated visualizations")
        chart_cols = st.columns(min(len(auto_charts), 3))
        for idx, (title, fig) in enumerate(auto_charts):
            with chart_cols[idx % len(chart_cols)]:
                st.plotly_chart(fig, use_container_width=True, key=f"auto_chart_{idx}")

    UIComponents.render_spacer()

    UIComponents.render_section_header("Custom Charts", "Build your own visualizations")

    bar_tab, line_tab, pie_tab = st.tabs(["Bar Chart", "Line Chart", "Pie Chart"])

    with bar_tab:
        bar_options = suggestions["bar"] or df.columns.tolist()
        bar_col = st.selectbox("Column", bar_options, key="viz_bar_column")
        st.plotly_chart(
            create_bar_chart(df, bar_col),
            use_container_width=True,
            key=f"bar_chart_{bar_col}",
        )

    with line_tab:
        line_x_options = suggestions["line_x"] or df.columns.tolist()
        line_y_options = suggestions["line_y"] or df.columns.tolist()

        lx_col, ly_col = st.columns(2)
        with lx_col:
            x_col = st.selectbox("X-axis", line_x_options, key="viz_line_x")
        with ly_col:
            y_col = st.selectbox("Y-axis", line_y_options, key="viz_line_y")

        st.plotly_chart(
            create_line_chart(df, x_col, y_col),
            use_container_width=True,
            key=f"line_chart_{x_col}_{y_col}",
        )

    with pie_tab:
        pie_options = suggestions["pie"] or get_categorical_columns(df) or df.columns.tolist()
        pie_col = st.selectbox("Category Column", pie_options, key="viz_pie_column")
        st.plotly_chart(
            create_pie_chart(df, pie_col),
            use_container_width=True,
            key=f"pie_chart_{pie_col}",
        )


def render_dashboard_builder(df) -> None:
    """Render AI Dashboard Builder with multi-step progress tracker."""
    UIComponents.render_section_header(
        "AI Dashboard Builder",
        "Describe your dashboard and AI will generate it automatically",
        "🤖"
    )
    
    st.markdown("### ✨ Features")
    st.markdown("✨ KPI cards with key metrics")
    st.markdown("📊 Interactive charts and visualizations")
    st.markdown("💡 Data-driven insights")
    st.markdown("🎯 Actionable recommendations")
    st.markdown("🔍 Dynamic filters and slicers")
    
    dashboard_prompt = st.text_input(
        "Describe your dashboard",
        placeholder="e.g., 'Build an IPL Dashboard' or 'Build a Sales Dashboard'",
        key="builder_dashboard_prompt"
    )
    
    api_key = st.text_input(
        "Groq API Key",
        type="password",
        key="builder_dashboard_api_key"
    )
    
    col1, col2 = st.columns([1, 4])
    with col1:
        generate_btn = st.button("Generate Dashboard", type="primary")
    
    if generate_btn:
        if not dashboard_prompt:
            UIComponents.render_error_state("Please enter a dashboard description.")
            return

        steps = [
            {"label": "Analyzing Dataset"},
            {"label": "Generating KPIs"},
            {"label": "Creating Charts"},
            {"label": "Generating Insights"},
            {"label": "Building Dashboard"},
        ]

        UIComponents.render_progress_tracker(steps, current_step=0)
        with st.spinner("Analyzing dataset structure..."):
            import time
            time.sleep(0.5)

        UIComponents.render_progress_tracker(steps, current_step=1)
        with st.spinner("Generating KPI cards..."):
            time.sleep(0.5)

        UIComponents.render_progress_tracker(steps, current_step=2)
        with st.spinner("Creating visualizations..."):
            time.sleep(0.5)

        UIComponents.render_progress_tracker(steps, current_step=3)
        with st.spinner("Generating insights..."):
            time.sleep(0.5)

        UIComponents.render_progress_tracker(steps, current_step=4)
        with st.spinner("Building final dashboard..."):
            try:
                dashboard_service = DashboardService()
                dashboard, ai_status = dashboard_service.generate_dashboard(
                    df=df,
                    user_prompt=dashboard_prompt,
                    api_key=api_key,
                )
                st.session_state["ai_status"] = ai_status

                if ai_status != AIStatus.CONNECTED:
                    st.markdown("### 🟡 AI Status")
                    st.markdown("AI is unavailable or unavailable for this request. Dashboard generated with robust fallback heuristics.")

                UIComponents.render_spacer()
                st.markdown(f'<h2 style="margin-bottom: 1rem;">{dashboard.title}</h2>', unsafe_allow_html=True)

                renderer = DashboardRenderer()
                renderer.render_dashboard(df, dashboard, show_filters=True)

                st.download_button(
                    "Export Dashboard JSON",
                    json.dumps(dashboard.to_dict(), indent=2),
                    file_name="dashboard_config.json",
                    mime="application/json",
                )

                st.session_state["last_dashboard_export"] = dashboard.to_dict()

            except Exception as e:
                st.session_state["ai_status"] = AIStatus.TEMPORARY
                UIComponents.render_error_state(f"Dashboard generation failed: {str(e)}")
                st.markdown("### Troubleshooting")
                st.markdown("Your dataset is still available. Please retry or use the built-in visuals.")

 
def main() -> None:
    """Application entry point with premium SaaS styling."""
    uploaded_file = render_sidebar()

    # Hero section
    if uploaded_file is None:
        UIComponents.render_hero_section(
            "AI Data Analyst",
            "Premium SaaS-style Data Analytics Platform powered by AI",
            "📊"
        )
        
        UIComponents.render_empty_state(
            "No Dataset Uploaded",
            "Upload a CSV or Excel file from the sidebar to begin your analysis. Explore insights, build dashboards, and chat with your data using AI.",
            "📭",
            "Upload Dataset"
        )
        
        UIComponents.render_spacer()
        
        st.markdown("## Platform Features")
        st.markdown("What you can do")
        
        features = [
            "📊 Preview and explore tabular data",
            "🔍 Inspect schema, types, and missing values",
            "📈 Generate descriptive statistics",
            "🎨 Build bar, line, and pie charts automatically",
            "🤖 AI-powered dashboard builder",
            "💬 Chat with your data",
        ]
        
        for feature in features:
            st.markdown(f"- {feature}")
        
        return

    df = load_uploaded_file(uploaded_file)
    if df is None or df.empty:
        UIComponents.render_error_state("The uploaded file is empty or could not be parsed.")
        return

    df, converted_columns = prepare_dataframe(df)

    # Success message with improved design
    st.markdown(f"""
    <div class="gradient-card gradient-card-success" style="margin-bottom: 2rem;">
        <div style="display: flex; align-items: center; gap: 1rem; margin-bottom: 1rem;">
            <span style="font-size: 2.5rem;">✅</span>
            <div>
                <h3 style="margin: 0; font-size: 1.5rem; font-weight: 700;">Dataset Loaded</h3>
                <p style="margin: 0.5rem 0 0; font-size: 0.9375rem; opacity: 0.9;">Your data is ready for analysis</p>
            </div>
        </div>
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; margin-top: 1.5rem;">
            <div style="background: rgba(255,255,255,0.1); border-radius: 0.75rem; padding: 1rem;">
                <div style="font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 0.5rem; opacity: 0.8;">Filename</div>
                <div style="font-size: 1.125rem; font-weight: 600;">{uploaded_file.name}</div>
            </div>
            <div style="background: rgba(255,255,255,0.1); border-radius: 0.75rem; padding: 1rem;">
                <div style="font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 0.5rem; opacity: 0.8;">Rows</div>
                <div style="font-size: 1.125rem; font-weight: 600;">{len(df):,}</div>
            </div>
            <div style="background: rgba(255,255,255,0.1); border-radius: 0.75rem; padding: 1rem;">
                <div style="font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 0.5rem; opacity: 0.8;">Columns</div>
                <div style="font-size: 1.125rem; font-weight: 600;">{len(df.columns)}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    if converted_columns:
        st.markdown(f"""
        <div class="glass-card" style="margin-bottom: 2rem;">
            <div style="display: flex; align-items: center; gap: 1rem; margin-bottom: 1rem;">
                <span style="font-size: 2rem;">⚡</span>
                <h3 style="margin: 0; font-size: 1.25rem; font-weight: 700;">Data Type Conversion</h3>
            </div>
            <div style="background: rgba(255,255,255,0.05); border-radius: 0.75rem; padding: 1rem;">
                <div style="font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 0.5rem; opacity: 0.8;">Converted Columns</div>
                <div style="font-size: 1rem; font-weight: 600;">{', '.join(converted_columns)}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # Dataset status in sidebar
    with st.sidebar:
        UIComponents.render_dataset_status(
            filename=uploaded_file.name,
            rows=len(df),
            columns=len(df.columns)
        )

    render_overview_metrics(df)

    UIComponents.render_spacer()

    # Dynamic Filters Section
    UIComponents.render_section_header(
        "Data Filters",
        "Filter your data to focus on specific subsets",
        "🔍"
    )
    
    with st.expander("Apply Filters", expanded=False):
        numeric_cols = get_numeric_columns(df)
        categorical_cols = get_categorical_columns(df)
        
        filter_conditions = {}
        
        # Categorical filters (multiselect)
        for col in categorical_cols:
            unique_values = df[col].unique()
            if len(unique_values) <= 50:  # Only show if reasonable number of unique values
                selected_values = st.multiselect(
                    f"Filter by {col}",
                    options=unique_values,
                    default=list(unique_values),
                    key=f"cat_filter_{col}"
                )
                if selected_values != list(unique_values):
                    filter_conditions[col] = df[col].isin(selected_values)
        
        # Numerical filters (slider)
        for col in numeric_cols:
            min_val = float(df[col].min())
            max_val = float(df[col].max())
            selected_range = st.slider(
                f"Filter by {col}",
                min_value=min_val,
                max_value=max_val,
                value=(min_val, max_val),
                key=f"num_filter_{col}"
            )
            if selected_range != (min_val, max_val):
                filter_conditions[col] = (df[col] >= selected_range[0]) & (df[col] <= selected_range[1])
        
        # Apply filters
        if filter_conditions:
            combined_filter = pd.Series([True] * len(df))
            for condition in filter_conditions.values():
                combined_filter = combined_filter & condition
            
            filtered_df = df[combined_filter]
            st.info(f"Showing {len(filtered_df)} of {len(df)} rows after filtering")
            df = filtered_df  # Use filtered dataframe for subsequent analysis

    UIComponents.render_spacer()

    # Conditional rendering based on active_section
    active_section = st.session_state.get("active_section")
    
    if active_section == "dashboard":
        st.markdown("## AI Dashboard Builder")
        st.markdown("Describe your dashboard and AI will generate it automatically")
        render_dashboard_builder(df)
    elif active_section == "chat":
        st.markdown("## Chat With Your Data")
        st.markdown("Ask questions about your dataset using AI")
        api_key = st.text_input("Groq API Key", type="password", key="chat_api_key")
        question = st.chat_input("Ask a question about your dataset...", key="chat_input")
        if question:
            with st.spinner("Analyzing dataset..."):
                try:
                    answer, ai_status = ask_data_agent(question, df, api_key)
                    st.session_state["ai_status"] = ai_status
                    if ai_status != AIStatus.CONNECTED:
                        st.markdown("**AI Status:** AI fallback active. Results generated from the dataset directly.")
                    st.markdown(f"**AI Response:**\n\n{answer}")
                except Exception as e:
                    st.markdown(f"**Error:** {str(e)}")
    elif active_section == "cleaning":
        st.markdown("## Data Cleaning")
        st.markdown("Clean and transform your dataset")
        st.markdown("Data cleaning features coming soon...")
    elif active_section == "insights":
        st.markdown("## Insights")
        st.markdown("AI-generated insights from your data")
        st.markdown("Insights features coming soon...")
    else:
        # Default: Show all tabs
        preview_tab, profile_tab, stats_tab, viz_tab, dashboard_tab = st.tabs(
            ["Data Preview", "Data Profile", "Statistics", "Visualizations", "AI Dashboard Builder"]
        )

        with preview_tab:
            render_data_preview(df)

        with profile_tab:
            render_data_profile(df)

        with stats_tab:
            render_statistics(df)

        with viz_tab:
            render_visualizations(df)

        with dashboard_tab:
            render_dashboard_builder(df)

        UIComponents.render_spacer()
        
        # Column Summary with premium styling
        with st.expander("📋 Column Summary"):
            numeric = get_numeric_columns(df)
            categorical = get_categorical_columns(df)
            
            st.markdown("### 📋 Column Types")
            st.markdown(f"**Numeric columns ({len(numeric)}):** {', '.join(numeric) if numeric else 'None'}")
            st.markdown(f"**Categorical columns ({len(categorical)}):** {', '.join(categorical) if categorical else 'None'}")

        UIComponents.render_spacer()
        
        # Chat with Data section
        st.markdown("## Chat With Your Data")
        st.markdown("Ask questions about your dataset using AI")

        api_key = st.text_input(
            "Groq API Key",
            type="password",
            key="main_chat_api_key"
        )

        question = st.chat_input(
            "Ask a question about your dataset...",
            key="main_chat_input"
        )

        if question:
            with st.spinner("Analyzing dataset..."):
                try:
                    answer, ai_status = ask_data_agent(question, df, api_key)
                    st.session_state["ai_status"] = ai_status
                    if ai_status != AIStatus.CONNECTED:
                        st.markdown("**AI Status:** AI fallback active. Results generated from the dataset directly.")
                    st.markdown(f"**AI Response:**\n\n{answer}")
                except Exception as e:
                    st.session_state["ai_status"] = AIStatus.TEMPORARY
                    UIComponents.render_error_state(f"Error: {str(e)}")

    UIComponents.render_spacer()

    # Export Section
    st.markdown("## Export Dashboard")
    st.markdown("Download your analysis results")
    
    export_format = st.selectbox(
        "Export Format",
        ["CSV", "Excel", "HTML"],
        key="export_format_select"
    )
    
    if st.button("Export Dataset", key="export_dataset_btn"):
        if export_format == "CSV":
            csv = df.to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name=f"{uploaded_file.name.split('.')[0]}_export.csv",
                mime="text/csv",
                key="download_csv"
            )
        elif export_format == "Excel":
            buffer = io.BytesIO()
            with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name='Dataset')
            buffer.seek(0)
            st.download_button(
                label="Download Excel",
                data=buffer,
                file_name=f"{uploaded_file.name.split('.')[0]}_export.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="download_excel"
            )
        elif export_format == "HTML":
            html = df.to_html(index=False)
            st.download_button(
                label="Download HTML",
                data=html,
                file_name=f"{uploaded_file.name.split('.')[0]}_export.html",
                mime="text/html",
                key="download_html"
            )

    UIComponents.render_spacer()

    # Settings Panel
    settings_panel = st.session_state.get("settings_panel")
    if settings_panel:
        st.markdown("## Settings")
        st.markdown("Configure your application preferences")
        
        if settings_panel == "api":
            st.markdown("### API Configuration")
            api_key_input = st.text_input("Groq API Key", type="password", value=st.session_state.get("groq_api_key", ""), key="api_key_input")
            if st.button("Save API Key", key="save_api_key"):
                st.session_state["groq_api_key"] = api_key_input
                st.success("API Key saved!")
                st.rerun()
        elif settings_panel == "theme":
            st.markdown("### Theme Settings")
            st.markdown("Use the Theme button in the sidebar to switch between Dark and Light themes.")
        elif settings_panel == "export":
            st.markdown("### Export Settings")
            st.markdown("Export features coming soon...")
        
        if st.button("Close Settings", key="close_settings"):
            st.session_state["settings_panel"] = None
            st.rerun()
        
        st.divider()

    UIComponents.render_spacer()

    # AI Chart Generator section
    st.markdown("## AI Chart Generator")
    st.markdown("Describe the chart you want and AI will create it")

    chart_prompt = st.text_input(
        "Describe the chart you want",
        key="chart_prompt_input"
    )

    if st.button("Generate Chart", key="generate_chart_btn"):
        if not chart_prompt:
            UIComponents.render_error_state("Please enter a chart request")
        else:
            with st.spinner("Generating chart..."):
                try:
                    config, ai_status = get_chart_request(chart_prompt, df, api_key)
                    st.session_state["ai_status"] = ai_status
                    if ai_status != AIStatus.CONNECTED:
                        st.markdown("### 🟡 AI Status")
                        st.markdown("AI fallback used for chart generation. Showing a best-effort visualization.")

                    if config["chart_type"] == "pie":
                        fig = px.pie(df, names=config["x_column"], title=config.get("title"))
                        st.plotly_chart(fig, use_container_width=True)
                    elif config["chart_type"] == "bar":
                        if config.get("y_column"):
                            fig = px.bar(df, x=config["x_column"], y=config["y_column"], title=config.get("title"))
                        else:
                            counts = df[config["x_column"]].value_counts().reset_index()
                            counts.columns = [config["x_column"], "Count"]
                            fig = px.bar(counts, x=config["x_column"], y="Count", title=config.get("title"))
                        st.plotly_chart(fig, use_container_width=True)
                    elif config["chart_type"] == "line":
                        fig = px.line(df, x=config["x_column"], y=config["y_column"], title=config.get("title"))
                        st.plotly_chart(fig, use_container_width=True)
                    elif config["chart_type"] == "scatter":
                        fig = px.scatter(df, x=config["x_column"], y=config["y_column"], title=config.get("title"))
                        st.plotly_chart(fig, use_container_width=True)
                    elif config["chart_type"] == "histogram":
                        fig = px.histogram(df, x=config["x_column"], title=config.get("title"))
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        UIComponents.render_error_state(f"Unsupported chart type: {config.get('chart_type')}")
                except Exception as e:
                    st.session_state["ai_status"] = AIStatus.TEMPORARY
                    UIComponents.render_error_state(f"Chart Generation Error: {str(e)}")


if __name__ == "__main__":
    main()