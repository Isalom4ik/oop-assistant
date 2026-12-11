"""Скачивает пиктограммы ARASAAC для слов из pecs_words.json."""
import json
import time
from pathlib import Path
import requests

# ID пиктограмм ARASAAC для наших слов (подобраны вручную на arasaac.org)
# Формат: id_слова_в_нашем_json -> ID_пиктограммы_ARASAAC
PICTOGRAM_IDS = {
    "eat": 2256,       # есть (примерный ID, замени на реальный)
    "drink": 2315,     # пить (примерный ID)
    "more": 3014,      # ещё (примерный ID)
    "stop": 8289,      # стоп (этот ID взят из результата поиска [citation:3])
    "want": 3355,      # хочу (примерный ID)
    "play": 2459,      # играть (примерный ID)
    "tired": 3553,     # устал (примерный ID)
    "angry": 3552,     # злиться (примерный ID)
    "happy": 3551,     # радостно (примерный ID)
    "mom": 2462,       # мама (примерный ID)
    "dad": 2461,       # папа (примерный ID)
    "help": 2450,      # помоги (примерный ID)
}

# ВАЖНО: эти ID - ПРИМЕРНЫЕ. Тебе нужно зайти на arasaac.org,
# найти каждое слово и скопировать его реальный ID из URL.
# Например, для "stop" URL: https://arasaac.org/pictograms/es/8289/stop -> ID = 8289

OUTPUT_DIR = Path("frontend/public/pecs/arasaac")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def download_pictogram(word_id, arasaac_id):
    """Скачивает PNG пиктограммы."""
    url = f"https://api.arasaac.org/api/pictograms/{arasaac_id}?download=false&color=true"
    try:
        resp = requests.get(url, timeout=15)
        if resp.status_code == 200:
            path = OUTPUT_DIR / f"{word_id}.png"
            path.write_bytes(resp.content)
            print(f"OK: {word_id} (ID {arasaac_id})")
            return True
        else:
            print(f"FAIL: {word_id} (ID {arasaac_id}) - статус {resp.status_code}")
            return False
    except Exception as e:
        print(f"ERROR: {word_id} - {e}")
        return False

if __name__ == "__main__":
    print(f"Скачиваю в {OUTPUT_DIR.resolve()}")
    for word_id, arasaac_id in PICTOGRAM_IDS.items():
        download_pictogram(word_id, arasaac_id)
        time.sleep(0.2)  # пауза, чтобы не спамить API
    print("Готово.")