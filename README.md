# Домашний помощник

Чат-бот для родителей детей с ООП: подбирает идеи для домашних развивающих занятий.

- **Фронтенд:** React + Vite (`frontend/`)
- **Бэкенд:** Python + FastAPI (`backend/`)

```
Браузер (React, :5173) --/api/chat--> Vite proxy --> FastAPI (:8000) --> dialog.py + activities.json
```

## Запуск (нужны Python 3.10+ и Node.js 18+)

Откройте **два терминала**.

**Терминал 1: бэкенд**
```bash
cd backend
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

**Терминал 2: фронтенд**
```bash
cd frontend
npm install
npm run dev
```

Откройте http://localhost:5173. Если бэкенд не запущен, чат покажет понятную ошибку с кнопкой «Повторить».

## Как всё подключено

1. `frontend/src/api.js` отправляет `POST /api/chat` с `{message, state}`.
2. `frontend/vite.config.js` перенаправляет `/api/*` на `http://127.0.0.1:8000` (без `/api`), поэтому в разработке CORS не мешает.
3. Бэкенд возвращает `{reply, view, quick_replies, activities, state, finished}`.
   Фронт хранит `state` и возвращает его в следующем запросе.
4. Кнопки быстрых ответов отправляют свой текст как обычное сообщение.

## Структура фронтенда

| Файл | Что делает |
|---|---|
| `src/App.jsx` | состояние чата, запросы, повтор при ошибке, сохранение диалога на время вкладки |
| `src/api.js` | обращение к API |
| `src/constants.js` | цели занятий (цвета) и подписи полоски «что мы знаем» |
| `src/components/Message.jsx` | сообщение бота или родителя, раскладка «текст, карточки, текст» |
| `src/components/ActivityCard.jsx` | карточка занятия (краткая и подробная) |
| `src/components/ProfileStrip.jsx` | полоска с тем, что бот уже узнал |
| `src/components/Dock.jsx` | кнопки быстрых ответов и поле ввода |
| `src/components/RichText.jsx` | безопасный разбор `**жирный**`, `_курсив_`, списков |
| `src/styles.css` | токены светлой/тёмной темы, шрифты, адаптив |

Тему можно переключить в шапке. Выбор сохраняется в `localStorage`; пока пользователь
не выбрал тему вручную, приложение следует системной настройке `prefers-color-scheme`.

## Продакшен

```bash
cd frontend
VITE_API_URL=https://ваш-бэкенд.example.com npm run build   # Windows PowerShell: $env:VITE_API_URL="..."; npm run build
```

Папку `frontend/dist` можно выложить на любой статический хостинг.
На бэкенде задайте разрешённый адрес сайта: `CORS_ORIGINS=https://ваш-сайт.example.com uvicorn main:app`.

## Тесты

```bash
cd backend && pytest
```
