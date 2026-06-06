"""KPI Engine for automatic metric detection and calculation."""

from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd


class KPIConfig:
    """Configuration for a single KPI."""
    
    def __init__(
        self,
        column: str,
        aggregation: str,
        label: str,
        icon: str = "📊",
        format_str: str = "{:,.2f}",
        show_trend: bool = True,
    ):
        self.column = column
        self.aggregation = aggregation
        self.label = label
        self.icon = icon
        self.format_str = format_str
        self.show_trend = show_trend


class KPIResult:
    """Result of KPI calculation."""
    
    def __init__(
        self,
        label: str,
        value: float,
        icon: str,
        format_str: str,
        trend: float | None = None,
        previous_value: float | None = None,
    ):
        self.label = label
        self.value = value
        self.icon = icon
        self.format_str = format_str
        self.trend = trend
        self.previous_value = previous_value
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "label": self.label,
            "value": self.value,
            "icon": self.icon,
            "format_str": self.format_str,
            "trend": self.trend,
            "previous_value": self.previous_value,
        }


class KPIDetector:
    """Detects suitable KPIs from dataset columns."""
    
    ICONS = {
        "revenue": "💰",
        "sales": "💵",
        "profit": "📈",
        "cost": "💸",
        "price": "🏷️",
        "count": "🔢",
        "total": "📊",
        "average": "📉",
        "mean": "📉",
        "sum": "➕",
        "quantity": "📦",
        "amount": "💳",
        "rate": "⚡",
        "score": "🎯",
        "rating": "⭐",
        "percentage": "📊",
        "percent": "📊",
        "runs": "🏏",
        "wickets": "🎳",
        "matches": "🏆",
        "average": "📊",
        "strike_rate": "⚡",
        "players": "👥",
        "teams": "🏟️",
        "customers": "👥",
        "orders": "📦",
        "products": "🛍️",
        "inventory": "📦",
        "default": "📊",
    }
    
    def _get_icon_for_column(self, column: str) -> str:
        """Get appropriate icon based on column name."""
        column_lower = column.lower()
        for key, icon in self.ICONS.items():
            if key in column_lower:
                return icon
        return self.ICONS["default"]
    
    def _detect_aggregation(self, column: str, dtype: str) -> str:
        """Detect appropriate aggregation method for column."""
        column_lower = column.lower()
        
        # Check for count/total keywords
        if any(kw in column_lower for kw in ["count", "total", "sum", "quantity"]):
            return "sum"
        
        # Check for average/mean keywords
        if any(kw in column_lower for kw in ["average", "avg", "mean"]):
            return "mean"
        
        # Check for rate/percentage keywords
        if any(kw in column_lower for kw in ["rate", "percentage", "percent", "ratio"]):
            return "mean"
        
        # Default for numeric columns
        if dtype in ["int64", "float64", "int32", "float32"]:
            return "sum"
        
        return "count"
    
    def detect(self, df: pd.DataFrame) -> List[KPIConfig]:
        """Detect suitable KPIs from dataframe."""
        configs = []
        
        # Get numeric columns
        numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
        
        # Get categorical columns for counting
        categorical_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()
        
        # Generate KPIs for numeric columns
        for col in numeric_cols[:6]:  # Limit to top 6 numeric columns
            aggregation = self._detect_aggregation(col, str(df[col].dtype))
            icon = self._get_icon_for_column(col)
            
            # Create label
            label = col.replace("_", " ").title()
            
            # Determine format
            if aggregation == "count":
                format_str = "{:,.0f}"
            elif "rate" in col.lower() or "percent" in col.lower():
                format_str = "{:,.2f}%"
            else:
                format_str = "{:,.2f}"
            
            config = KPIConfig(
                column=col,
                aggregation=aggregation,
                label=label,
                icon=icon,
                format_str=format_str,
                show_trend=True,
            )
            configs.append(config)
        
        # Add count KPIs for important categorical columns
        for col in categorical_cols[:2]:  # Limit to top 2 categorical columns
            icon = self._get_icon_for_column(col)
            label = f"Total {col.replace('_', ' ').title()}"
            
            config = KPIConfig(
                column=col,
                aggregation="count",
                label=label,
                icon=icon,
                format_str="{:,.0f}",
                show_trend=False,
            )
            configs.append(config)
        
        return configs


class KPIEngine:
    """Calculates KPI values from dataframe."""
    
    def calculate(self, df: pd.DataFrame, config: KPIConfig) -> KPIResult:
        """Calculate a single KPI."""
        column = config.column
        aggregation = config.aggregation
        
        try:
            if aggregation == "sum":
                value = df[column].sum()
            elif aggregation == "mean":
                value = df[column].mean()
            elif aggregation == "median":
                value = df[column].median()
            elif aggregation == "count":
                value = df[column].count()
            elif aggregation == "min":
                value = df[column].min()
            elif aggregation == "max":
                value = df[column].max()
            elif aggregation == "std":
                value = df[column].std()
            else:
                value = df[column].sum()
            
            # Handle NaN
            if pd.isna(value):
                value = 0
            
            return KPIResult(
                label=config.label,
                value=float(value),
                icon=config.icon,
                format_str=config.format_str,
                trend=None,
                previous_value=None,
            )
        except Exception:
            return KPIResult(
                label=config.label,
                value=0.0,
                icon=config.icon,
                format_str=config.format_str,
                trend=None,
                previous_value=None,
            )
    
    def calculate_all(self, df: pd.DataFrame, configs: List[KPIConfig]) -> List[KPIResult]:
        """Calculate all KPIs."""
        results = []
        for config in configs:
            result = self.calculate(df, config)
            results.append(result)
        return results


class AutoKPIGenerator:
    """Automatically generates KPIs for a dataset."""
    
    def __init__(self):
        self.detector = KPIDetector()
        self.engine = KPIEngine()
    
    def generate(self, df: pd.DataFrame, max_kpis: int = 6) -> List[KPIResult]:
        """Generate KPIs automatically from dataset."""
        configs = self.detector.detect(df)
        
        # Limit number of KPIs
        configs = configs[:max_kpis]
        
        # Calculate all KPIs
        results = self.engine.calculate_all(df, configs)
        
        return results
