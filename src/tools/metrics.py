from __future__ import annotations

from typing import Any

import pandas as pd

from src.session import DataSession
from src.tools.file_loader import _detect_columns

METRIC_DEFINITIONS: dict[str, str] = {
    "gmv": "sum(pay_amount)",
    "order_count": "count(distinct order_id)",
    "aov": "gmv / order_count",
    "units_sold": "sum(quantity)",
    "refund_rate": "sum(refund_amount) / gmv",
    "roas": "sum(ad_revenue) / sum(ad_spend)",
    "conversion_rate": "order_count / sum(clicks)",
}


def _resolve_col(
    detected: dict[str, str | None],
    overrides: dict[str, str] | None,
    field: str,
) -> str | None:
    if overrides and field in overrides:
        return overrides[field]
    return detected.get(field)


def calc_ecommerce_metrics(
    session: DataSession,
    dataframe_name: str,
    metrics: list[str],
    group_by: list[str] | None = None,
    column_mapping: dict[str, str] | None = None,
) -> dict[str, Any]:
    if dataframe_name not in session.dataframes:
        return {"error": f"DataFrame '{dataframe_name}' not found"}

    df = session.dataframes[dataframe_name].copy()
    detected = _detect_columns(df)
    mapping = column_mapping or {}

    unknown = [m for m in metrics if m not in METRIC_DEFINITIONS]
    if unknown:
        return {"error": f"Unknown metrics: {unknown}. Available: {list(METRIC_DEFINITIONS)}"}

    pay_col = _resolve_col(detected, mapping, "pay_amount")
    order_col = _resolve_col(detected, mapping, "order_id")
    qty_col = _resolve_col(detected, mapping, "quantity")
    refund_col = _resolve_col(detected, mapping, "refund_amount")
    spend_col = _resolve_col(detected, mapping, "ad_spend")
    revenue_col = _resolve_col(detected, mapping, "ad_revenue")
    clicks_col = _resolve_col(detected, mapping, "clicks")

    def _agg_frame(frame: pd.DataFrame) -> dict[str, Any]:
        result: dict[str, Any] = {}
        gmv = frame[pay_col].sum() if pay_col and pay_col in frame.columns else None
        order_count = (
            frame[order_col].nunique()
            if order_col and order_col in frame.columns
            else len(frame)
        )

        for metric in metrics:
            if metric == "gmv":
                result["gmv"] = round(float(gmv), 2) if gmv is not None else None
            elif metric == "order_count":
                result["order_count"] = int(order_count)
            elif metric == "aov":
                if gmv is not None and order_count:
                    result["aov"] = round(float(gmv) / order_count, 2)
                else:
                    result["aov"] = None
            elif metric == "units_sold":
                if qty_col and qty_col in frame.columns:
                    result["units_sold"] = int(frame[qty_col].sum())
                else:
                    result["units_sold"] = None
            elif metric == "refund_rate":
                if refund_col and refund_col in frame.columns and gmv:
                    result["refund_rate"] = round(
                        float(frame[refund_col].sum()) / float(gmv), 4
                    )
                else:
                    result["refund_rate"] = None
            elif metric == "roas":
                if (
                    spend_col
                    and revenue_col
                    and spend_col in frame.columns
                    and revenue_col in frame.columns
                ):
                    spend = frame[spend_col].sum()
                    result["roas"] = (
                        round(float(frame[revenue_col].sum()) / float(spend), 2)
                        if spend
                        else None
                    )
                else:
                    result["roas"] = None
            elif metric == "conversion_rate":
                if clicks_col and clicks_col in frame.columns and order_count:
                    clicks = frame[clicks_col].sum()
                    result["conversion_rate"] = (
                        round(order_count / float(clicks), 4) if clicks else None
                    )
                else:
                    result["conversion_rate"] = None
        return result

    if group_by:
        missing = [c for c in group_by if c not in df.columns]
        if missing:
            return {"error": f"Group columns not found: {missing}"}
        rows = []
        for keys, group in df.groupby(group_by, dropna=False):
            if not isinstance(keys, tuple):
                keys = (keys,)
            row = dict(zip(group_by, keys))
            row.update(_agg_frame(group))
            rows.append(row)
        result_df = pd.DataFrame(rows)
        result_name = f"{dataframe_name}_metrics"
        session.results[result_name] = result_df
        return {
            "status": "ok",
            "result_name": result_name,
            "rows": len(result_df),
            "data": result_df.head(50).to_dict(orient="records"),
            "columns_used": {
                "pay_amount": pay_col,
                "order_id": order_col,
                "quantity": qty_col,
            },
        }

    return {
        "status": "ok",
        "metrics": _agg_frame(df),
        "columns_used": {
            "pay_amount": pay_col,
            "order_id": order_col,
            "quantity": qty_col,
        },
    }
