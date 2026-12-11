"""Модуль быстрого ИИ-помощника на базе Gemini для свободных вопросов."""
import os
from typing import Dict, Any
from google import genai

def ask_flashlight_assistant(message: str, state: Dict[str, Any]) -> str:
    """Обрабатывает свободные вопросы родителя с помощью Gemini."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return (
            "Я получил ваш вопрос! Для работы ИИ-помощника укажите ключ "
            "в переменной окружения: `GEMINI_API_KEY=ваш_ключ` "
            "(бесплатный ключ можно взять на aistudio.google.com)."
        )

    try:
        client = genai.Client(api_key=api_key)

        child_info = f"Возраст: {state.get('age')}, Особенности: {state.get('special')}, Цель: {state.get('goal')}"

        system_prompt = (
            "Ты — эмпатичный, профессиональный помощник-дефектолог для родителей детей "
            "с особыми образовательными потребностями (ООП). Дай короткий, практичный "
            "и поддерживающий совет, опираясь на принципы доказательной педагогики и АВА-терапии. "
            "Не ставь диагнозов. Пиши простым, тёплым языком. Напомни в конце, что ты не заменяешь специалиста."
        )

        user_prompt = f"Информация о ребёнке: {child_info}\n\nВопрос родителя: {message}"

        # Используем быструю и лёгкую модель Flash-Lite
        response = client.models.generate_content(
            model="gemini-2.5-flash-lite",
            contents=user_prompt,
            config={"system_instruction": system_prompt},
        )

        return response.text

    except Exception as e:
        return f"Не удалось получить ответ от ИИ-помощника через Gemini. Ошибка: {str(e)}"