import React from "react";

// Мини-разметка из ответов бота: **жирный**, _курсив_, абзацы и списки с «• ».
// Разбираем в React-элементы, а не в HTML, поэтому вставить чужую разметку нельзя.

function inline(text, keyPrefix) {
  return text.split(/(\*\*[^*]+\*\*|_[^_]+_)/g).map((part, i) => {
    const key = `${keyPrefix}-${i}`;
    if (part.length > 4 && part.startsWith("**") && part.endsWith("**")) {
      return <strong key={key}>{part.slice(2, -2)}</strong>;
    }
    if (part.length > 2 && part.startsWith("_") && part.endsWith("_")) {
      return <em key={key}>{part.slice(1, -1)}</em>;
    }
    return part;
  });
}

export function paragraphs(text) {
  return String(text ?? "")
    .split(/\n{2,}/)
    .map((p) => p.trim())
    .filter(Boolean);
}

// Строки абзаца делим на блоки: подряд идущие «• …» становятся списком, остальное текстом.
function blocks(lines) {
  const out = [];
  for (const line of lines) {
    const isBullet = line.startsWith("• ");
    const last = out[out.length - 1];
    if (last && last.bullet === isBullet) last.lines.push(line);
    else out.push({ bullet: isBullet, lines: [line] });
  }
  return out;
}

export default function RichText({ paras }) {
  return paras.flatMap((p, i) =>
    blocks(p.split("\n")).map((b, k) => {
      const key = `${i}-${k}`;
      if (b.bullet) {
        return (
          <ul key={key}>
            {b.lines.map((l, j) => (
              <li key={j}>{inline(l.slice(2), `${key}-${j}`)}</li>
            ))}
          </ul>
        );
      }
      return (
        <p key={key}>
          {b.lines.map((l, j) => (
            <React.Fragment key={j}>
              {j > 0 && <br />}
              {inline(l, `${key}-${j}`)}
            </React.Fragment>
          ))}
        </p>
      );
    })
  );
}
