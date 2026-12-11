import { profileSlots } from "../constants.js";

// Полоска «что бот уже знает». Пустые ячейки показывают, о чём ещё спросят.
export default function ProfileStrip({ state }) {
  const slots = profileSlots(state);
  return (
    <ul className="strip" aria-label="Что мы уже знаем о ребёнке">
      {slots.map((s) => (
        <li key={s.key} className={s.value ? "chip chip--known" : "chip chip--empty"}>
          {s.value ?? s.empty}
        </li>
      ))}
    </ul>
  );
}
