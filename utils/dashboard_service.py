"""Dashboard Service for AI-powered dashboard generation."""

from __future__ import annotations

import json
from typing import Any, Dict, List

import pandas as pd

from utils.ai_client import AIStatus, GroqClient, clean_model_output
from utils.kpi_engine import AutoKPIGenerator, KPIResult


class ChartConfig:
    """Configuration for a single chart in dashboard."""

    def __init__(
        self,
        chart_type: str,
        x_column: str | None = None,
        y_column: str | None = None,
        color_column: str | None = None,
        title: str = "",
    ):
        self.chart_type = chart_type
        self.x_column = x_column
        self.y_column = y_column
        self.color_column = color_column
        self.title = title

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "chart_type": self.chart_type,
            "x_column": self.x_column,
            "y_column": self.y_column,
            "color_column": self.color_column,
            "title": self.title,
        }


class DashboardConfig:
    """Complete dashboard configuration."""

    def __init__(
        self,
        title: str,
        kpis: List[KPIResult],
        charts: List[ChartConfig],
        insights: List[str],
        recommendations: List[str],
    ):
        self.title = title
        self.kpis = kpis
        self.charts = charts
        self.insights = insights
        self.recommendations = recommendations

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "title": self.title,
            "kpis": [kpi.to_dict() for kpi in self.kpis],
            "charts": [chart.to_dict() for chart in self.charts],
            "insights": self.insights,
            "recommendations": self.recommendations,
        }


class DashboardAnalyzer:
    """Analyzes dataset to determine dashboard structure."""

    def analyze(self, df: pd.DataFrame, user_prompt: str) -> Dict[str, Any]:
        """Analyze dataset and return analysis results."""
        return {
            "columns": df.columns.tolist(),
            "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
            "shape": df.shape,
            "numeric_columns": df.select_dtypes(include=["number"]).columns.tolist(),
            "categorical_columns": df.select_dtypes(include=["object", "category", "bool"]).columns.tolist(),
            "sample_data": df.head(5).to_dict(),
            "statistics": df.describe().to_dict() if not df.select_dtypes(include=["number"]).empty else {},
            "user_prompt": user_prompt,
        }


