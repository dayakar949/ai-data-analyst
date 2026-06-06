"""Reusable UI Components for Premium SaaS-style Data Analytics Platform."""

from __future__ import annotations

from typing import Any

import streamlit as st


class UIComponents:
    """Collection of reusable UI components for premium SaaS appearance."""
    
    @staticmethod
    def load_custom_css() -> None:
        """Load custom CSS styles."""
        try:
            with open("assets/styles.css", "r", encoding="utf-8") as f:
                st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
        except FileNotFoundError:
            # Fallback to inline styles if file not found
            st.markdown(
                """
                <style>
                .glass-card {
                    background: rgba(30, 41, 59, 0.8);
                    backdrop-filter: blur(20px);
                    border: 1px solid rgba(148, 163, 184, 0.2);
                    border-radius: 1rem;
                    padding: 1.5rem;
                    box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
                }
                .kpi-card {
                    background: rgba(30, 41, 59, 0.8);
                    backdrop-filter: blur(20px);
                    border: 1px solid rgba(148, 163, 184, 0.2);
                    border-radius: 1rem;
                    padding: 1.5rem;
                    box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
                }
                .kpi-icon {
                    font-size: 2.5rem;
                    margin-bottom: 0.5rem;
                }
                .kpi-value {
                    font-size: 2rem;
                    font-weight: 800;
                    color: #f1f5f9;
                }
                .kpi-label {
                    font-size: 0.875rem;
                    font-weight: 500;
                    color: #cbd5e1;
                    text-transform: uppercase;
                }
                </style>
                """,
                unsafe_allow_html=True,
            )
    
    @staticmethod
    def render_hero_section(
        title: str,
        subtitle: str,
        icon: str = "📊",
    ) -> None:
        """Render gradient hero section."""
        st.markdown(
            f"""
            <div class="hero-section animate-fade-in">
                <div style="font-size: 3rem; margin-bottom: 1rem;">{icon}</div>
                <h1 class="hero-title">{title}</h1>
                <p class="hero-subtitle">{subtitle}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    
    @staticmethod
    def render_kpi_card(
        label: str,
        value: float | int | str,
        icon: str = "📊",
        trend: float | None = None,
        trend_direction: str = "up",
        gradient: str = "purple",
    ) -> None:
        """Render premium KPI card with gradient and hover effects."""
        gradient_classes = {
            "purple": "gradient-card-purple",
            "cyan": "gradient-card-cyan",
            "pink": "gradient-card-pink",
            "success": "gradient-card-success",
            "warning": "gradient-card-warning",
        }
        
        gradient_class = gradient_classes.get(gradient, "gradient-card-purple")
        
        trend_html = ""
        if trend is not None:
            trend_icon = "↑" if trend_direction == "up" else "↓"
            trend_class = "kpi-trend-up" if trend_direction == "up" else "kpi-trend-down"
            trend_html = f'<span class="kpi-trend {trend_class}">{trend_icon} {abs(trend):.1f}%</span>'
        
        st.markdown(
            f"""
            <div class="kpi-card animate-scale-in">
                <div class="kpi-icon">{icon}</div>
                <div class="kpi-value">{value}</div>
                <div class="kpi-label">{label}</div>
                {trend_html}
            </div>
            """,
            unsafe_allow_html=True,
        )
    
    @staticmethod
    def render_kpi_row(kpis: list[dict[str, Any]]) -> None:
        """Render a row of KPI cards."""
        if not kpis:
            return
        
        cols = st.columns(min(len(kpis), 4))
        for idx, kpi in enumerate(kpis):
            with cols[idx % len(cols)]:
                UIComponents.render_kpi_card(
                    label=kpi.get("label", ""),
                    value=kpi.get("value", 0),
                    icon=kpi.get("icon", "📊"),
                    trend=kpi.get("trend"),
                    trend_direction=kpi.get("trend_direction", "up"),
                    gradient=kpi.get("gradient", "purple"),
                )
    
    @staticmethod
    def render_progress_tracker(
        steps: list[dict[str, Any]],
        current_step: int,
    ) -> None:
        """Render multi-step progress tracker."""
        steps_html = ""
        
        for idx, step in enumerate(steps):
            is_active = idx == current_step
            is_completed = idx < current_step
            
            status_class = "active" if is_active else ("completed" if is_completed else "")
            icon = "✓" if is_completed else (str(idx + 1) if not is_active else "⟳")
            
            steps_html += f"""
                <div class="progress-step {status_class}">
                    <div class="progress-step-icon">{icon}</div>
                    <div class="progress-step-label">{step['label']}</div>
                </div>
            """
            
            if idx < len(steps) - 1:
                line_class = "completed" if is_completed else ""
                steps_html += f'<div class="progress-line {line_class}"></div>'
        
        st.markdown(
            f'<div class="progress-tracker">{steps_html}</div>',
            unsafe_allow_html=True,
        )
    
    @staticmethod
    def render_glass_card(
        content: str,
        title: str = "",
        icon: str = "",
    ) -> None:
        """Render a polished glass card with optional HTML content."""
        # Render title separately using Streamlit's native components
        if title or icon:
            title_text = f"{icon} {title}" if icon else title
            st.markdown(f"### {title_text}")
        
        # Render content - if it contains HTML, render with unsafe_allow_html=True
        content_html = content.strip()
        if any(tag in content_html for tag in ("<div", "<ul", "<ol", "<table", "<section", "<h", "<blockquote", "<span", "<strong", "<em", "<code")):
            st.markdown(content_html, unsafe_allow_html=True)
        else:
            st.markdown(content_html)

    @staticmethod
    def render_ai_status(status: str = "🟡 AI Temporarily Unavailable") -> None:
        """Render an AI status notification card with badge."""
        status_text = status or "🟡 AI Temporarily Unavailable"
        status_icon = status_text.split()[0] if status_text else "🟡"
        html = f"""
        <div class="glass-card-sm" style="border-color: rgba(139, 92, 246, 0.3);">
            <div style="display:flex; align-items:center; gap:0.75rem;">
                <span style="font-size:1.5rem;">{status_text.split()[0]}</span>
                <div>
                    <div style="font-size:0.75rem; font-weight:600; color:var(--text-muted); text-transform:uppercase; letter-spacing:0.05em;">AI Agent</div>
                    <div style="font-size:0.875rem; color:var(--text-primary); font-weight:500;">{status_text}</div>
                </div>
            </div>
        </div>
        """
        st.markdown(html, unsafe_allow_html=True)

    @staticmethod
    def render_insight_card(
        text: str,
        icon: str = "💡",
        variant: str = "info",
    ) -> None:
        """Render insight card with variant styling."""
        variant_class = f"insight-card {variant}"
        
        st.markdown(
            f"""
            <div class="{variant_class} animate-slide-in">
                <div class="insight-icon">{icon}</div>
                <div class="insight-text">{text}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    
    @staticmethod
    def render_insights(insights: list[str]) -> None:
        """Render multiple insight cards."""
        for insight in insights:
            UIComponents.render_insight_card(insight)
    
    @staticmethod
    def render_empty_state(
        title: str,
        description: str,
        icon: str = "📭",
        action_text: str = "",
        action_callback: Any = None,
    ) -> None:
        """Render empty state with optional action note."""
        action_html = ""
        if action_text:
            action_html = f'<div style="margin-top: 1rem; color: var(--text-primary); font-weight: 600;">{action_text}</div>'

        st.markdown(
            f"""
            <div class="empty-state animate-fade-in">
                <div class="empty-state-icon">{icon}</div>
                <h3 class="empty-state-title">{title}</h3>
                <p class="empty-state-description">{description}</p>
                {action_html}
            </div>
            """,
            unsafe_allow_html=True,
        )
    
    @staticmethod
    def render_error_state(
        message: str,
        icon: str = "⚠️",
    ) -> None:
        """Render error state."""
        st.markdown(
            f"""
            <div class="error-state animate-fade-in">
                <div class="error-icon">{icon}</div>
                <div class="error-message">{message}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    
    @staticmethod
    def render_filter_panel(
        filters: list[dict[str, Any]],
    ) -> None:
        """Render filter panel with filters."""
        header_html = """
            <div class="filter-panel-header">
                <span class="filter-panel-title">🔍 Filters</span>
            </div>
        """
        
        filters_html = '<div class="filter-grid">'
        for filter_config in filters:
            filters_html += f"""
                <div class="filter-item">
                    <span class="filter-label">{filter_config['label']}</span>
                </div>
            """
        filters_html += "</div>"
        
        st.markdown(
            f'<div class="filter-panel">{header_html}{filters_html}</div>',
            unsafe_allow_html=True,
        )
    
    @staticmethod
    def render_sidebar_logo() -> None:
        """Render sidebar logo using Streamlit components."""
        st.markdown("📊 **AI Data Analyst**")
    
    @staticmethod
    def render_sidebar_section(title: str, items: list[dict[str, Any]]) -> None:
        """Render sidebar section with items using Streamlit components."""
        st.markdown(f"**{title}**")
        for item in items:
            st.markdown(f"{item.get('icon', '•')} {item['label']}")
    
    @staticmethod
    def render_dataset_status(
        filename: str,
        rows: int,
        columns: int,
    ) -> None:
        """Render dataset status in sidebar with improved styling."""
        html = f"""
        <div class="glass-card-sm" style="border-color: rgba(139, 92, 246, 0.2);">
            <div style="display:flex; align-items:center; gap:0.75rem; margin-bottom:0.75rem;">
                <span style="font-size:1.5rem;">📁</span>
                <div>
                    <div style="font-size:0.75rem; font-weight:600; color:var(--text-muted); text-transform:uppercase; letter-spacing:0.05em;">Dataset</div>
                    <div style="font-size:0.875rem; color:var(--text-primary); font-weight:500;">{filename}</div>
                </div>
            </div>
            <div style="display:flex; gap:1rem; margin-top:0.5rem;">
                <div style="background:rgba(139, 92, 246, 0.1); border-radius:0.5rem; padding:0.5rem 0.75rem; flex:1;">
                    <div style="font-size:0.625rem; font-weight:600; color:var(--text-muted); text-transform:uppercase; letter-spacing:0.05em;">Rows</div>
                    <div style="font-size:1rem; font-weight:700; color:var(--text-primary);">{rows:,}</div>
                </div>
                <div style="background:rgba(139, 92, 246, 0.1); border-radius:0.5rem; padding:0.5rem 0.75rem; flex:1;">
                    <div style="font-size:0.625rem; font-weight:600; color:var(--text-muted); text-transform:uppercase; letter-spacing:0.05em;">Columns</div>
                    <div style="font-size:1rem; font-weight:700; color:var(--text-primary);">{columns}</div>
                </div>
            </div>
        </div>
        """
        st.markdown(html, unsafe_allow_html=True)
    
    @staticmethod
    def render_ai_credits(
        used: int,
        total: int,
    ) -> None:
        """Render AI credits indicator in sidebar using Streamlit components."""
        percentage = (used / total * 100) if total > 0 else 0
        st.markdown("🤖 **AI Credits**")
        st.markdown(f"{used} / {total} requests")
        st.progress(percentage / 100)
    
    @staticmethod
    def render_stat_card(
        label: str,
        value: str,
        change: str = "",
        positive: bool = True,
    ) -> None:
        """Render stat card with optional change indicator."""
        change_html = ""
        if change:
            change_icon = "↑" if positive else "↓"
            change_color = "var(--accent-emerald)" if positive else "var(--accent-pink)"
            change_html = f'<span style="color: {change_color}; font-size: 0.875rem; font-weight: 600;">{change_icon} {change}</span>'
        
        st.markdown(
            f"""
            <div class="glass-card-sm animate-scale-in">
                <div style="font-size: 0.75rem; color: var(--text-secondary); text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 0.25rem;">
                    {label}
                </div>
                <div style="font-size: 1.5rem; font-weight: 700; color: var(--text-primary); margin-bottom: 0.25rem;">
                    {value}
                </div>
                {change_html}
            </div>
            """,
            unsafe_allow_html=True,
        )
    
    @staticmethod
    def render_section_header(
        title: str,
        subtitle: str = "",
        icon: str = "",
    ) -> None:
        """Render section header with icon and subtitle."""
        st.markdown(
            f"""
            <div style="display: flex; align-items: center; gap: 0.75rem; margin-bottom: 0.5rem;">
                {f'<span style="font-size: 2rem;">{icon}</span>' if icon else ''}
                <div>
                    <h2 style="margin: 0; font-size: 1.5rem;">{title}</h2>
                    {f'<p style="margin: 0; color: var(--text-secondary); font-size: 0.9375rem;">{subtitle}</p>' if subtitle else ''}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown('<hr style="margin: 1rem 0;">', unsafe_allow_html=True)
    
    @staticmethod
    def render_badge(
        text: str,
        variant: str = "primary",
    ) -> None:
        """Render badge with variant styling."""
        variant_colors = {
            "primary": "var(--primary-500)",
            "success": "var(--accent-emerald)",
            "warning": "var(--accent-orange)",
            "error": "var(--accent-pink)",
        }
        
        color = variant_colors.get(variant, "var(--primary-500)")
        
        st.markdown(
            f"""
            <span style="
                background: {color};
                color: white;
                padding: 0.25rem 0.75rem;
                border-radius: 9999px;
                font-size: 0.75rem;
                font-weight: 600;
            ">{text}</span>
            """,
            unsafe_allow_html=True,
        )
    
    @staticmethod
    def render_spacer(height: str = "2rem") -> None:
        """Render spacer with custom height."""
        st.markdown(f'<div style="height: {height};"></div>', unsafe_allow_html=True)
