import json
from typing import Any

import pandas as pd

from utils.ai_client import AIStatus, GroqClient, clean_model_output


def get_chart_request(question: str, df: pd.DataFrame, api_key: str) -> tuple[dict[str, Any], str]:
    client = GroqClient(api_key)

    prompt = f"""
IMPORTANT RULES:

1. For BAR charts:
   - x must be categorical
   - y must be numeric

2. For LINE charts:
   - x should be date or category
   - y must be numeric

3. For SCATTER charts:
   - x must be numeric
   - y must be numeric

4. For PIE charts:
   - use only one categorical column

User Request:
{question}

Return ONLY VALID JSON.

Examples:

{{
    "chart_type":"pie",
    "column":"Role"
}}

{{
    "chart_type":"bar",
    "x":"Player Name",
    "y":"Runs"
}}

{{
    "chart_type":"line",
    "x":"Matches",
    "y":"Runs"
}}

{{
    "chart_type":"scatter",
    "x":"Runs",
    "y":"AVG"
}}
"""

    response = client.generate(prompt)
    if response.status == AIStatus.CONNECTED and response.text:
        normalized = _normalize_chart_config(response.text)
        if normalized:
            return normalized, response.status

    return _fallback_chart_request(question, df), response.status


def _normalize_chart_config(text: str) -> dict[str, str] | None:
    try:
        payload = json.loads(clean_model_output(text))
    except json.JSONDecodeError:
        return None

    chart_type = payload.get("chart_type") or payload.get("type")
    x_column = payload.get("x_column") or payload.get("x") or payload.get("column")
    y_column = payload.get("y_column") or payload.get("y")
    color_column = payload.get("color_column") or payload.get("color")
    title = payload.get("title") or payload.get("chart_title") or "Smart Chart"

    if not chart_type:
        return None

    chart_type = str(chart_type).lower()
    if chart_type == "pie" and x_column:
        return {
            "chart_type": "pie",
            "x_column": x_column,
            "y_column": None,
            "color_column": color_column,
            "title": title,
        }

    if chart_type in {"bar", "line", "scatter"} and x_column and y_column:
        return {
            "chart_type": chart_type,
            "x_column": x_column,
            "y_column": y_column,
            "color_column": color_column,
            "title": title,
        }

    if chart_type == "histogram" and x_column:
        return {
            "chart_type": "histogram",
            "x_column": x_column,
            "y_column": None,
            "color_column": color_column,
            "title": title,
        }

    return None


def _fallback_chart_request(question: str, df: pd.DataFrame) -> dict[str, str]:
    numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
    categorical_cols = df.select_dtypes(include=["object", "category", "bool"]).columns.tolist()

    question_lower = question.lower()
    if "pie" in question_lower or "distribution" in question_lower or "share" in question_lower:
        if categorical_cols:
            return {
                "chart_type": "pie",
                "x_column": categorical_cols[0],
                "y_column": None,
                "color_column": None,
                "title": f"Distribution of {categorical_cols[0]}",
            }

    if numeric_cols and categorical_cols:
        return {
            "chart_type": "bar",
            "x_column": categorical_cols[0],
            "y_column": numeric_cols[0],
            "color_column": None,
            "title": f"{numeric_cols[0]} by {categorical_cols[0]}",
        }

    if len(numeric_cols) >= 2:
        return {
            "chart_type": "scatter",
            "x_column": numeric_cols[0],
            "y_column": numeric_cols[1],
            "color_column": None,
            "title": f"{numeric_cols[0]} vs {numeric_cols[1]}",
        }

    if numeric_cols:
        return {
            "chart_type": "histogram",
            "x_column": numeric_cols[0],
            "y_column": None,
            "color_column": None,
            "title": f"Distribution of {numeric_cols[0]}",
        }

    return {
        "chart_type": "bar",
        "x_column": df.columns[0] if len(df.columns) > 0 else "",
        "y_column": None,
        "color_column": None,
        "title": "Chart",
    }
