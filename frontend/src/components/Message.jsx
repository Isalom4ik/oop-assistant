import { forwardRef } from "react";
import RichText, { paragraphs } from "./RichText.jsx";
import ActivityCard from "./ActivityCard.jsx";
import AdviceCard from "./AdviceCard.jsx";

const CARD_PARA = /^\*\*\d+\./;

const Message = forwardRef(function Message(
  { msg, interactive, onAsk, onRetry, state, onOpenPecs },
  ref
) {
  if (msg.role === "user") {
    return (
      <div className="msg msg--user" ref={ref}>
        <div className="bubble bubble--user">{msg.text}</div>
      </div>
    );
  }

  if (msg.role === "error") {
    return (
      <div className="msg msg--bot" ref={ref}>
        <div className="bubble bubble--error" role="alert">
          <p>{msg.text}</p>
          {interactive && (
            <button type="button" className="btn-retry" onClick={onRetry}>
              Повторить
            </button>
          )}
        </div>
      </div>
    );
  }

  const paras = paragraphs(msg.text);
  const hasCards = msg.activities?.length > 0;
  const details = hasCards && msg.view === "details";

  let before = paras;
  let after = [];
  if (hasCards && !details) {
    const first = paras.findIndex((p) => CARD_PARA.test(p));
    const last = paras.length - 1 - [...paras].reverse().findIndex((p) => CARD_PARA.test(p));
    if (first !== -1) {
      before = paras.slice(0, first);
      after = paras.slice(last + 1);
    }
  }
  if (details) before = [];

  return (
    <div className="msg msg--bot" ref={ref}>
      {before.length > 0 && (
        <AdviceCard
          text={before.join("\n\n")}
          activities={msg.activities}
          state={state}
          onOpenPecs={onOpenPecs}
        />
      )}
      {hasCards && (
        <div className="activities">
          {msg.activities.map((a, i) => (
            <ActivityCard
              key={a.id}
              activity={a}
              index={i + 1}
              compact={!details}
              interactive={interactive}
              onOpen={onAsk}
            />
          ))}
        </div>
      )}
      {after.length > 0 && (
        <div className="bubble bubble--bot">
          <RichText paras={after} />
        </div>
      )}
    </div>
  );
});

export default Message;