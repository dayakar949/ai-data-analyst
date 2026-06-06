import pandas as pd

from utils.ai_client import AIStatus, GroqClient, clean_model_output


def ask_data_agent(question, df, api_key):
    client = GroqClient(api_key)

    prompt = f"""
You are a Senior Data Analyst.

Dataset Columns:
{list(df.columns)}

Dataset Shape:
{df.shape}

Sample Data:
{df.head(20).to_string()}

User Question:
{question}

Answer based only on the dataset.
"""

    response = client.generate(prompt)
    if response.status == AIStatus.CONNECTED and response.text:
        return clean_model_output(response.text), response.status

    return _local_fallback_answer(question, df, response.status), response.status


def _local_fallback_answer(question, df, status):
    numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
    categorical_cols = df.select_dtypes(include=["object", "category", "bool"]).columns.tolist()

    header = "🟡 AI is temporarily unavailable. Using local dataset summary instead."
    if status == AIStatus.QUOTA:
        header = "🔴 AI quota has been reached. Please try again later."
    elif status == AIStatus.NOT_CONFIGURED:
        header = "🟡 No Groq API key provided. Using local dataset summary instead."

    summary = [
        f"Rows: {df.shape[0]}",
        f"Columns: {df.shape[1]}",
        f"Numeric columns: {', '.join(numeric_cols) if numeric_cols else 'None'}",
        f"Categorical columns: {', '.join(categorical_cols) if categorical_cols else 'None'}",
    ]

    return f"{header}\n\nDataset Summary:\n" + "\n".join(summary)
