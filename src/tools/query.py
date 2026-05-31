from __future__ import annotations

from typing import Any

import pandas as pd

from src.session import DataSession


def query_dataframe(
    session: DataSession,
    dataframe_name: str,
    group_by: list[str] | None = None,
    aggregations: dict[str, str] | None = None,
    sort_by: str | None = None,
    ascending: bool = False,
    limit: int = 50,
    filters: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Structured aggregation query — safer than arbitrary pandas code."""
    if dataframe_name not in session.dataframes:
        return {"error": f"DataFrame '{dataframe_name}' not found"}

    df = session.dataframes[dataframe_name].copy()

    if filters:
        for col, value in filters.items():
            if col not in df.columns:
                return {"error": f"Filter column '{col}' not found"}
            df = df[df[col] == value]

    agg_map = {"sum": "sum", "mean": "mean", "count": "count", "max": "max", "min": "min", "nunique": "nunique"}

    if group_by:
        missing = [c for c in group_by if c not in df.columns]
        if missing:
            return {"error": f"Group columns not found: {missing}"}

        if aggregations:
            invalid_cols = [c for c in aggregations if c not in df.columns]
            if invalid_cols:
                return {"error": f"Aggregation columns not found: {invalid_cols}"}
            invalid_aggs = [a for a in aggregations.values() if a not in agg_map]
            if invalid_aggs:
                return {"error": f"Invalid aggregations: {invalid_aggs}. Use: {list(agg_map)}"}
            agg_spec = {col: agg_map[fn] for col, fn in aggregations.items()}
            result = df.groupby(group_by, dropna=False).agg(agg_spec).reset_index()
        else:
            result = df.groupby(group_by, dropna=False).size().reset_index(name="count")
    else:
        if aggregations:
            rows = {}
            for col, fn in aggregations.items():
                if col not in df.columns:
                    return {"error": f"Column '{col}' not found"}
                if fn not in agg_map:
                    return {"error": f"Invalid aggregation '{fn}'"}
                rows[col] = getattr(df[col], agg_map[fn])()
            result = pd.DataFrame([rows])
        else:
            result = df.head(limit)

    if sort_by and sort_by in result.columns:
        result = result.sort_values(sort_by, ascending=ascending)

    result = result.head(limit)
    result_name = f"{dataframe_name}_query"
    session.results[result_name] = result

    return {
        "status": "ok",
        "result_name": result_name,
        "rows": len(result),
        "data": result.fillna("").astype(str).to_dict(orient="records"),
    }
