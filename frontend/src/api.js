// Адрес API. В разработке запросы идут через прокси Vite (/api -> localhost:8000).
// Для продакшена задайте VITE_API_URL в .env (например, https://api.example.com).
const BASE = (import.meta.env.VITE_API_URL ?? "/api").replace(/\/$/, "");

export class ApiError extends Error {}

export async function sendChat(message, state) {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 30_000);

  try {
    const res = await fetch(`${BASE}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, state }),
      signal: controller.signal,
    });
    if (!res.ok) {
      throw new ApiError(`Сервер вернул ошибку (${res.status}). Попробуйте ещё раз.`);
    }
    try {
      return await res.json();
    } catch {
      throw new ApiError("Сервер вернул некорректный ответ. Попробуйте ещё раз.");
    }
  } catch (err) {
    if (err instanceof ApiError) throw err;
    if (err?.name === "AbortError") {
      throw new ApiError("Сервер долго не отвечает. Проверьте соединение и попробуйте ещё раз.");
    }
    throw new ApiError("Не удалось связаться с сервером. Проверьте, что бэкенд запущен на порту 8000.");
  } finally {
    clearTimeout(timeout);
  }
}
