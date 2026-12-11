import { useEffect, useState } from "react";

export default function PecsView({ seed }) {
  const [library, setLibrary] = useState(null);
  const [selected, setSelected] = useState([]);
  const [filter, setFilter] = useState("all");

  useEffect(() => {
    fetch("/api/pecs/library")
      .then((r) => r.json())
      .then(setLibrary)
      .catch(() => setLibrary(null));
  }, []);

  useEffect(() => {
    if (!seed) return;
    if (seed.goal === "speech") setFilter("actions");
    else if (seed.goal === "emotions") setFilter("feelings");
  }, [seed]);

  function toggleWord(word) {
    setSelected((prev) =>
      prev.some((w) => w.id === word.id)
        ? prev.filter((w) => w.id !== word.id)
        : [...prev, word]
    );
  }

  if (!library) {
    return (
      <section className="pecs">
        <p className="pecs__hint">Загрузка библиотеки…</p>
      </section>
    );
  }

  const cats = library.categories;
  const words =
    filter === "all"
      ? library.words
      : library.words.filter((w) => w.category === filter);

  return (
    <section className="pecs">
      <h2 className="pecs__title">Карточки PECS</h2>
      <p className="pecs__hint">
        Выберите слова, соберите лист и распечатайте на A4. Наклейте на картон
        и добавьте липучки.
      </p>

      <div className="pecs__filters">
        <button
          type="button"
          className={`pecs__filter ${filter === "all" ? "is-active" : ""}`}
          onClick={() => setFilter("all")}
        >
          Все
        </button>
        {Object.entries(cats).map(([key, cat]) => (
          <button
            key={key}
            type="button"
            className={`pecs__filter ${filter === key ? "is-active" : ""}`}
            onClick={() => setFilter(key)}
            style={{ "--cat-color": cat.color }}
          >
            {cat.title}
          </button>
        ))}
      </div>

      <div className="pecs__grid">
        {words.map((w) => (
          <button
            key={w.id}
            type="button"
            className={`pecs__cell ${selected.some((s) => s.id === w.id) ? "is-picked" : ""}`}
            onClick={() => toggleWord(w)}
            style={{ "--cat-color": cats[w.category].color }}
          >
            {w.image ? (
              <img src={w.image} alt={w.text} className="pecs__cell-img" />
            ) : (
              <span className="pecs__emoji">{w.emoji}</span>
            )}
            <span className="pecs__label">{w.text}</span>
          </button>
        ))}
      </div>

      {selected.length > 0 && (
        <>
          <h3 className="pecs__subtitle">Лист для печати ({selected.length})</h3>
          <div className="pecs__sheet">
            {selected.map((w) => (
              <div
                key={w.id}
                className="pecs-card"
                style={{ "--cat-color": cats[w.category].color }}
              >
                {w.image ? (
                  <img src={w.image} alt={w.text} className="pecs-card__img" />
                ) : (
                  <span className="pecs-card__pic">{w.emoji}</span>
                )}
                <span className="pecs-card__label">{w.text}</span>
              </div>
            ))}
          </div>
          <div className="pecs__actions">
            <button
              type="button"
              className="pecs__print"
              onClick={() => window.print()}
            >
              Распечатать
            </button>
            <button
              type="button"
              className="pecs__clear"
              onClick={() => setSelected([])}
            >
              Очистить
            </button>
          </div>
        </>
      )}
    </section>
  );
}