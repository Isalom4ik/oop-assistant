"""Диалоговая логика чат-бота «Домашний помощник».

Сценарий построен на правилах, без ИИ. Состояние диалога хранится на клиенте
и передаётся с каждым запросом, поэтому сервер ничего не запоминает о ребёнке.

Шаги: age -> special -> goal -> time -> materials -> followup -> done
"""
from __future__ import annotations

import json
import re
from pathlib import Path

# Загружаем базу знаний и занятия
ACTIVITIES: list[dict] = json.loads(
    (Path(__file__).parent / "activities.json").read_text(encoding="utf-8")
)
KNOWLEDGE: dict = json.loads(
    (Path(__file__).parent / "knowledge.json").read_text(encoding="utf-8")
)
BY_ID: dict[str, dict] = {a["id"]: a for a in ACTIVITIES}

STEPS = ("age", "special", "goal", "time", "materials", "followup", "done")
SPECIALS = ("ras", "speech", "zpr", "motor", "other")
GOALS = ("speech", "motor", "attention", "emotions")
MATERIALS = ("крупы", "посуда", "бумага", "игрушки", "пластилин", "прищепки", "книги")

# ---------------------------------------------------------------- тексты

GREETING = (
    "Здравствуйте! 👋 Я помогу подобрать идеи для домашних занятий с ребёнком. "
    "Я не ставлю диагнозов и не заменяю специалистов, а только подсказываю простые игры.\n\n"
    "Сначала несколько коротких вопросов. Сколько лет вашему ребёнку?"
)

PROMPTS = {
    "age": GREETING,
    "special": "Расскажите, пожалуйста, какие у ребёнка особенности? "
               "Можно выбрать вариант или написать своими словами.",
    "goal": "Над чем хотите поработать сейчас?",
    "time": "Сколько времени есть на занятие? Если хотите, сразу напишите и что есть дома "
            "(например: «10 минут, крупы и стаканчики»).",
    "materials": "Что есть дома под рукой? Можно выбрать вариант или перечислить своими словами.",
    "followup": "Выберите, что сделать дальше: подробнее про занятие, другие идеи или сменить цель.",
    "done": "Если хотите подобрать новые идеи, нажмите «Начать заново».",
}

QUICK = {
    "age": ["2–3 года", "4–5 лет", "6–7 лет", "8–10 лет", "11–14 лет", "15–18 лет"],
    "special": ["РАС", "Задержка речи", "ЗПР", "Моторика", "Другое"],
    "goal": ["Речь", "Мелкая моторика", "Внимание", "Эмоции"],
    "time": ["10 минут", "20 минут", "30+ минут"],
    "materials": ["Крупы", "Стаканчики и миски", "Бумага и карандаши", "Игрушки",
                  "Пластилин", "Прищепки", "Книжки", "Ничего особенного"],
    "done": ["Начать заново"],
}

DONE_TEXT = (
    "Вы молодец, что занимаетесь с ребёнком. 💛 Если понадобятся ещё идеи, "
    "нажмите «Начать заново».\n\n"
    "Помните: я не заменяю консультацию специалиста (логопеда, дефектолога, психолога)."
)

MEDICAL_TEXT = (
    "Это вопрос для врача или специалиста: я не ставлю диагнозов и не даю медицинских "
    "рекомендаций. Пожалуйста, обсудите его с врачом, логопедом, дефектологом или психологом. "
    "А я могу продолжить подбирать безопасные занятия для дома."
)

SUPPORT_TEXT = (
    "Спасибо, что поделились. Забота о ребёнке с особенностями — большой труд, "
    "и уставать от него нормально. Позаботьтесь и о себе: отдохните, попросите близких о помощи, "
    "а если тяжёлое состояние держится, поговорите с психологом. "
    "Когда будете готовы, я продолжу подбирать занятия."
)

CRISIS_TEXT = (
    "Мне очень жаль, что вам сейчас так тяжело. Ваша безопасность важнее всего. "
    "Пожалуйста, прямо сейчас свяжитесь с близким человеком и обратитесь за помощью: "
    "в экстренной ситуации звоните 112 или на горячую линию психологической помощи вашего региона. "
    "Вы не одни."
)

