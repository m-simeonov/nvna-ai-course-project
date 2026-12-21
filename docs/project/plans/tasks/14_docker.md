# Задача 14. Docker

[← Индекс на плана](../01_epic_plan.md)

> **Статус (21.12): не е започната. Група G8.** Образ с `src/` и вграден `models/*.joblib`, стартира API от G6.

---

**Цел.** Да се пуска с една команда навсякъде (възпроизводимост, „infra“ частта).

**Логика.**

1. `Dockerfile`:
   - `python:3.12-slim`;
   - `requirements.txt` с фиксирани версии;
   - **non-root** потребител;
   - копиране на модела и конфигурацията;
   - `uvicorn`;
   - `HEALTHCHECK` към `/health`.
2. `docker-compose.yml`:
   - услуга `api`;
   - по избор услуга `ollama` (compose profile);
   - на Mac Ollama върви по-добре нативно (`base_url: http://host.docker.internal:11434`).
3. SQLite файлът е във volume, за да не се губи одитът при рестарт.
4. `.dockerignore`: `data/`, `.venv/`, `.git/`. Образът съдържа модела, не данните.
5. Алтернатива: Podman (същите файлове).

**Резултат.** `Dockerfile`, `docker-compose.yml`, `.dockerignore`, секция „Пускане“ в README.

**Приемане.** `docker compose up` от чист checkout стартира API и страницата. Образът не съдържа сурови данни.

---
