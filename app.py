import os
import re
import uuid
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

import chainlit as cl
from src.agent.graph import build_agent

agent = build_agent()

_PROFILE_PATH = Path(__file__).parent / "profile.md"


def _get_user_name() -> str:
    if not _PROFILE_PATH.exists():
        return "você"
    match = re.search(r"\*\*Nome:\*\*\s*(.+)", _PROFILE_PATH.read_text(encoding="utf-8"))
    if match:
        name = match.group(1).strip()
        if name and name != "Seu Nome":
            return name.split()[0]
    return "você"


@cl.on_chat_start
async def on_chat_start():
    cl.user_session.set("thread_id", str(uuid.uuid4()))
    name = _get_user_name()

    await cl.Message(
        content=(
            f"Olá, {name}! Sou seu mentor de carreira para recolocação na área de dados e AI.\n\n"
            "Posso te ajudar com:\n"
            "- **Diagnóstico** do seu posicionamento atual\n"
            "- **Otimização** do CV e LinkedIn para ATS e Gupy\n"
            "- **Análise de vagas** — cole a descrição e comparo com seu perfil\n"
            "- **Preparação** para entrevistas técnicas e comportamentais\n"
            "- **Estratégia** de visibilidade e networking\n\n"
            "Por onde você quer começar?"
        )
    ).send()


@cl.on_message
async def on_message(message: cl.Message):
    thread_id = cl.user_session.get("thread_id")
    config = {"configurable": {"thread_id": thread_id}}

    msg = cl.Message(content="")
    await msg.send()

    async for event in agent.astream_events(
        {"messages": [{"role": "user", "content": message.content}]},
        config=config,
        version="v2",
    ):
        if event["event"] == "on_chat_model_stream":
            chunk = event["data"]["chunk"]
            if not chunk.content:
                continue
            if isinstance(chunk.content, str):
                await msg.stream_token(chunk.content)
            elif isinstance(chunk.content, list):
                for part in chunk.content:
                    if isinstance(part, dict) and part.get("type") == "text":
                        await msg.stream_token(part["text"])

    await msg.update()
