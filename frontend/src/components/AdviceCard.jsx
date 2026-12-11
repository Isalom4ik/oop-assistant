import { useState } from "react";

/**
 * Карточка совета.
 * Рендерит текст ответа бота + раскрывающийся блок «Почему такой совет».
 * Когда бэкенд начнёт отдавать структурированный advice (Путь B), сюда добавятся
 * поля: title, why, do, dont, red_flags, specialist, fired.
 */
export default function AdviceCard({ text, activities, state, onOpenPecs }) {
  const [open, setOpen] = useState(false);
  const hasActivities = activities && activities.length > 0;

  return (
    <div className="advice">
      <div className="advice__head">
        <span className="advice__badge">Совет</span>
        {state?.goal && <span className="advice__tag">Цель: {goalLabel(state.goal)}</span>}
        {state?.age && <span className="advice__tag">{state.age} лет</span>}
        {state?.special && <span className="advice__tag">{specialLabel(state.special)}</span>}
      </div>

      <div className="advice__body">
        {text.split("\n\n").map((p, i) => (
          <p key={i}>{p}</p>
        ))}
      </div>

      {hasActivities && (
        <button type="button" className="advice__pecs" onClick={onOpenPecs}>
          Сделать карточки PECS к этой теме
        </button>
      )}

      <button
        type="button"
        className="advice__why"
        aria-expanded={open}
        onClick={() => setOpen((v) => !v)}
      >
        {open ? "Скрыть" : "Почему такой совет"} {open ? "▴" : "▾"}
      </button>

      {open && (
        <div className="advice__why-body">
          <p>
            Совет собран экспертной системой по правилам: цель занятия, возраст ребёнка
            и доступные материалы. ИИ только оформил текст, но не выбирал занятия.
          </p>
          {state && (
            <ul className="advice__rules">
              {state.goal && <li>цель: {goalLabel(state.goal)}</li>}
              {state.minutes && <li>время: {state.minutes} мин</li>}
              {state.special && <li>особенность: {specialLabel(state.special)}</li>}
              {state.materials?.length > 0 && (
                <li>материалы: {state.materials.join(", ")}</li>
              )}
              {state.age && <li>возраст: {state.age} лет</li>}
            </ul>
          )}
          <p className="advice__disclaimer">
            Я не ставлю диагнозов и не заменяю логопеда, дефектолога или психолога.
          </p>
        </div>
      )}
    </div>
  );
}

function goalLabel(g) {
  return {
    speech: "Речь",
    motor: "Мелкая моторика",
    attention: "Внимание",
    emotions: "Эмоции",
  }[g] || g;
}

function specialLabel(s) {
  return {
    ras: "РАС",
    speech: "Задержка речи",
    zpr: "ЗПР",
    motor: "Моторика",
    other: "Другое",
  }[s] || s;
}