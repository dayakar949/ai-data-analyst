"""Data loading utilities for CSV and Excel files."""

from __future__ import annotations

from io import BytesIO
from typing import Optional

import pandas as pd
import streamlit as st


SUPPORTED_EXTENSIONS = {".csv", ".xlsx", ".xls"}


def get_file_extension(filename: str) -> str:
    """Return lowercase file extension including the dot."""
    if not filename or "." not in filename:
        return ""
    return f".{filename.rsplit('.', 1)[-1].lower()}"


def is_supported_file(filename: str) -> bool:
    """Check whether the uploaded file type is supported."""
    return get_file_extension(filename) in SUPPORTED_EXTENSIONS


@st.cache_data(show_spinner=False)
def load_dataframe(file_bytes: bytes, filename: str) -> pd.DataFrame:
    """
    Load a CSV or Excel file into a pandas DataFrame.

    Parameters
    ----------
    file_bytes : bytes
        Raw file content from the uploader.
    filename : str
        Original filename used to infer format.

    Returns
    -------
    pd.DataFrame
        Parsed dataset.
    """
    extension = get_file_extension(filename)
    buffer = BytesIO(file_bytes)

    if extension == ".csv":
        return pd.read_csv(buffer)
    if extension in {".xlsx", ".xls"}:
        return pd.read_excel(buffer, engine="openpyxl" if extension == ".xlsx" else None)

    raise ValueError(f"Unsupported file type: {extension or 'unknown'}")


def load_uploaded_file(uploaded_file) -> Optional[pd.DataFrame]:
    """
    Validate and load an uploaded Streamlit file object.

    Returns None when no file is provided or loading fails.
    """
    if uploaded_file is None:
        return None

    filename = uploaded_file.name

    if not is_supported_file(filename):
        st.error("Unsupported file type. Please upload a CSV or Excel file (.csv, .xlsx, .xls).")
        return None

    try:
        return load_dataframe(uploaded_file.getvalue(), filename)
    except Exception as exc:
        st.error(f"Failed to load file: {exc}")
        return None
