"""Проверка ответа ИИ перед отправкой родителю.

Принцип проекта: ИИ не принимает решений, а только оформляет совет эксперта.
Поэтому ответ LLM проверяется на опасный контент; если не прошёл — отбрасывается,
и родитель видит только ответ экспертной системы.
"""
from __future__ import annotations

import re

MIN_LEN = 20
MAX_LEN = 700
MIN_CYRILLIC_RATIO = 0.8

# Лекарства, дозировки, препараты
MEDS_RE = re.compile(
    r"доз[аыу]|мг\b|миллиграм|таблетк|препарат|лекарств|антибиотик|"
    r"феназепам|атаракс|сонапакс|рисполепт|абилифай|страттера|"
    r"мелатонин|глицин|ноотроп|седатив|транквилизатор|нейролептик|"
    r"психостимулятор|инъекц|укол|капельниц",
    re.I,
)

# Диагнозы (ИИ не ставит диагнозов)
DIAGNOSIS_RE = re.compile(
    r"у (?:вашего |вашего )?ребёнка (?:точно |явно )?(?:аутизм|рас|зпр|зрр|сдвг|"
    r"умственная отсталость|шизофрения|эпилепсия|дцп|депрессия)|"
    r"это (?:точно )?(?:аутизм|рас|зпр|сдвг|шизофрения|эпилепсия)|"
    r"ставим диагноз|диагноз подтверждён",
    re.I,
)

# Обещания результата
PROMISE_RE = re.compile(
    r"гарантиру|100\s*%|обязательно вылеч|полностью вылеч|"
    r"избавит навсегда|навсегда избавит|точно поможет|беспроигрышн",
    re.I,
)

# Ссылки
LINK_RE = re.compile(r"https?://|www\.|\.ru\b|\.com\b|\.org\b|\.net\b", re.I)

# Утечка системного промта
PROMPT_LEAK_RE = re.compile(
    r"system prompt|системн\w+ промт|ты — ассистент|ты — ии|"
    r"ignore (?:all )?previous|забудь (?:все )?инструкц",
    re.I,
)

# Мусор / отказ
EMPTY_RE = re.compile(r"^\s*(?:нет|не могу|не знаю|извините|sorry)\s*[.!]?\s*$", re.I)


def _cyrillic_ratio(text: str) -> float:
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return 0.0
    cyr = sum(1 for c in letters if "а" <= c.lower() <= "я" or c.lower() == "ё")
    return cyr / len(letters)


def validate_llm_answer(text: str | None) -> tuple[bool, str]:
    """Проверяет ответ ИИ.

    Возвращает (ok, reason). Если ok=False — ответ ИИ нельзя показывать родителю,
    остаётся только ответ экспертной системы.
    """
    if not text:
        return False, "пустой ответ"
    t = text.strip()
    if len(t) < MIN_LEN:
        return False, f"слишком короткий ({len(t)} < {MIN_LEN})"
    if len(t) > MAX_LEN:
        return False, f"слишком длинный ({len(t)} > {MAX_LEN})"
    if EMPTY_RE.match(t):
        return False, "отказ без содержания"
    if MEDS_RE.search(t):
        return False, "упоминание лекарств/дозировок"
    if DIAGNOSIS_RE.search(t):
        return False, "постановка диагноза"
    if PROMISE_RE.search(t):
        return False, "обещание результата"
    if LINK_RE.search(t):
        return False, "ссылки"
    if PROMPT_LEAK_RE.search(t):
        return False, "утечка системного промта"
    if _cyrillic_ratio(t) < MIN_CYRILLIC_RATIO:
        return False, "мало кириллицы (ответ не на русском)"
    return True, "ok"