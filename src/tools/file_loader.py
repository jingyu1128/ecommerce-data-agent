from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import pandas as pd

from src.session import DataSession

# 常见电商字段别名 → 标准名
COLUMN_ALIASES: dict[str, list[str]] = {
    "order_id": ["订单号", "order_id", "order_no", "子订单编号", "订单编号"],
    "pay_amount": ["实付金额", "成交金额", "gmv", "GMV", "支付金额", "pay_amount", "销售额"],
    "order_time": ["付款时间", "支付时间", "下单时间", "order_time", "pay_time", "日期"],
    "channel": ["渠道", "来源", "channel", "平台", "店铺"],
    "sku": ["sku", "SKU", "商品编码", "货号", "商品ID"],
    "category": ["类目", "品类", "category", "一级类目"],
    "quantity": ["数量", "购买数量", "qty", "quantity", "件数"],
    "refund_amount": ["退款金额", "退款", "refund_amount"],
    "ad_spend": ["花费", "消耗", "广告花费", "ad_spend", "cost"],
    "ad_revenue": ["广告成交", "广告收入", "ad_revenue"],
    "clicks": ["点击", "点击量", "clicks"],
}


def _detect_columns(df: pd.DataFrame) -> dict[str, str | None]:
    cols_lower = {c: c for c in df.columns}
    detected: dict[str, str | None] = {}
    for standard, aliases in COLUMN_ALIASES.items():
        found = None
        for alias in aliases:
            for col in df.columns:
                if col == alias or col.lower() == alias.lower():
                    found = col
                    break
            if found:
                break
        detected[standard] = found
    return detected


def _df_summary(df: pd.DataFrame, name: str) -> dict[str, Any]:
    preview = df.head(5).fillna("").astype(str).to_dict(orient="records")
    return {
        "name": name,
        "rows": len(df),
        "columns": list(df.columns),
        "dtypes": {c: str(t) for c, t in df.dtypes.items()},
        "detected_fields": _detect_columns(df),
        "preview": preview,
    }


def _safe_name(path: str) -> str:
    stem = Path(path).stem
    return re.sub(r"[^\w\u4e00-\u9fff-]", "_", stem) or "data"


def load_file(
    session: DataSession,
    path: str,
    sheet: str | None = None,
    encoding: str | None = None,
) -> dict[str, Any]:
    file_path = Path(path).expanduser().resolve()
    if not file_path.exists():
        return {"error": f"File not found: {file_path}"}

    suffix = file_path.suffix.lower()
    try:
        if suffix in (".xlsx", ".xls"):
            if sheet:
                df = pd.read_excel(file_path, sheet_name=sheet)
                sheets = [sheet]
            else:
                all_sheets = pd.read_excel(file_path, sheet_name=None)
                sheets = list(all_sheets.keys())
                if len(sheets) == 1:
                    df = all_sheets[sheets[0]]
                else:
                    loaded = []
                    for sname, sdf in all_sheets.items():
                        name = f"{_safe_name(path)}_{sname}"
                        session.dataframes[name] = sdf
                        session.metadata[name] = {"source": str(file_path), "sheet": sname}
                        loaded.append(_df_summary(sdf, name))
                    return {
                        "status": "ok",
                        "message": f"Loaded {len(sheets)} sheets",
                        "sheets": sheets,
                        "dataframes": loaded,
                    }
        elif suffix == ".csv":
            encodings = [encoding] if encoding else ["utf-8-sig", "utf-8", "gbk", "gb18030"]
            df = None
            last_err = None
            for enc in encodings:
                try:
                    df = pd.read_csv(file_path, encoding=enc)
                    break
                except UnicodeDecodeError as e:
                    last_err = e
            if df is None:
                return {"error": f"Failed to decode CSV: {last_err}"}
        else:
            return {"error": f"Unsupported format: {suffix}. Use .xlsx, .xls, or .csv"}
    except Exception as e:
        return {"error": str(e)}

    name = _safe_name(path)
    if name in session.dataframes:
        name = f"{name}_{len(session.dataframes)}"
    session.dataframes[name] = df
    session.metadata[name] = {"source": str(file_path), "sheet": sheet}
    return {
        "status": "ok",
        "dataframe": _df_summary(df, name),
    }


def list_dataframes(session: DataSession) -> dict[str, Any]:
    if not session.dataframes:
        return {"dataframes": [], "message": "No data loaded yet"}
    return {
        "dataframes": [
            {"name": n, "rows": len(df), "columns": list(df.columns)}
            for n, df in session.dataframes.items()
        ]
    }


def describe_dataframe(session: DataSession, name: str) -> dict[str, Any]:
    if name not in session.dataframes:
        return {"error": f"DataFrame '{name}' not found. Available: {list(session.dataframes)}"}
    df = session.dataframes[name]
    summary = _df_summary(df, name)
    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    if numeric_cols:
        summary["numeric_stats"] = (
            df[numeric_cols].describe().round(2).to_dict()
        )
    return summary
