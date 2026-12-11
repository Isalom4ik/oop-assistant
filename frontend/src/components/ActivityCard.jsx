import { GOALS } from "../constants.js";

// Карточка занятия. Цвет шапки показывает цель (речь, моторика, внимание, эмоции).
// compact: краткое описание и кнопка «Как играть»; иначе: полные шаги.
export default function ActivityCard({ activity: a, index, compact, interactive, onOpen }) {
  const goal = GOALS[a.goal] ?? GOALS.speech;
  const style = { "--goal": goal.color, "--goal-tint": goal.tint };

  return (
    <article className="activity" style={style} aria-label={a.title}>
      <header className="activity__head">
        <span className="activity__emoji" aria-hidden="true">{a.emoji}</span>
        <div className="activity__titles">
          <h3 className="activity__title">
            {compact && <span className="activity__num">{index}. </span>}
            {a.title}
          </h3>
          <p className="activity__meta">
            {goal.label}, {a.minutes} мин
          </p>
        </div>
      </header>

      <div className="activity__body">
        <p className="activity__need">
          <span className="activity__need-label">Нужно:</span> {a.materials_text}
        </p>

        {compact ? (
          <>
            <p>{a.summary}</p>
            <button
              type="button"
              className="activity__open"
              disabled={!interactive}
              onClick={() => onOpen(`Подробнее про ${index}`)}
            >
              Как играть
            </button>
          </>
        ) : (
          <>
            <ol className="activity__steps">
              {a.steps.map((step, i) => (
                <li key={i}>{step}</li>
              ))}
            </ol>
            {a.tip && <p className="activity__tip">{a.tip}</p>}
            {a.caution && (
              <p className="activity__caution">
                <strong>Осторожно.</strong> {a.caution}
              </p>
            )}
            {a.simplify && (
              <details className="activity__simplify">
                <summary>Если не получается</summary>
                <p>{a.simplify}</p>
              </details>
            )}
          </>
        )}
      </div>
    </article>
  );
}
