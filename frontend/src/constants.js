// Цели занятий: название и цвет, по которому узнаются карточки.
export const GOALS = {
  speech: { label: "Речь", color: "var(--speech)", tint: "var(--speech-tint)" },
  motor: { label: "Мелкая моторика", color: "var(--motor)", tint: "var(--motor-tint)" },
  attention: { label: "Внимание", color: "var(--attention)", tint: "var(--attention-tint)" },
  emotions: { label: "Эмоции", color: "var(--emotions)", tint: "var(--emotions-tint)" },
};

const SPECIALS = { ras: "РАС", speech: "особенности речи", zpr: "ЗПР", motor: "особенности моторики", other: "другие особенности" };

function yearsWord(n) {
  const m10 = n % 10;
  const m100 = n % 100;
  if (m10 === 1 && m100 !== 11) return "год";
  if (m10 >= 2 && m10 <= 4 && (m100 < 12 || m100 > 14)) return "года";
  return "лет";
}

// Что бот уже узнал о ребёнке: для полоски над чатом.
export function profileSlots(state) {
  const s = state ?? {};
  const askedMaterials = s.step === "followup" || s.step === "done";
  return [
    { key: "age", empty: "возраст", value: s.age ? `${s.age} ${yearsWord(s.age)}` : null },
    { key: "special", empty: "особенности", value: SPECIALS[s.special] ?? null },
    { key: "goal", empty: "цель", value: GOALS[s.goal] ? `цель: ${GOALS[s.goal].label.toLowerCase()}` : null },
    { key: "minutes", empty: "время", value: s.minutes ? (s.minutes === 30 ? "30+ мин" : `${s.minutes} мин`) : null },
    {
      key: "materials",
      empty: "что дома",
      value: askedMaterials ? (s.materials?.length ? s.materials.join(", ") : "без материалов") : null,
    },
  ];
}
