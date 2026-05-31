#!/usr/bin/env python3
"""CLI entry for the e-commerce data analysis agent."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Allow running as `python main.py` from project root
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.agent import EcommerceAnalysisAgent
from src.session import store


def main() -> None:
    parser = argparse.ArgumentParser(description="电商运营数据分析 Agent")
    parser.add_argument(
        "-f", "--file",
        help="启动时预加载的数据文件路径",
    )
    parser.add_argument(
        "-q", "--question",
        help="单次提问模式，不进入交互",
    )
    args = parser.parse_args()

    session = store.create()
    agent = EcommerceAnalysisAgent(session)

    if args.file:
        file_path = str(Path(args.file).resolve())
        preload_msg = f"请先加载文件 {file_path}，然后告诉我有哪些字段。"
        print(f"[预加载] {file_path}")
        print(agent.chat(preload_msg))
        print()

    if args.question:
        print(agent.chat(args.question))
        return

    print("电商数据分析 Agent（输入 quit 退出）")
    print(f"Session ID: {session.id}")
    print("-" * 40)

    while True:
        try:
            user_input = input("\n你: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n再见。")
            break

        if not user_input:
            continue
        if user_input.lower() in {"quit", "exit", "q"}:
            print("再见。")
            break

        print("\nAgent:")
        print(agent.chat(user_input))


if __name__ == "__main__":
    main()