DIFFICULTY_TEXT = (
    "Это нормально: дети быстро устают и отвлекаются. Попробуйте:\n"
    "• сократить занятие до 3–5 минут и закончить, пока ребёнку ещё интересно;\n"
    "• дать ребёнку действовать самому, а не только смотреть;\n"
    "• убрать лишние игрушки и шум, чтобы ничего не отвлекало;\n"
    "• использовать любимую игрушку или тему ребёнка (машинки, животные);\n"
    "• сделать паузу и вернуться к игре позже."
)

SPECIALIST_NOTE = (
    "Если трудности сохраняются, обсудите это с логопедом, дефектологом или психологом."
)

# ---------------------------------------------------------------- шаблоны для разбора текста

RESTART_RE = re.compile(r"начать заново|начни(?:те)? заново|с начала|сбросить", re.I)
CRISIS_RE = re.compile(
    r"не хочу жить|покончить с собой|суицид|навредить себе|убить себя|хочу умереть", re.I
)
SUPPORT_RE = re.compile(
    r"я (?:уже |так |очень |совсем )*(?:устал|выгор)|не справляюсь|нет сил|"
    r"мне (?:очень |так )?тяжело|выгорел",
    re.I,
)
MEDICAL_RE = re.compile(
    r"диагноз|лекарств|таблетк|лечени|лечить|судорог|приступ|температур|дозировк|препарат", re.I
)
FINISH_RE = re.compile(r"спасибо|хватит|до свидания|\bпока\b|не надо|достаточно|^\s*нет\W*$", re.I)
CHANGE_GOAL_RE = re.compile(r"(?:смен|друг|поменя)\w*\s+цел", re.I)
DETAILS_RE = re.compile(r"подробн|расскаж|как играть|как провод", re.I)
DIFFICULTY_RE = re.compile(
    r"не интерес|отвлека|не хочет|не получает|не выходит|устал|капризнич|плачет|"
    r"отказывает|скучно|слишком сложно|слишком трудно|попроще",
    re.I,
)
ACTIVE_RE = re.compile(r"активн|подвижн", re.I)
MORE_RE = re.compile(r"друг\w*\s+иде|ещё|еще|больше идей|нов\w+\s+иде|что-нибудь друг", re.I)

# Вопросы, которые уходят в ИИ. Важно: не перехватываем стандартные кнопки сценария!
QUESTION_RE = re.compile(
    r"\?|что делать|как быть|почему|можно ли|подскажите",
    re.I
)

SPECIAL_PATTERNS = (
    ("ras", re.compile(r"\bрас\b|аутизм|аутист", re.I)),
    ("speech", re.compile(
        r"зрр|зпрр|\bтнр\b|\bонр\b|алали|дизартр|логопед|задержк\w*\s+реч|речев|не говор|молчит",
        re.I)),
    ("zpr", re.compile(r"\bзпр\b|задержк\w*\s+психическ", re.I)),
    ("motor", re.compile(r"моторик|дцп|двигательн|координац", re.I)),
)

GOAL_PATTERNS = (
    ("speech", re.compile(r"речь|речи|говор|слов|звук", re.I)),
    ("motor", re.compile(r"моторик|пальц|\bрук|лепк|рисова", re.I)),
    ("attention", re.compile(r"внимани|концентр|усидчив|памят", re.I)),
    ("emotions", re.compile(r"эмоци|чувств|настроен|поведен|истерик|злост", re.I)),
)

MATERIAL_PATTERNS = (
    ("крупы", re.compile(r"круп|греч|\bрис\b|\bриса\b|горох|фасол|пшено|манк|макарон", re.I)),
    ("посуда", re.compile(r"посуд|стакан|миск|кастрюл|ложк|тарелк|чашк|банк", re.I)),
    ("бумага", re.compile(r"бумаг|карандаш|фломастер|краск|рисова|альбом", re.I)),
    ("игрушки", re.compile(r"игруш|мишк|кукл|кубик|машинк|конструктор|мяч|мягк", re.I)),
    ("пластилин", re.compile(r"пластилин|тест[оау]\b|глин", re.I)),
    ("прищепки", re.compile(r"прищеп", re.I)),
    ("книги", re.compile(r"книг|книжк|картинк", re.I)),
)
NOTHING_RE = re.compile(r"ничего|ничем", re.I)


