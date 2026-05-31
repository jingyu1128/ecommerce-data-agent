from __future__ import annotations

import json
from typing import Any

from src.session import DataSession
from src.tools.export import export_result
from src.tools.file_loader import describe_dataframe, list_dataframes, load_file
from src.tools.metrics import calc_ecommerce_metrics
from src.tools.query import query_dataframe

TOOL_SCHEMAS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "load_file",
            "description": "加载 Excel 或 CSV 文件到会话，返回列名、行数、字段识别结果和样例数据",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "文件绝对或相对路径"},
                    "sheet": {"type": "string", "description": "Excel sheet 名称，可选"},
                    "encoding": {"type": "string", "description": "CSV 编码，可选"},
                },
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_dataframes",
            "description": "列出当前会话中已加载的所有数据表",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "describe_dataframe",
            "description": "查看指定数据表的列信息、字段识别、数值统计和样例",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "数据表名称"},
                },
                "required": ["name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calc_ecommerce_metrics",
            "description": "计算电商指标：gmv, order_count, aov, units_sold, refund_rate, roas, conversion_rate",
            "parameters": {
                "type": "object",
                "properties": {
                    "dataframe_name": {"type": "string"},
                    "metrics": {
                        "type": "array",
                        "items": {"type": "string"},
                    },
                    "group_by": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "分组字段，如渠道、类目",
                    },
                    "column_mapping": {
                        "type": "object",
                        "description": "手动指定列映射，如 {\"pay_amount\": \"实付金额\"}",
                    },
                },
                "required": ["dataframe_name", "metrics"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "query_dataframe",
            "description": "对数据表做分组聚合、筛选、排序查询",
            "parameters": {
                "type": "object",
                "properties": {
                    "dataframe_name": {"type": "string"},
                    "group_by": {"type": "array", "items": {"type": "string"}},
                    "aggregations": {
                        "type": "object",
                        "description": "列名到聚合函数，如 {\"实付金额\": \"sum\"}",
                    },
                    "sort_by": {"type": "string"},
                    "ascending": {"type": "boolean"},
                    "limit": {"type": "integer"},
                    "filters": {
                        "type": "object",
                        "description": "等值筛选，如 {\"渠道\": \"天猫\"}",
                    },
                },
                "required": ["dataframe_name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "export_result",
            "description": "将分析结果导出为 Excel 文件",
            "parameters": {
                "type": "object",
                "properties": {
                    "result_name": {"type": "string", "description": "数据表或结果表名称"},
                    "output_dir": {"type": "string", "description": "输出目录，默认 output"},
                },
                "required": ["result_name"],
            },
        },
    },
]


def execute_tool(session: DataSession, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    if name == "load_file":
        return load_file(session, **arguments)
    if name == "list_dataframes":
        return list_dataframes(session)
    if name == "describe_dataframe":
        return describe_dataframe(session, **arguments)
    if name == "calc_ecommerce_metrics":
        return calc_ecommerce_metrics(session, **arguments)
    if name == "query_dataframe":
        return query_dataframe(session, **arguments)
    if name == "export_result":
        return export_result(session, **arguments)
    return {"error": f"Unknown tool: {name}"}


def tool_result_text(result: dict[str, Any]) -> str:
    return json.dumps(result, ensure_ascii=False, default=str)
