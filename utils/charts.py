import plotly.express as px


def build_auto_visualizations(df):
    return []


def get_auto_chart_columns(df):
    cols = df.columns.tolist()

    return {
        "bar": cols,
        "line_x": cols,
        "line_y": cols,
        "pie": cols
    }


def create_bar_chart(df, column):
    value_counts = df[column].value_counts().reset_index()
    value_counts.columns = [column, "Count"]

    return px.bar(
        value_counts,
        x=column,
        y="Count",
        title=f"{column} Distribution"
    )


def create_line_chart(df, x_col, y_col):
    return px.line(
        df,
        x=x_col,
        y=y_col,
        title=f"{y_col} vs {x_col}"
    )


def create_pie_chart(df, column):
    value_counts = df[column].value_counts().reset_index()
    value_counts.columns = [column, "Count"]

    return px.pie(
        value_counts,
        names=column,
        values="Count",
        title=f"{column} Distribution"
    )