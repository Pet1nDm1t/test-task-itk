# 01-application — FastAPI Web Service

Веб-приложение на FastAPI с поддержкой метрик Prometheus и проверкой состояния.

## Доступные эндпоинты
- `GET /` — возвращает JSON с именем хоста контейнера (`hostname`), его IP-адресом (`ip`) и значением переменной окружения `AUTHOR`.
- `GET /health` — проверка работоспособности сервиса (`{"status": "ok"}`).
- `GET /metrics` — метрики приложения в формате Prometheus.

## Сборка и локальный запуск

```bash
# Сборка Docker-образа
docker build -t petindv/test-task-itk:1.0.0 .

# Запуск контейнера
docker run -d --name test-app -p 8080:8080 -e AUTHOR="Pet1nDm1t" petindv/test-task-itk:1.0.0

# Проверка работы
curl http://localhost:8080/
curl http://localhost:8080/health
curl http://localhost:8080/metrics

# Остановка и удаление тестового контейнера
docker rm -f test-app
```

## Публикация образа в Docker Hub

```bash
# Авторизация в реестре (используется Personal Access Token)
docker login -u petindv

# Присвоение тега (если образ был собран с локальным именем)
docker tag test-app:local petindv/test-task-itk:1.0.0

# Отправка образа в Docker Hub
docker push petindv/test-task-itk:1.0.0
```