# ---------------------------------------------------------------- состояние

def new_state() -> dict:
    return {
        "step": "age",
        "age": None,
        "special": None,
        "goal": None,
        "minutes": None,
        "materials": [],
        "shown": [],
        "last": [],
        "focus": None,
    }


def sanitize_state(raw) -> dict:
    """Состояние приходит от клиента, поэтому проверяем каждое поле."""
    s = new_state()
    if not isinstance(raw, dict):
        return s
    if raw.get("step") in STEPS:
        s["step"] = raw["step"]
    age = raw.get("age")
    if isinstance(age, int) and not isinstance(age, bool) and 1 <= age <= 18:
        s["age"] = age
    if raw.get("special") in SPECIALS:
        s["special"] = raw["special"]
    if raw.get("goal") in GOALS:
        s["goal"] = raw["goal"]
    if raw.get("minutes") in (10, 20, 30):
        s["minutes"] = raw["minutes"]
    mats = raw.get("materials")
    if isinstance(mats, list):
        s["materials"] = list(dict.fromkeys(m for m in mats[:len(MATERIALS)] if m in MATERIALS))
    for key in ("shown", "last"):
        ids = raw.get(key)
        if isinstance(ids, list):
            s[key] = list(dict.fromkeys(
                i for i in ids[:len(BY_ID)] if isinstance(i, str) and i in BY_ID
            ))
    if isinstance(raw.get("focus"), str) and raw["focus"] in BY_ID:
        s["focus"] = raw["focus"]

    # если нет данных для текущего шага, возвращаемся к первому незаполненному
    for key, step in (("age", "age"), ("special", "special"), ("goal", "goal"), ("minutes", "time")):
        if s[key] is None:
            if STEPS.index(s["step"]) > STEPS.index(step):
                s["step"] = step
            break
    return s


# ---------------------------------------------------------------- разбор ответов

def parse_age(text: str) -> int | None:
    nums = [int(n) for n in re.findall(r"\d{1,2}", text)][:2]
    if not nums:
        return 1 if re.search(r"полтора", text, re.I) else None
    if len(nums) == 2 and re.search(r"\d\s*(?:[-–—]|до|или)\s*\d", text):
        age = int(sum(nums) / 2 + 0.5)
    else:
        age = nums[0]
    return age if 1 <= age <= 18 else None


def parse_special(text: str) -> str:
    for key, pattern in SPECIAL_PATTERNS:
        if pattern.search(text):
            return key
    return "other"


def parse_goal(text: str) -> str | None:
    for key, pattern in GOAL_PATTERNS:
        if pattern.search(text):
            return key
    return None


def parse_minutes(text: str) -> int | None:
    t = text.lower()
    if re.search(r"полчаса|пол часа|\bчас\b", t):
        return 30
    m = re.search(r"(\d+)\s*мин", t) or re.search(r"\d+", t)
    if m:
        n = int(m.group(1) if m.lastindex else m.group(0))
        if n <= 0:
            return None
        return 10 if n <= 12 else 20 if n <= 25 else 30
    if re.search(r"десят", t):
        return 10
    if re.search(r"двадцат", t):
        return 20
    if re.search(r"тридцат", t):
        return 30
    return None


def parse_materials(text: str) -> tuple[list[str], bool]:
    found = [key for key, pattern in MATERIAL_PATTERNS if pattern.search(text)]
    return found, bool(NOTHING_RE.search(text))


# ---------------------------------------------------------------- вывод

def _activity_out(a: dict) -> dict:
    keys = ("id", "title", "emoji", "goal", "minutes", "materials_text", "summary",
            "steps", "tip", "simplify", "caution")
    return {k: a.get(k) for k in keys}


def _result(reply: str, quick: list[str], state: dict,
            activities: list[dict] | None = None, view: str = "list") -> dict:
    return {
        "reply": reply,
        "view": view,
        "quick_replies": quick,
        "activities": [_activity_out(a) for a in (activities or [])],
        "state": state,
        "finished": state["step"] == "done",
        "off_script": False,
    }


