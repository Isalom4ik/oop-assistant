import { useCallback, useEffect, useRef, useState } from "react";
import { sendChat } from "./api.js";
import ProfileStrip from "./components/ProfileStrip.jsx";
import Message from "./components/Message.jsx";
import Dock from "./components/Dock.jsx";
import PecsView from "./components/PecsView.jsx";

const STORAGE_KEY = "oop-assistant-chat-v1";
const THEME_STORAGE_KEY = "oop-assistant-theme-v1";
const TAB_STORAGE_KEY = "oop-assistant-tab-v1";

// Безопасный список кнопок для первого шага (если бэкенд не успел отдать)
const DEFAULT_AGE_QUICK = ["2–3 года", "4–5 лет", "6–7 лет", "8–10 лет", "11–14 лет", "15–18 лет"];

function loadThemePreference() {
  try {
    const theme = localStorage.getItem(THEME_STORAGE_KEY);
    return theme === "light" || theme === "dark" ? theme : null;
  } catch { return null; }
}

function loadTab() {
  try {
    const t = sessionStorage.getItem(TAB_STORAGE_KEY);
    return t === "pecs" ? "pecs" : "assistant";
  } catch { return "assistant"; }
}

function load() {
  try {
    const raw = sessionStorage.getItem(STORAGE_KEY);
    if (!raw) return null;
    const data = JSON.parse(raw);
    if (Array.isArray(data.messages) && data.messages.length) return data;
  } catch {}
  return null;
}

function save(data) {
  try {
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify(data));
  } catch {}
}

let nextId = 1;
const mk = (fields) => ({ id: nextId++, ...fields });

export default function App() {
  const saved = useRef(load()).current;
  const [tab, setTab] = useState(loadTab);
  const [themePreference, setThemePreference] = useState(loadThemePreference);
  const [theme, setTheme] = useState(
    () => document.documentElement.dataset.theme || (window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light")
  );
  const [messages, setMessages] = useState(() => {
    const m = saved?.messages ?? [];
    nextId = m.reduce((max, x) => Math.max(max, x.id), 0) + 1;
    return m;
  });
  const [state, setState] = useState(saved?.state ?? null);
  const [quick, setQuick] = useState(saved?.quick ?? DEFAULT_AGE_QUICK);
  const [loading, setLoading] = useState(false);
  const [pecsSeed, setPecsSeed] = useState(null);
  const lastRequest = useRef(null);
  const lastMsgRef = useRef(null);
  const started = useRef(false);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
  }, [theme]);

  useEffect(() => {
    try { sessionStorage.setItem(TAB_STORAGE_KEY, tab); } catch {}
  }, [tab]);

  useEffect(() => {
    if (themePreference) return;
    const media = window.matchMedia("(prefers-color-scheme: dark)");
    const updateTheme = (event) => setTheme(event.matches ? "dark" : "light");
    updateTheme(media);
    media.addEventListener("change", updateTheme);
    return () => media.removeEventListener("change", updateTheme);
  }, [themePreference]);

  function toggleTheme() {
    const nextTheme = theme === "dark" ? "light" : "dark";
    setTheme(nextTheme);
    setThemePreference(nextTheme);
    try { localStorage.setItem(THEME_STORAGE_KEY, nextTheme); } catch {}
  }

  const request = useCallback(async (message, st) => {
    lastRequest.current = { message, st };
    setLoading(true);
    try {
      const data = await sendChat(message, st);
      setState(data.state);
      setQuick(data.quick_replies ?? []);
      setMessages((m) => [
        ...m.filter((x) => x.role !== "error"),
        mk({ role: "bot", text: data.reply, activities: data.activities, view: data.view }),
      ]);
    } catch (err) {
      setQuick([]);
      setMessages((m) => [...m.filter((x) => x.role !== "error"), mk({ role: "error", text: err.message })]);
    } finally {
      setLoading(false);
    }
  }, []);

  const send = useCallback(
    (text) => {
      if (loading) return;
      setMessages((m) => [...m, mk({ role: "user", text })]);
      setQuick([]);
      request(text, state);
    },
    [loading, request, state]
  );

  useEffect(() => {
    if (started.current || messages.length) return;
    started.current = true;
    request("", null);
  }, [messages.length, request]);

  useEffect(() => {
    if (messages.length) save({ messages, state, quick });
  }, [messages, state, quick]);

  useEffect(() => {
    const el = lastMsgRef.current;
    if (!el) return;
    const reduce = window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
    el.scrollIntoView({ block: "start", behavior: reduce ? "auto" : "smooth" });
  }, [messages.length, loading]);

  function restart() {
    try { sessionStorage.removeItem(STORAGE_KEY); } catch {}
    setMessages([]);
    setState(null);
    setQuick(DEFAULT_AGE_QUICK); // Сбрасываем на полный список
    started.current = true;
    request("", null);
  }

  function retry() {
    const last = lastRequest.current ?? {
      message: [...messages].reverse().find((message) => message.role === "user")?.text ?? "",
      st: state,
    };
    request(last.message, last.st);
  }

  function openPecsFromAdvice() {
    setPecsSeed({ goal: state?.goal ?? null, special: state?.special ?? null, age: state?.age ?? null });
    setTab("pecs");
  }

  const lastIndex = messages.length - 1;

  return (
    <div className="app">
      <header className="top">
        <div>
          <h1 className="top__title">Домашний помощник</h1>
          <p className="top__sub">Идеи занятий дома для детей с ООП</p>
        </div>
        <div className="top__actions">
          <button type="button" className="top__theme" onClick={toggleTheme}>
            {theme === "dark" ? "Светлая тема" : "Тёмная тема"}
          </button>
          <button type="button" className="top__restart" onClick={restart} disabled={loading}>
            Начать заново
          </button>
        </div>
      </header>

      <nav className="tabs" role="tablist">
        <button type="button" className={`tabs__btn ${tab === "assistant" ? "is-active" : ""}`} onClick={() => setTab("assistant")}>
          Помощник
        </button>
        <button type="button" className={`tabs__btn ${tab === "pecs" ? "is-active" : ""}`} onClick={() => setTab("pecs")}>
          Карточки PECS
        </button>
      </nav>

      {tab === "assistant" ? (
        <>
          <ProfileStrip state={state} />
          <main className="log" aria-live="polite" aria-busy={loading}>
            {messages.map((m, i) => (
              <Message
                key={m.id}
                msg={m}
                ref={i === lastIndex && !loading ? lastMsgRef : null}
                interactive={i === lastIndex && !loading}
                onAsk={send}
                onRetry={retry}
                state={state}
                onOpenPecs={openPecsFromAdvice}
              />
            ))}
            {loading && (
              <div className="msg msg--bot" ref={lastMsgRef}>
                <div className="bubble bubble--bot typing" role="status" aria-label="Бот печатает">
                  <span /><span /><span />
                </div>
              </div>
            )}
          </main>
          <Dock quick={quick} disabled={loading} onSend={send} />
          <p className="note">Я не ставлю диагнозов и не заменяю логопеда, дефектолога или психолога.</p>
        </>
      ) : (
        <PecsView seed={pecsSeed} />
      )}
    </div>
  );
}