"""Dashboard Renderer for rendering dashboard components."""

from __future__ import annotations

from typing import Any

import pandas as pd
import plotly.express as px
import streamlit as st

from utils.dashboard_service import ChartConfig, DashboardConfig
from utils.filter_service import FilterConfig, FilterEngine, FilterGenerator


class DashboardRenderer:
    """Renders dashboard components in Streamlit."""
    
    def __init__(self):
        self.filter_engine = FilterEngine()
        self.filter_generator = FilterGenerator()
    
    def render_kpi_card(self, kpi: dict[str, Any]) -> None:
        """Render a single KPI card."""
        label = kpi.get("label", "")
        value = kpi.get("value", 0)
        icon = kpi.get("icon", "📊")
        format_str = kpi.get("format_str", "{:,.2f}")
        
        # Format the value
        try:
            formatted_value = format_str.format(value)
        except:
            formatted_value = f"{value:,.2f}"
        
        # Create gradient card with CSS class
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-icon">{icon}</div>
                <div class="kpi-value">{formatted_value}</div>
                <div class="kpi-label">{label}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    
    def render_kpi_row(self, kpis: list[dict[str, Any]]) -> None:
        """Render a row of KPI cards."""
        if not kpis:
            return
        
        cols = st.columns(min(len(kpis), 4))
        for idx, kpi in enumerate(kpis):
            with cols[idx % len(cols)]:
                self.render_kpi_card(kpi)
    
    def render_chart(self, df: pd.DataFrame, chart: ChartConfig) -> None:
        """Render a single chart."""
        chart_type = chart.chart_type
        x_col = chart.x_column
        y_col = chart.y_column
        color_col = chart.color_column
        title = chart.title
        
        try:
            if chart_type == "bar":
                if x_col and y_col:
                    fig = px.bar(
                        df,
                        x=x_col,
                        y=y_col,
                        color=color_col,
                        title=title,
                    )
                elif x_col:
                    value_counts = df[x_col].value_counts().reset_index()
                    value_counts.columns = [x_col, "Count"]
                    fig = px.bar(value_counts, x=x_col, y="Count", title=title)
            
            elif chart_type == "line":
                if x_col and y_col:
                    fig = px.line(
                        df,
                        x=x_col,
                        y=y_col,
                        color=color_col,
                        title=title,
                    )
            
            elif chart_type == "pie":
                if x_col:
                    value_counts = df[x_col].value_counts().reset_index()
                    value_counts.columns = [x_col, "Count"]
                    fig = px.pie(
                        value_counts,
                        names=x_col,
                        values="Count",
                        title=title,
                    )
            
            elif chart_type == "scatter":
                if x_col and y_col:
                    fig = px.scatter(
                        df,
                        x=x_col,
                        y=y_col,
                        color=color_col,
                        title=title,
                    )
            
            elif chart_type == "histogram":
                if x_col:
                    fig = px.histogram(df, x=x_col, title=title)
            
            else:
                st.error(f"Unsupported chart type: {chart_type}")
                return
            
            fig.update_layout(
                margin=dict(l=20, r=20, t=40, b=20),
                height=400,
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        except Exception as e:
            st.error(f"Error rendering chart: {str(e)}")
    
    def render_charts_grid(self, df: pd.DataFrame, charts: list[ChartConfig]) -> None:
        """Render charts in a grid layout."""
        if not charts:
            return
        
        for idx, chart in enumerate(charts):
            st.markdown(f"### {chart.title}")
            self.render_chart(df, chart)
            st.divider()
    
    def render_insights(self, insights: list[str]) -> None:
        """Render insights section."""
        if not insights:
            return
        
        st.markdown("### 📊 Key Insights")
        
        for insight in insights:
            st.markdown(
                f"""
                <div style="
                    background: #f0f9ff;
                    border-left: 4px solid #3b82f6;
                    padding: 1rem;
                    margin-bottom: 0.75rem;
                    border-radius: 4px;
                ">
                    {insight}
                </div>
                """,
                unsafe_allow_html=True,
            )
    
    def render_recommendations(self, recommendations: list[str]) -> None:
        """Render recommendations section."""
        if not recommendations:
            return
        
        st.markdown("### 💡 Recommendations")
        
        for rec in recommendations:
            st.markdown(
                f"""
                <div style="
                    background: #f0fdf4;
                    border-left: 4px solid #22c55e;
                    padding: 1rem;
                    margin-bottom: 0.75rem;
                    border-radius: 4px;
                ">
                    {rec}
                </div>
                """,
                unsafe_allow_html=True,
            )
    
    def render_filters(self, filters: list[FilterConfig]) -> dict[str, Any]:
        """Render filter controls and return selected values."""
        if not filters:
            return {}
        
        st.markdown("### 🔍 Filters")
        
        filter_values = {}
        
        for filter_config in filters:
            col = filter_config.column
            filter_type = filter_config.filter_type
            label = filter_config.label
            options = filter_config.options
            min_val = filter_config.min_value
            max_val = filter_config.max_value
            
            if filter_type == "dropdown":
                if options:
                    selected = st.selectbox(
                        label,
                        options=["All"] + options,
                        key=f"dashboard_filter_{col}",
                    )
                    filter_values[col] = selected if selected != "All" else None
            
            elif filter_type == "multiselect":
                if options:
                    selected = st.multiselect(
                        label,
                        options=options,
                        key=f"dashboard_filter_{col}",
                    )
                    filter_values[col] = selected if selected else None
            
            elif filter_type == "slider":
                if min_val is not None and max_val is not None:
                    selected = st.slider(
                        label,
                        min_value=float(min_val),
                        max_value=float(max_val),
                        value=(float(min_val), float(max_val)),
                        key=f"dashboard_filter_{col}",
                    )
                    filter_values[col] = selected
            
            elif filter_type == "search":
                selected = st.text_input(
                    label,
                    key=f"dashboard_filter_{col}",
                )
                filter_values[col] = selected if selected else None
            
            elif filter_type == "date_range":
                if min_val is not None and max_val is not None:
                    selected = st.date_input(
                        label,
                        value=(min_val, max_val),
                        key=f"dashboard_filter_{col}",
                    )
                    filter_values[col] = selected
        
        return filter_values
    
    def render_dashboard(
        self,
        df: pd.DataFrame,
        dashboard: DashboardConfig,
        show_filters: bool = True,
    ) -> None:
        """Render complete dashboard."""
        # Render title
        st.markdown(f"# {dashboard.title}")
        st.divider()
        
        # Generate and render filters
        filtered_df = df.copy()
        if show_filters:
            with st.expander("🔍 Filters", expanded=False):
                filters = self.filter_generator.generate(df)
                filter_values = self.render_filters(filters)
                filtered_df = self.filter_engine.apply(df, filter_values)
            
            st.divider()
        
        # Render KPIs
        st.markdown("## 📊 Key Performance Indicators")
        kpis_dict = [kpi.to_dict() for kpi in dashboard.kpis]
        self.render_kpi_row(kpis_dict)
        st.divider()
        
        # Render charts
        st.markdown("## 📈 Visualizations")
        self.render_charts_grid(filtered_df, dashboard.charts)
        
        # Render insights
        self.render_insights(dashboard.insights)
        
        # Render recommendations
        self.render_recommendations(dashboard.recommendations)