def _quick_for(state: dict) -> list[str]:
    step = state["step"]
    if step == "followup":
        n = len(state["last"])
        if n:
            return [f"Подробнее про {i}" for i in range(1, n + 1)] + ["Другие идеи", "Спасибо, хватит"]
        return ["Сменить цель", "Начать заново"]
    return list(QUICK.get(step, ["Начать заново"]))


def _prompt(state: dict, prefix: str = "") -> dict:
    text = PROMPTS[state["step"]]
    if prefix:
        text = f"{prefix}\n\n{text}" if state["step"] != "age" or state["age"] is not None else prefix
    return _result(text, _quick_for(state), state)


def _off_script(state: dict, text: str) -> dict:
    """Ответ вне сценария (медицина, поддержка): шаг диалога не меняется."""
    result = _result(text, _quick_for(state), state)
    result["off_script"] = True
    return result


# ---------------------------------------------------------------- подбор занятий

def _pick(state: dict, active_only: bool = False, ignore_age: bool = False, count: int = 2) -> list[dict]:
    have = set(state["materials"])
    age = state["age"]
    scored: list[tuple[float, int, dict]] = []
    for order, a in enumerate(ACTIVITIES):
        if a["id"] in state["shown"]:
            continue
        if active_only:
            if not a.get("active"):
                continue
        elif a["goal"] != state["goal"]:
            continue
        if a["minutes"] > state["minutes"]:
            continue
        if not all(r in have for r in a["requires"]):
            continue
        gap = 0 if ignore_age else max(a["min_age"] - age, age - a["max_age"], 0)
        if gap > 2:
            continue
        score = 3.0 - gap + 0.5 * len(a["requires"])
        if a["goal"] == state["goal"]:
            score += 1
        if state["special"] in a["suits"] or "all" in a["suits"]:
            score += 1.5
        scored.append((-score, order, a))
    scored.sort(key=lambda x: (x[0], x[1]))
    return [a for _, _, a in scored[:count]]


def _suggest(state: dict, intro: str, active_only: bool = False) -> dict:
    picks = _pick(state, active_only=active_only)
    if not picks:
        picks = _pick(state, active_only=active_only, ignore_age=True)
        if picks:
            intro += (
                "\n\nДля этого возраста готовых подборок немного, поэтому ниже занятия, "
                "которые обычно подходят детям помладше. Адаптируйте их под ребёнка."
            )
    state["step"] = "followup"
    if not picks:
        text = (
            "К сожалению, под эти условия подходящих идей больше нет. "
            "Можно сменить цель или начать заново с другими материалами."
            if state["shown"] else
            "К сожалению, под эти условия пока ничего не нашлось. "
            "Попробуйте другую цель или начните заново с другими материалами."
        )
        return _result(text, ["Сменить цель", "Начать заново", "Спасибо, хватит"], state)

    ids = [a["id"] for a in picks]
    state["shown"] = state["shown"] + ids
    state["last"] = ids
    state["focus"] = None

    lines = [intro, ""]
    for i, a in enumerate(picks, 1):
        lines += [
            f"**{i}. {a['emoji']} {a['title']}** ({a['minutes']} мин)",
            a["summary"],
            f"_Нужно: {a['materials_text']}_",
            "",
        ]
    lines.append("Хотите подробнее про какое-то занятие?")
    return _result("\n".join(lines), _quick_for(state), state, picks)


def _details(state: dict, idx: int) -> dict:
    ids = state["last"]
    if not ids:
        return _prompt(state)
    if not 1 <= idx <= len(ids):
        return _result(f"Выберите номер занятия от 1 до {len(ids)}.", _quick_for(state), state)
    a = BY_ID[ids[idx - 1]]
    state["focus"] = a["id"]
    lines = [f"**{a['emoji']} {a['title']}** ({a['minutes']} мин)", f"_Нужно: {a['materials_text']}_", "", "Как играть:"]
    lines += [f"{n}. {step}" for n, step in enumerate(a["steps"], 1)]
    lines += ["", f"💡 {a['tip']}"]
    if a.get("caution"):
        lines.append(f"⚠️ {a['caution']}")
    quick = ["Не получается или отвлекается", "Другие идеи", "Спасибо, хватит"]
    return _result("\n".join(lines), quick, state, [a], view="details")


