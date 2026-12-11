import logging

import pytest
from fastapi.testclient import TestClient

import dialog
from main import app

client = TestClient(app)


def chat(message, state=None):
    r = client.post("/chat", json={"message": message, "state": state})
    assert r.status_code == 200, r.text
    return r.json()


def run(*messages):
    state, out = None, None
    for m in messages:
        out = chat(m, state)
        state = out["state"]
    return out


PROTOTYPE = ("", "5 лет", "Задержка речи", "Речь", "10 минут, есть крупы и стаканчики")


def ids(out):
    return [a["id"] for a in out["activities"]]


# ---------------------------------------------------------------- сценарий из прототипа

def test_health():
    assert client.get("/health").json() == {"status": "ok"}

def test_chat_does_not_log_parent_message(caplog):
    private_message = "личные сведения ребёнка"
    with caplog.at_level(logging.INFO):
        response = client.post("/chat", json={"message": private_message, "state": None})
    assert response.status_code == 200
    assert private_message not in caplog.text


def test_greeting_starts_with_age_question():
    out = chat("")
    assert "лет" in out["reply"]
    assert out["state"]["step"] == "age"
    assert out["quick_replies"]


def test_full_prototype_dialog():
    out = run(*PROTOTYPE)
    assert out["state"]["step"] == "followup"
    assert len(out["activities"]) == 2
    assert "guess_cup" in ids(out)
    assert out["state"]["age"] == 5
    assert out["state"]["special"] == "speech"
    assert out["state"]["goal"] == "speech"
    assert out["state"]["minutes"] == 10
    assert set(out["state"]["materials"]) == {"крупы", "посуда"}
    assert "Подробнее про 1" in out["quick_replies"]


def test_separate_time_and_materials_steps():
    out = run("", "5", "РАС", "Эмоции", "20 минут")
    assert out["state"]["step"] == "materials"
    out = chat("Бумага и карандаши", out["state"])
    assert out["state"]["step"] == "followup"
    assert "mood_faces" in ids(out)


def test_details_has_steps():
    out = run(*PROTOTYPE, "Подробнее про 1")
    assert len(out["activities"]) == 1
    assert "Как играть" in out["reply"]
    assert len(out["activities"][0]["steps"]) >= 3


def test_details_bad_number():
    out = run(*PROTOTYPE, "Подробнее про 7")
    assert "от 1 до 2" in out["reply"]


def test_difficulty_gives_simplified_version():
    out = run(*PROTOTYPE, "Ему не интересно, отвлекается")
    assert "Упрощённый вариант" in out["reply"]
    assert "Более активную игру" in out["quick_replies"]


def test_active_game_offer():
    out = run(*PROTOTYPE, "Ему не интересно, отвлекается", "Более активную игру")
    assert out["activities"]
    assert all(
        dialog.BY_ID[i]["active"] for i in ids(out)
    )


def test_more_ideas_do_not_repeat():
    first = run(*PROTOTYPE)
    second = chat("Другие идеи", first["state"])
    assert second["activities"]
    assert not set(ids(first)) & set(ids(second))


def test_more_ideas_run_out_gracefully():
    out = run(*PROTOTYPE)
    for _ in range(10):
        out = chat("Другие идеи", out["state"])
    assert out["activities"] == []
    assert "Сменить цель" in out["quick_replies"]


def test_finish_and_restart():
    out = run(*PROTOTYPE, "Нет, спасибо")
    assert out["finished"] is True
    assert "специалиста" in out["reply"]
    out = chat("Начать заново", out["state"])
    assert out["state"]["step"] == "age"
    assert out["finished"] is False


def test_change_goal():
    out = run(*PROTOTYPE, "Сменить цель")
    assert out["state"]["step"] == "goal"
    out = chat("Внимание", out["state"])
    assert out["state"]["step"] == "time"


# ---------------------------------------------------------------- устойчивость

def test_invalid_age_keeps_step():
    out = run("", "много")
    assert out["state"]["step"] == "age"
    assert out["quick_replies"]


def test_age_range_is_averaged():
    assert dialog.parse_age("4–5 лет") == 5
    assert dialog.parse_age("2-3 года") == 3
    assert dialog.parse_age("5 лет 3 месяца") == 5
    assert dialog.parse_age("200") is None


def test_medical_question_is_redirected_and_does_not_advance():
    out = run("", "5 лет", "Какие таблетки ему давать?")
    assert "врач" in out["reply"].lower()
    assert out["state"]["step"] == "special"


def test_parent_support_message():
    out = run("", "Я так устала, не справляюсь")
    assert "позаботьтесь" in out["reply"].lower()
    assert out["state"]["step"] == "age"


def test_crisis_message_points_to_help():
    out = run("", "не хочу жить")
    assert "112" in out["reply"]


def test_tampered_state_is_sanitized():
    bad = {"step": "followup", "goal": "hack", "age": "x", "shown": ["nope"], "materials": ["nope"]}
    out = chat("5", bad)
    assert out["state"]["step"] == "special"
    assert out["state"]["age"] == 5
    assert out["state"]["goal"] is None

def test_tampered_state_lists_are_bounded_and_unique():
    repeated = ["guess_cup"] * (len(dialog.BY_ID) + 10)
    state = {"step": "followup", "age": 5, "special": "speech", "goal": "speech",
             "minutes": 10, "shown": repeated, "last": repeated}
    out = chat("Подробнее про 1", state)
    assert out["state"]["shown"] == ["guess_cup"]
    assert out["state"]["last"] == ["guess_cup"]


def test_long_message_is_truncated_not_crashing():
    out = chat("а" * 900)
    assert out["state"]["step"] == "age"


# ---------------------------------------------------------------- данные

@pytest.mark.parametrize("goal", dialog.GOALS)
@pytest.mark.parametrize("special", dialog.SPECIALS)
@pytest.mark.parametrize("age", [2, 5, 8, 12, 16])
def test_no_dead_ends_without_materials(goal, special, age):
    state = {"step": "materials", "age": age, "special": special, "goal": goal,
             "minutes": 10, "materials": [], "shown": [], "last": [], "focus": None}
    out = chat("Ничего особенного", state)
    assert out["activities"], f"нет идей: {goal}/{special}/{age}"


def test_activities_integrity():
    seen = set()
    for a in dialog.ACTIVITIES:
        assert a["id"] not in seen
        seen.add(a["id"])
        assert a["goal"] in dialog.GOALS
        assert a["minutes"] in (10, 20, 30)
        assert a["min_age"] <= a["max_age"]
        assert set(a["requires"]) <= set(dialog.MATERIALS)
        assert set(a["suits"]) <= set(dialog.SPECIALS) | {"all"}
        assert len(a["steps"]) >= 3
        assert a["summary"] and a["materials_text"] and a["simplify"]
    for goal in dialog.GOALS:
        assert sum(a["goal"] == goal for a in dialog.ACTIVITIES) >= 4


def test_activities_endpoint():
    r = client.get("/activities")
    assert r.status_code == 200
    assert len(r.json()) == len(dialog.ACTIVITIES)

def test_activities_pagination_is_bounded():
    assert client.get("/activities?page=0").status_code == 422
    assert client.get("/activities?limit=101").status_code == 422
    assert len(client.get("/activities?limit=2").json()) == 2


def test_view_and_goal_fields():
    out = run(*PROTOTYPE)
    assert out["view"] == "list"
    assert all(a["goal"] == "speech" for a in out["activities"])
    out = chat("Подробнее про 1", out["state"])
    assert out["view"] == "details"
