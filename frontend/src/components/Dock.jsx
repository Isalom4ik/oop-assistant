import { useState } from "react";

export default function Dock({ quick, disabled, onSend }) {
  const [text, setText] = useState("");

  function submit(e) {
    e.preventDefault();
    const value = text.trim();
    if (!value || disabled) return;
    setText("");
    onSend(value);
  }

  return (
    <div className="dock">
      {quick.length > 0 && (
        <div className="quick" role="group" aria-label="Варианты ответа">
          {quick.map((q) => (
            <button 
              key={q} 
              type="button" 
              className="quick__btn" 
              disabled={disabled} 
              onClick={() => onSend(q)}
            >
              {q}
            </button>
          ))}
        </div>
      )}
      <form className="composer" onSubmit={submit}>
        <input
          className="composer__input"
          value={text}
          maxLength={500}
          autoComplete="off"
          placeholder="Ваш ответ"
          onChange={(e) => setText(e.target.value)}
        />
        <button type="submit" className="composer__send" disabled={disabled || !text.trim()}>
          Отправить
        </button>
      </form>
    </div>
  );
}