class AIDashboardGenerator:
    """Generates dashboard configuration using AI."""

    def __init__(self):
        self.status = AIStatus.NOT_CONFIGURED

    def generate(
        self,
        analysis: Dict[str, Any],
        api_key: str,
    ) -> Dict[str, Any]:
        """Generate dashboard configuration using AI."""
        prompt = self._build_prompt(analysis)
        client = GroqClient(api_key)

        response = client.generate(prompt)
        self.status = response.status

        if response.status == AIStatus.CONNECTED and response.text:
            try:
                payload = json.loads(clean_model_output(response.text))
                if self._is_valid_config(payload):
                    return payload
            except json.JSONDecodeError:
                pass

        return self._generate_fallback_config(analysis)

    def _build_prompt(self, analysis: Dict[str, Any]) -> str:
        columns = analysis["columns"]
        numeric_cols = analysis["numeric_columns"]
        categorical_cols = analysis["categorical_columns"]
        sample_data = analysis["sample_data"]
        user_prompt = analysis["user_prompt"]

        return f"""
You are an expert Dashboard Builder for data analytics.

DATASET INFORMATION:
Columns: {columns}
Numeric Columns: {numeric_cols}
Categorical Columns: {categorical_cols}
Sample Data: {sample_data}

USER REQUEST: {user_prompt}

Your task is to generate a professional dashboard configuration. Analyze the dataset structure and the user's request to create relevant visualizations.

Generate a JSON response with the following structure:

{{
    "title": "Dashboard Title (based on user request and dataset)",
    "kpis": [
        {{
            "column": "column_name",
            "aggregation": "sum|mean|count|median|max|min",
            "label": "Human-readable label",
            "icon": "emoji_icon"
        }}
    ],
    "charts": [
        {{
            "chart_type": "bar|line|pie|scatter|histogram",
            "x_column": "column_name",
            "y_column": "column_name",
            "color_column": "column_name (optional)",
            "title": "Chart title"
        }}
    ],
    "insights": [
        "Specific data-driven insight 1",
        "Specific data-driven insight 2",
        "Specific data-driven insight 3"
    ],
    "recommendations": [
        "Actionable recommendation 1",
        "Actionable recommendation 2"
    ]
}}

RULES:
1. Generate 4-6 KPIs using numeric columns or counts of categorical columns
2. Generate 4-6 charts with appropriate types:
   - bar: for categorical vs numeric comparisons
   - line: for trends over time or ordered categories
   - pie: for distribution of a single categorical column
   - scatter: for numeric vs numeric relationships
   - histogram: for distribution of a single numeric column
3. Ensure all column names exist in the dataset
4. For bar/line/scatter charts: x_column should be categorical/date, y_column should be numeric
5. For pie charts: use only categorical columns
6. For histogram: use only numeric columns
7. Generate 3-5 specific insights based on the data
8. Generate 2-3 actionable recommendations
9. Make titles descriptive and professional
10. Use appropriate emojis for KPI icons

Return ONLY valid JSON. Do not include markdown code blocks.
"""

    def _is_valid_config(self, payload: Dict[str, Any]) -> bool:
        if not isinstance(payload, dict):
            return False
        if not payload.get("title") or not isinstance(payload.get("charts"), list):
            return False
        return True

    def _generate_fallback_config(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        numeric_cols = analysis["numeric_columns"]
        categorical_cols = analysis["categorical_columns"]
        user_prompt = analysis["user_prompt"]

        title = user_prompt.strip().title()
        if not title:
            title = "Smart Dashboard"
        title = title.replace("Build A ", "").replace("Build An ", "")
        if not title.lower().endswith("dashboard"):
            title = f"{title} Dashboard"

        kpis = []
        for col in numeric_cols[:4]:
            kpis.append({
                "column": col,
                "aggregation": "sum",
                "label": col.replace("_", " ").title(),
                "icon": "📊",
            })

        if len(categorical_cols) > 0 and len(numeric_cols) > 0:
            kpis.append({
                "column": categorical_cols[0],
                "aggregation": "count",
                "label": f"Total {categorical_cols[0].replace('_', ' ').title()}",
                "icon": "👥",
            })

        charts = self._build_default_charts(numeric_cols, categorical_cols)

        insights = [
            "Dataset structure analyzed successfully.",
            f"This dataset includes {len(numeric_cols)} numeric columns and {len(categorical_cols)} categorical columns.",
        ]

        recommendations = [
            "Use interactive filters to explore segments.",
            "Review the visualizations to identify trends and outliers.",
        ]

        return {
            "title": title,
            "kpis": kpis,
            "charts": charts,
            "insights": insights,
            "recommendations": recommendations,
        }

    def _build_default_charts(self, numeric_cols: List[str], categorical_cols: List[str]) -> List[Dict[str, Any]]:
        charts = []

        if categorical_cols and numeric_cols:
            charts.append({
                "chart_type": "bar",
                "x_column": categorical_cols[0],
                "y_column": numeric_cols[0],
                "color_column": None,
                "title": f"{numeric_cols[0]} by {categorical_cols[0]}",
            })

        if len(numeric_cols) >= 2:
            charts.append({
                "chart_type": "scatter",
                "x_column": numeric_cols[0],
                "y_column": numeric_cols[1],
                "color_column": None,
                "title": f"{numeric_cols[0]} vs {numeric_cols[1]}",
            })

        if categorical_cols:
            charts.append({
                "chart_type": "pie",
                "x_column": categorical_cols[0],
                "y_column": None,
                "color_column": None,
                "title": f"Distribution of {categorical_cols[0]}",
            })

        if numeric_cols:
            charts.append({
                "chart_type": "histogram",
                "x_column": numeric_cols[0],
                "y_column": None,
                "color_column": None,
                "title": f"Distribution of {numeric_cols[0]}",
            })

        return charts


class DashboardService:
    """Main service for dashboard generation."""

    def __init__(self):
        self.analyzer = DashboardAnalyzer()
        self.ai_generator = AIDashboardGenerator()
        self.kpi_generator = AutoKPIGenerator()

    def generate_dashboard(
        self,
        df: pd.DataFrame,
        user_prompt: str,
        api_key: str,
    ) -> tuple[DashboardConfig, str]:
        """Generate complete dashboard configuration."""
        analysis = self.analyzer.analyze(df, user_prompt)
        ai_config = self.ai_generator.generate(analysis, api_key)
        kpis = self.kpi_generator.generate(df, max_kpis=6)

        charts: List[ChartConfig] = []
        for chart_data in ai_config.get("charts", []):
            chart = self._normalize_chart_data(chart_data, df)
            if chart is not None:
                charts.append(chart)

        if not charts:
            charts = self._generate_default_charts(df)

        dashboard = DashboardConfig(
            title=ai_config.get("title", "Smart Dashboard"),
            kpis=kpis,
            charts=charts,
            insights=ai_config.get("insights", []),
            recommendations=ai_config.get("recommendations", []),
        )

        return dashboard, self.ai_generator.status

    def _normalize_chart_data(self, chart_data: Dict[str, Any], df: pd.DataFrame) -> ChartConfig | None:
        chart_type = str(chart_data.get("chart_type", "bar")).lower()
        x_column = chart_data.get("x_column") or chart_data.get("x") or chart_data.get("column")
        y_column = chart_data.get("y_column") or chart_data.get("y")
        color_column = chart_data.get("color_column") or chart_data.get("color")
        title = chart_data.get("title") or chart_data.get("chart_title") or ""

        if chart_type not in {"bar", "line", "pie", "scatter", "histogram"}:
            return None

        if chart_type in {"bar", "line", "scatter"}:
            if not x_column or not y_column:
                return None
            if x_column not in df.columns or y_column not in df.columns:
                return None

        if chart_type == "pie":
            if not x_column or x_column not in df.columns:
                return None

        if chart_type == "histogram":
            if not x_column or x_column not in df.columns:
                return None

        if not title:
            title = self._build_chart_title(chart_type, x_column, y_column)

        return ChartConfig(
            chart_type=chart_type,
            x_column=x_column,
            y_column=y_column,
            color_column=color_column,
            title=title,
        )

    def _build_chart_title(self, chart_type: str, x_column: str | None, y_column: str | None) -> str:
        if chart_type == "pie" and x_column:
            return f"Distribution of {x_column}"
        if chart_type in {"bar", "line"} and x_column and y_column:
            return f"{y_column} by {x_column}"
        if chart_type == "scatter" and x_column and y_column:
            return f"{x_column} vs {y_column}"
        if chart_type == "histogram" and x_column:
            return f"Distribution of {x_column}"
        return "Data Visualization"

    def _generate_default_charts(self, df: pd.DataFrame) -> List[ChartConfig]:
        numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
        categorical_cols = df.select_dtypes(include=["object", "category", "bool"]).columns.tolist()
        charts: List[ChartConfig] = []

        if categorical_cols and numeric_cols:
            charts.append(
                ChartConfig(
                    chart_type="bar",
                    x_column=categorical_cols[0],
                    y_column=numeric_cols[0],
                    title=f"{numeric_cols[0]} by {categorical_cols[0]}",
                )
            )

        if len(numeric_cols) >= 2:
            charts.append(
                ChartConfig(
                    chart_type="scatter",
                    x_column=numeric_cols[0],
                    y_column=numeric_cols[1],
                    title=f"{numeric_cols[0]} vs {numeric_cols[1]}",
                )
            )

        if categorical_cols:
            charts.append(
                ChartConfig(
                    chart_type="pie",
                    x_column=categorical_cols[0],
                    title=f"Distribution of {categorical_cols[0]}",
                )
            )

        if numeric_cols:
            charts.append(
                ChartConfig(
                    chart_type="histogram",
                    x_column=numeric_cols[0],
                    title=f"Distribution of {numeric_cols[0]}",
                )
            )

        return charts

