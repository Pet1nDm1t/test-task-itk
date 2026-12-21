# Задача 4: CI/CD и наблюдаемость (Observability)

В данном разделе настроены автоматическая сборка и тестирование приложения через **GitHub Actions**, а также мониторинг и алертинг в Kubernetes с помощью стека **Prometheus + Grafana** (`kube-prometheus-stack`).

---

## Содержимое директории

* `ci.yml` — конвейер CI/CD GitHub Actions (рабочий файл также расположен в `.github/workflows/ci.yml`).
* `servicemonitor.yaml` — манифест `ServiceMonitor` для сбора метрик Prometheus с приложения (`itk-service` в namespace `itk-namespace`).
* `prometheusrule.yaml` — манифест `PrometheusRule` с правилами алертинга на недоступность приложения и сбой readiness-проб.
* `grafana-dashboard.json` — экспортированный JSON-дашборд Grafana по «золотым сигналам» (Traffic, Errors, Latency, Saturation).
* `dashboard.png` — скриншот работающего дашборда с реальными метриками приложения.

---

## 1. Настройка CI/CD (GitHub Actions)

### Триггеры конвейера
Конвейер запускается автоматически при:
* **`push`** в ветку `main` — выполняются сборка Docker-образа, smoke-тест, публикация образа в Docker Hub и валидация манифестов Kubernetes;
* **`pull_request`** в ветку `main` — выполняются сборка, smoke-тест и валидация манифестов без публикации образа.

### Используемые Secrets и Variables
Для работы конвейера в настройках репозитория GitHub (*Settings -> Secrets and variables -> Actions*) заданы:
* **`DOCKERHUB_USERNAME`** (Secret / Variable) — логин учётной записи Docker Hub (`petindv`).
* **`DOCKERHUB_TOKEN`** (Secret) — токен доступа (Access Token) для авторизации в Docker Hub.

---

## 2. Настройка наблюдаемости (Prometheus & Grafana)

### Подготовка приложения
В FastAPI-приложение подключена библиотека `prometheus-fastapi-instrumentator`, которая автоматически отдаёт метрики в формате Prometheus на эндпоинте `/metrics` (порт `8080`, имя порта `http` в манифесте `Service`).

### Развёртывание стека мониторинга
Установка `kube-prometheus-stack` в отдельный namespace `monitoring`:

```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update

helm install prometheus prometheus-community/kube-prometheus-stack \
  --namespace monitoring \
  --create-namespace \
  --timeout 10m
```

Проверка статуса подов мониторинга:
```bash
kubectl get pods -n monitoring
```

### Применение манифестов сбора метрик и алертов
```bash
kubectl apply -f 04-cicd-observability/servicemonitor.yaml
kubectl apply -f 04-cicd-observability/prometheusrule.yaml
```

**Настроенные правила алертинга (`prometheusrule.yaml`):**
1. **`ItkAppTargetDown`** (`severity: critical`) — срабатывает, если Prometheus не может опросить `/metrics` пода приложения более 1 минуты (`up{job="itk-service"} == 0`).
2. **`ItkAppReadinessFailed`** (`severity: warning`) — срабатывает, если под приложения в `itk-namespace` не проходит readiness-пробу более 2 минут (`kube_pod_status_ready{namespace="itk-namespace", condition="false"} == 1`).

---

## 3. Доступ к Grafana и дашборд «Золотые сигналы»

### Получение пароля администратора (логин `admin`)
```bash
kubectl get secret -n monitoring prometheus-grafana -o jsonpath="{.data.admin-password}" | base64 -d ; echo
```

### Проброс порта для локального доступа
```bash
kubectl port-forward -n monitoring svc/prometheus-grafana 3000:80
```
После этого интерфейс Grafana доступен по адресу `http://localhost:3000` (импортировать дашборд можно через *Dashboards -> New -> Import*, загрузив файл `grafana-dashboard.json`).

### Панели дашборда (Golden Signals)
1. **Traffic (RPS):** `sum(rate(http_requests_total{namespace="itk-namespace"}[1m])) by (handler)`
2. **Errors (4xx / 5xx):** `sum(rate(http_requests_total{namespace="itk-namespace", status=~"4..|5.."}[1m])) or vector(0)`
3. **Latency (p95, сек):** `histogram_quantile(0.95, sum(rate(http_request_duration_seconds_bucket{namespace="itk-namespace"}[1m])) by (le))`
4. **Saturation (CPU mCPU & Memory MiB):**
   * CPU: `sum(rate(container_cpu_usage_seconds_total{namespace="itk-namespace", container!=""}[1m])) * 1000`
   * Memory: `sum(container_memory_working_set_bytes{namespace="itk-namespace", container!=""}) / 1024 / 1024`

### Скриншот дашборда
![Grafana Dashboard](./dashboard.png)
