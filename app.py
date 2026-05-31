"""Gradio web UI for the e-commerce data analysis agent."""

from __future__ import annotations

import sys
from pathlib import Path

import gradio as gr

sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.agent import EcommerceAnalysisAgent
from src.session import store

_agents: dict[str, EcommerceAnalysisAgent] = {}


def _get_agent(session_id: str | None) -> tuple[EcommerceAnalysisAgent, str]:
    if session_id and session_id in _agents:
        return _agents[session_id], session_id
    session = store.create()
    agent = EcommerceAnalysisAgent(session)
    _agents[session.id] = agent
    return agent, session.id


def chat_fn(message: str, history: list, session_id: str | None):
    if not message.strip():
        return history, session_id, ""
    agent, sid = _get_agent(session_id)
    reply = agent.chat(message)
    history = history + [(message, reply)]
    return history, sid, ""


def upload_fn(file_obj, session_id: str | None):
    if file_obj is None:
        return session_id, "请先选择文件"
    agent, sid = _get_agent(session_id)
    path = file_obj.name if hasattr(file_obj, "name") else str(file_obj)
    reply = agent.chat(f"请加载文件 {path}，并简要说明字段和行数。")
    return sid, reply


def build_ui() -> gr.Blocks:
    with gr.Blocks(title="电商数据分析 Agent") as demo:
        gr.Markdown("# 电商运营数据分析 Agent\n上传 Excel/CSV，用自然语言提问。")

        session_state = gr.State(value=None)

        with gr.Row():
            file_input = gr.File(label="上传数据文件", file_types=[".csv", ".xlsx", ".xls"])
            upload_btn = gr.Button("加载文件")
        upload_output = gr.Textbox(label="加载结果", lines=4)

        chatbot = gr.Chatbot(label="对话", height=400)
        msg = gr.Textbox(label="你的问题", placeholder="例如：各渠道 GMV 和客单价是多少？")
        send_btn = gr.Button("发送", variant="primary")

        upload_btn.click(
            upload_fn,
            inputs=[file_input, session_state],
            outputs=[session_state, upload_output],
        )
        send_btn.click(
            chat_fn,
            inputs=[msg, chatbot, session_state],
            outputs=[chatbot, session_state, msg],
        )
        msg.submit(
            chat_fn,
            inputs=[msg, chatbot, session_state],
            outputs=[chatbot, session_state, msg],
        )

    return demo


if __name__ == "__main__":
    build_ui().launch()
