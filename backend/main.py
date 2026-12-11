"""FastAPI-сервер чат-бота «Домашний помощник» с поддержкой Flashlight ИИ и PECS."""
import os
import logging
from dotenv import load_dotenv
load_dotenv()
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import HTTPException
from pydantic import BaseModel, Field

import dialog
import json
from pathlib import Path
PECS_LIBRARY = json.loads(
    (Path(__file__).parent / "pecs_words.json").read_text(encoding="utf-8")
)
import safety
from logging_setup import setup_logging
from pecs_generator import generate_pecs_card
from ai_assistant import ask_flashlight_assistant

setup_logging()

app = FastAPI(title="Домашний помощник: API", version="0.2.1")

origins = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,http://127.0.0.1:3000",
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in origins if o.strip()],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)


class ChatRequest(BaseModel):
    message: str = Field("", max_length=1000, description="Сообщение родителя.")
    state: Optional[Dict[str, Any]] = Field(None, description="Состояние диалога.")


class ActivityOut(BaseModel):
    id: str
    title: str
    emoji: str
    goal: str
    minutes: int
    materials_text: str
    summary: str
    steps: List[str]
    tip: Optional[str] = None
    simplify: Optional[str] = None
    caution: Optional[str] = None


class ChatResponse(BaseModel):
    reply: str = Field(description="Текст ответа бота.")
    view: str = Field("list", description="'details' или 'list'.")
    quick_replies: List[str] = Field(description="Кнопки быстрых ответов.")
    activities: List[ActivityOut] = Field(description="Занятия.")
    state: Dict[str, Any] = Field(description="Состояние диалога.")
    finished: bool = Field(description="Завершен ли диалог.")
    off_script: bool = Field(False, description="Ответ вне сценария — можно дополнить ИИ.")


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.get("/activities", response_model=List[ActivityOut])
def list_activities(page: int = Query(1, ge=1), limit: int = Query(100, ge=1, le=100)):
    start = (page - 1) * limit
    end = start + limit
    return [dialog._activity_out(a) for a in dialog.ACTIVITIES[start:end]]

@app.get("/pecs/library")
def pecs_library() -> dict:
    return PECS_LIBRARY

@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> Dict[str, Any]:
    """Гибридный роутинг: сначала сценарий, ИИ — только если dialog пометил off_script."""
    try:
        # 1) Всегда сначала экспертный сценарий
        response = dialog.handle_message(req.message, req.state)

        # 2) В ИИ уходим ТОЛЬКО если dialog сам решил, что это вне сценария
        if response.get("off_script") and req.message.strip():
            current_state = dialog.sanitize_state(req.state)
            try:
                ai_reply = ask_flashlight_assistant(req.message, current_state)
                ok, reason = safety.validate_llm_answer(ai_reply)
                if ok:
                    # ИИ пишет короткое вступление, карточку/занятия оставляем от эксперта
                    response["reply"] = ai_reply + "\n\n" + response.get("reply", "")
                else:
                    logging.warning("Ответ ИИ отклонён safety: %s", reason)
            except Exception as ex:
                logging.warning("ИИ недоступен, отдаём ответ экспертной системы: %s", ex)

        # 3) PECS-карточка по запросу
        if req.message and ("карточ" in req.message.lower() or "pecs" in req.message.lower()):
            try:
                generate_pecs_card("Занятие дома", "action")
                response["reply"] += "\n\n🖨️ _Карточка PECS успешно сгенерирована!_"
            except Exception as ex:
                logging.warning(f"Не удалось сгенерировать PECS: {ex}")

        return response

    except Exception as e:
        logging.error("Ошибка обработки диалога (%s)", type(e).__name__)
        raise HTTPException(status_code=500, detail="Ошибка на стороне сервера")