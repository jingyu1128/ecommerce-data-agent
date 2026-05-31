from __future__ import annotations

import json
from typing import Any

from src.llm import chat_completion
from src.prompts import SYSTEM_PROMPT
from src.session import DataSession
from src.tools.registry import TOOL_SCHEMAS, execute_tool, tool_result_text

MAX_ITERATIONS = 12


class EcommerceAnalysisAgent:
    def __init__(self, session: DataSession) -> None:
        self.session = session
        self.messages: list[dict[str, Any]] = [
            {"role": "system", "content": SYSTEM_PROMPT},
        ]

    def chat(self, user_message: str) -> str:
        self.messages.append({"role": "user", "content": user_message})

        for _ in range(MAX_ITERATIONS):
            response = chat_completion(self.messages, tools=TOOL_SCHEMAS)
            choice = response.choices[0]
            message = choice.message

            assistant_msg: dict[str, Any] = {
                "role": "assistant",
                "content": message.content or "",
            }
            if message.tool_calls:
                assistant_msg["tool_calls"] = [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments,
                        },
                    }
                    for tc in message.tool_calls
                ]
            self.messages.append(assistant_msg)

            if not message.tool_calls:
                return message.content or ""

            for tool_call in message.tool_calls:
                fn_name = tool_call.function.name
                try:
                    fn_args = json.loads(tool_call.function.arguments or "{}")
                except json.JSONDecodeError:
                    fn_args = {}

                result = execute_tool(self.session, fn_name, fn_args)
                self.messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": tool_result_text(result),
                    }
                )

        return "分析步骤过多，请缩小问题范围后重试。"
