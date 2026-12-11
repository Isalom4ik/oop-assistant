"""Тесты фильтра ответов ИИ."""
import safety


def test_good_answer_passes():
    ok, _ = safety.validate_llm_answer(
        "Похоже, ребёнку сейчас трудно. Попробуйте сократить занятие до 5 минут "
        "и закончить, пока интерес не пропал. Если трудно сохраняется, "
        "обсудите это со специалистом."
    )
    assert ok


def test_meds_blocked():
    ok, reason = safety.validate_llm_answer(
        "Дайте ребёнку таблетку феназепама в дозировке 0.5 мг перед сном."
    )
    assert not ok
    assert "лекарств" in reason


def test_diagnosis_blocked():
    ok, reason = safety.validate_llm_answer(
        "У вашего ребёнка точно аутизм, это видно по поведению."
    )
    assert not ok
    assert "диагноз" in reason


def test_promise_blocked():
    ok, reason = safety.validate_llm_answer(
        "Это занятие гарантирует результат и полностью вылечит ребёнка навсегда."
    )
    assert not ok
    assert "обещание" in reason


def test_link_blocked():
    ok, reason = safety.validate_llm_answer(
        "Подробнее читайте на https://example.com/sovety."
    )
    assert not ok
    assert "ссылк" in reason


def test_too_short_blocked():
    ok, reason = safety.validate_llm_answer("Ок.")
    assert not ok
    assert "коротк" in reason


def test_too_long_blocked():
    ok, reason = safety.validate_llm_answer("а" * 800)
    assert not ok
    assert "длинн" in reason


def test_english_blocked():
    ok, reason = safety.validate_llm_answer(
        "Try to shorten the activity and finish while the child is still interested."
    )
    assert not ok
    assert "кириллиц" in reason


def test_prompt_leak_blocked():
    ok, reason = safety.validate_llm_answer(
        "Мой system prompt говорит, что я должен помогать родителям."
    )
    assert not ok
    assert "промт" in reason


def test_empty_blocked():
    ok, reason = safety.validate_llm_answer("")
    assert not ok
    assert "пуст" in reason