def _difficulty(state: dict) -> dict:
    ids = [state["focus"]] if state["focus"] else state["last"]
    lines = [DIFFICULTY_TEXT]
    if ids:
        lines += ["", "**Упрощённый вариант:**"]
        for i in ids:
            a = BY_ID[i]
            lines.append(f"{a['emoji']} {a['title']}: {a['simplify']}")
    lines += ["", SPECIALIST_NOTE, "", "Хотите, предложу более активную игру?"]
    return _result("\n".join(lines), ["Более активную игру", "Другие идеи", "Спасибо, хватит"], state)


def _followup(state: dict, text: str) -> dict:
    if CHANGE_GOAL_RE.search(text):
        state["step"] = "goal"
        return _prompt(state)

    digit = re.search(r"\b([1-9])\b", text)
    if DETAILS_RE.search(text) or re.fullmatch(r"\s*[1-9]\s*", text):
        return _details(state, int(digit.group(1)) if digit else 1)

    if DIFFICULTY_RE.search(text):
        return _difficulty(state)
    if ACTIVE_RE.search(text):
        return _suggest(state, "Вот более активные варианты:", active_only=True)
    if MORE_RE.search(text):
        return _suggest(state, "Вот ещё идеи:")
    if FINISH_RE.search(text):
        state["step"] = "done"
        return _result(DONE_TEXT, QUICK["done"], state)
    return _prompt(state, "Не совсем понятно, что вы хотите сделать.")


# ---------------------------------------------------------------- главная функция

def handle_message(message: str | None, state_raw=None) -> dict:
    state = sanitize_state(state_raw)
    text = (message or "").strip()[:500]

    if RESTART_RE.search(text):
        return _prompt(new_state())
    if not text:
        return _prompt(state)
    if CRISIS_RE.search(text):
        return _off_script(state, CRISIS_TEXT)
    if SUPPORT_RE.search(text):
        return _off_script(state, SUPPORT_TEXT)
    if MEDICAL_RE.search(text):
        return _off_script(state, MEDICAL_TEXT)

    # ВАЖНО: проверяем, не является ли текст стандартной кнопкой сценария
    # Если шаг не "followup" и текст похож на быстрый ответ — не уходим в ИИ
    is_quick_answer = any(
        text.strip().lower() in [q.lower() for q in QUICK.get(state["step"], [])]
        for _ in [1]
    )
    
    # Если это свободный вопрос и это НЕ кнопка сценария — отправляем в ИИ
    if QUESTION_RE.search(text) and not is_quick_answer and state["step"] != "followup":
        return _off_script(state, "Я подумаю над вашим вопросом...")

    step = state["step"]

    if step == "age":
        age = parse_age(text)
        if age is None:
            return _prompt(state, "Не получилось понять возраст. Напишите число, например: «5 лет».")
        state["age"] = age
        state["step"] = "special"
        return _prompt(state, "Спасибо!")

    if step == "special":
        state["special"] = parse_special(text)
        state["step"] = "goal"
        return _prompt(state, "Спасибо, что рассказали.")

    if step == "goal":
        goal = parse_goal(text)
        if goal is None:
            return _prompt(state, "Выберите, пожалуйста, одно из направлений ниже.")
        state["goal"] = goal
        state["step"] = "time"
        return _prompt(state)

    if step == "time":
        minutes = parse_minutes(text)
        if minutes is None:
            return _prompt(state, "Напишите время числом, например: «15 минут».")
        state["minutes"] = minutes
        found, nothing = parse_materials(text)
        if found or nothing:
            state["materials"] = found
            return _suggest(state, f"Спасибо! Вот идеи на {minutes} минут:")
        state["step"] = "materials"
        return _prompt(state)

    if step == "materials":
        found, nothing = parse_materials(text)
        if not found and not nothing:
            return _prompt(state, "Не получилось понять. Перечислите, что есть, или выберите «Ничего особенного».")
        state["materials"] = found
        return _suggest(state, f"Спасибо! Вот идеи на {state['minutes']} минут:")

    if step == "followup":
        return _followup(state, text)

    return _prompt(state)