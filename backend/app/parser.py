from __future__ import annotations

# Parses CSV/XLSX uploads and turns them into a concise sales metrics summary.
from io import BytesIO

import pandas as pd


def parse_sales_data(file_data: bytes, filename: str) -> str:
    # Load the spreadsheet first, then calculate the requested business metrics.
    dataframe = _load_dataframe(file_data, filename)
    total_revenue, total_units_sold, top_region = _extract_sales_metrics(dataframe)

    return (
        f"Total Revenue: {total_revenue:.2f}\n"
        f"Total Units Sold: {total_units_sold:.2f}\n"
        f"Top Region: {top_region}"
    )


def _load_dataframe(file_data: bytes, filename: str) -> pd.DataFrame:
    # Choose the correct pandas reader based on the uploaded file extension.
    try:
        if filename.lower().endswith(".csv"):
            dataframe = pd.read_csv(BytesIO(file_data))
        elif filename.lower().endswith((".xlsx", ".xls")):
            dataframe = pd.read_excel(BytesIO(file_data))
        else:
            raise ValueError("Unsupported file format. Please upload a CSV or XLSX file.")
    except Exception as exc:
        raise ValueError("Unable to read the uploaded file. Ensure it is a valid CSV or XLSX.") from exc

    if dataframe.empty:
        raise ValueError("The uploaded file does not contain any rows.")

    dataframe.columns = [str(column).strip() for column in dataframe.columns]
    return dataframe


def _extract_sales_metrics(dataframe: pd.DataFrame) -> tuple[float, float, str]:
    # Map flexible column names from different sales exports to the metrics we need.
    normalized = {column: column.lower().strip() for column in dataframe.columns}
    revenue_column = _find_column(normalized, ["revenue", "sales", "amount", "total", "total sales"])
    units_column = _find_column(normalized, ["units sold", "units", "quantity", "qty", "volume"])
    region_column = _find_column(normalized, ["region", "territory", "location", "market"])

    if not revenue_column:
        raise ValueError("Could not find a revenue column. Expected names like revenue, sales, amount, or total.")

    if not units_column:
        raise ValueError("Could not find a units column. Expected names like units, units sold, quantity, or qty.")

    if not region_column:
        raise ValueError("Could not find a region column. Expected names like region, territory, location, or market.")

    revenue_series = pd.to_numeric(dataframe[revenue_column], errors="coerce").fillna(0)
    units_series = pd.to_numeric(dataframe[units_column], errors="coerce").fillna(0)

    # Aggregate revenue by region so the top-performing region can be identified.
    regional_revenue = (
        dataframe.assign(_revenue=revenue_series)
        .groupby(region_column)["_revenue"]
        .sum()
        .sort_values(ascending=False)
    )

    total_revenue = round(float(revenue_series.sum()), 2)
    total_units_sold = round(float(units_series.sum()), 2)
    top_region_name = str(regional_revenue.index[0]) if not regional_revenue.empty else "Unknown"

    return total_revenue, total_units_sold, top_region_name


def _find_column(normalized_columns: dict[str, str], candidates: list[str]) -> str | None:
    for original, normalized in normalized_columns.items():
        if normalized in candidates:
            return original

    for original, normalized in normalized_columns.items():
        if any(candidate in normalized for candidate in candidates):
            return original

    return None
