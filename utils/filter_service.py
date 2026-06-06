"""Filter Service for dynamic slicer generation."""

from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd


class FilterConfig:
    """Configuration for a single filter."""
    
    def __init__(
        self,
        column: str,
        filter_type: str,
        label: str,
        options: List[Any] | None = None,
        min_value: float | None = None,
        max_value: float | None = None,
        default_value: Any = None,
    ):
        self.column = column
        self.filter_type = filter_type  # dropdown, multiselect, date_range, slider, search, toggle
        self.label = label
        self.options = options
        self.min_value = min_value
        self.max_value = max_value
        self.default_value = default_value
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "column": self.column,
            "filter_type": self.filter_type,
            "label": self.label,
            "options": self.options,
            "min_value": self.min_value,
            "max_value": self.max_value,
            "default_value": self.default_value,
        }


class FilterGenerator:
    """Generates appropriate filters based on column types."""
    
    def generate(self, df: pd.DataFrame) -> List[FilterConfig]:
        """Generate filters for all columns in dataframe."""
        filters = []
        
        for column in df.columns:
            dtype = str(df[column].dtype)
            
            # Categorical/Object columns
            if dtype in ["object", "category", "bool"]:
                unique_count = df[column].nunique()
                
                if unique_count <= 20:
                    # Use dropdown or multiselect for low cardinality
                    if unique_count <= 10:
                        filter_type = "dropdown"
                    else:
                        filter_type = "multiselect"
                    
                    options = df[column].dropna().unique().tolist()
                    options = [str(opt) for opt in options]
                    
                    filter_config = FilterConfig(
                        column=column,
                        filter_type=filter_type,
                        label=column.replace("_", " ").title(),
                        options=options,
                        default_value=None,
                    )
                    filters.append(filter_config)
                
                elif unique_count > 20 and unique_count <= 100:
                    # Use search for medium cardinality
                    filter_config = FilterConfig(
                        column=column,
                        filter_type="search",
                        label=column.replace("_", " ").title(),
                        options=None,
                        default_value=None,
                    )
                    filters.append(filter_config)
            
            # Numeric columns
            elif dtype in ["int64", "float64", "int32", "float32"]:
                # Use slider for numeric columns
                min_val = float(df[column].min())
                max_val = float(df[column].max())
                
                filter_config = FilterConfig(
                    column=column,
                    filter_type="slider",
                    label=column.replace("_", " ").title(),
                    options=None,
                    min_value=min_val,
                    max_value=max_val,
                    default_value=None,
                )
                filters.append(filter_config)
            
            # Datetime columns
            elif "datetime" in dtype:
                # Use date range for datetime columns
                min_date = df[column].min()
                max_date = df[column].max()
                
                filter_config = FilterConfig(
                    column=column,
                    filter_type="date_range",
                    label=column.replace("_", " ").title(),
                    options=None,
                    min_value=min_date,
                    max_value=max_date,
                    default_value=None,
                )
                filters.append(filter_config)
        
        return filters


class FilterEngine:
    """Applies filters to dataframe."""
    
    def apply(self, df: pd.DataFrame, filters: Dict[str, Any]) -> pd.DataFrame:
        """Apply filters to dataframe and return filtered result."""
        filtered_df = df.copy()
        
        for column, filter_value in filters.items():
            if filter_value is None or filter_value == "":
                continue

            if column not in filtered_df.columns:
                continue

            if isinstance(filter_value, list):
                if len(filter_value) > 0:
                    filtered_df = filtered_df[filtered_df[column].isin(filter_value)]
                continue

            if isinstance(filter_value, tuple) and len(filter_value) == 2:
                min_val, max_val = filter_value
                if min_val is not None:
                    filtered_df = filtered_df[filtered_df[column] >= min_val]
                if max_val is not None:
                    filtered_df = filtered_df[filtered_df[column] <= max_val]
                continue

            if isinstance(filter_value, str):
                cell_values = filtered_df[column].astype(str)
                if (cell_values == filter_value).any():
                    filtered_df = filtered_df[cell_values == filter_value]
                else:
                    filtered_df = filtered_df[cell_values.str.contains(filter_value, case=False, na=False)]
                continue

        return filtered_df
