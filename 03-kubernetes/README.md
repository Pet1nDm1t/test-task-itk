# 03-kubernetes

Развёртывание веб-приложения в кластере Kubernetes (**k3s**) в отдельном namespace `itk-namespace`.

## Состав манифестов
- `namespace.yaml` — выделенное пространство имён `itk-namespace`.
- `configmap.yaml` — передача переменной окружения `AUTHOR` в контейнеры.
- `deployment.yaml` — развёртывание 3 реплик приложения с настройкой `readinessProbe` и `livenessProbe` на эндпоинт `/health`.
- `service.yaml` — сервис типа `ClusterIP` (`itk-service`) для внутреннего доступа к подам.
- `ingress.yaml` — правило маршрутизации внешнего трафика через встроенный Ingress-контроллер `Traefik` по хосту `itk.local`.

## Команды развёртывания
```bash
kubectl apply -f 03-kubernetes/namespace.yaml
kubectl apply -f 03-kubernetes/
```

## Команды проверки
Проверка статуса всех ресурсов в namespace:
```bash
kubectl get all,ingress -n itk-namespace
```

Проверка работы приложения и балансировки через Ingress:
```bash
curl -H "Host: itk.local" http://192.168.1.222
```
*(Либо добавить запись `192.168.1.222 itk.local` в файл `hosts` и открыть `http://itk.local` в браузере).*
