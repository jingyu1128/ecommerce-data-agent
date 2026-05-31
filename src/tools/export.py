from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

from src.session import DataSession


def export_result(
    session: DataSession,
    result_name: str,
    output_dir: str = "output",
) -> dict[str, Any]:
    sources = {**session.dataframes, **session.results}
    if result_name not in sources:
        return {
            "error": f"Result '{result_name}' not found. Available: {list(sources)}"
        }

    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_path = out_path / f"{result_name}_{timestamp}.xlsx"
    sources[result_name].to_excel(file_path, index=False)

    return {
        "status": "ok",
        "path": str(file_path.resolve()),
        "rows": len(sources[result_name]),
    }
