# Семинар

Учебный HTTP-сервис для обсуждения заданий в группах. Материалы подготовлены с помощью ИИ. Ветки содержат последовательные этапы разработки. Независимое ревью ещё не проводилось.

**[Рабочая версия и инструкция по запуску](https://github.com/IWKMS99/mtuci-seminar/tree/lab-6)**

| Этап | Материалы | Обсуждение |
|---|---|---|
| 1 | [Паспорт проекта](https://github.com/IWKMS99/mtuci-seminar/blob/lab-1/docs/00-project.md) | [PR 5](https://github.com/IWKMS99/mtuci-seminar/pull/5) |
| 2 | [Требования и модели](https://github.com/IWKMS99/mtuci-seminar/blob/lab-2/docs/01-requirements.md) | [PR 6](https://github.com/IWKMS99/mtuci-seminar/pull/6) |
| 3 | [Контракт API](https://github.com/IWKMS99/mtuci-seminar/blob/lab-3/docs/interface-contract.md) | [PR 7](https://github.com/IWKMS99/mtuci-seminar/pull/7) |
| 4 | [Проверки контракта](https://github.com/IWKMS99/mtuci-seminar/blob/lab-4/tests/test_api.py) | [PR 8](https://github.com/IWKMS99/mtuci-seminar/pull/8) |
| 5 | [Анализ изменения](https://github.com/IWKMS99/mtuci-seminar/blob/lab-5/docs/02-validation.md) | [PR 9](https://github.com/IWKMS99/mtuci-seminar/pull/9) |
| 6 | [Поставка и демонстрация](https://github.com/IWKMS99/mtuci-seminar/blob/lab-6/docs/05-deployment.md) | [PR 10](https://github.com/IWKMS99/mtuci-seminar/pull/10) |

Для проверки выполнить из корня ветки lab-6 команду `python3 -m unittest discover -s tests -v`. Локально пройдены 10 тестов. Конфигурация CI в опубликованную версию не вошла. Docker и GitHub Actions не проверялись. Использовать только синтетические данные на локальном стенде.

## Документация этапа
Учебный HTTP-сервис для обсуждения заданий в малых группах. Локальная работа с помощью ИИ. Основа реализации — собственный учебный прототип из lab1, контракт по мотивам https://gitflic.ru/project/vmd/mtusi2026lab1 (0a3b3f2). Повторное использование требует согласования. Внешнее ревью отсутствует.

## Быстрый старт
В корне чистой копии, CPython 3.14.11, только стандартная библиотека.
1. Запустить `python3 src/server.py`.
2. Во втором терминале выполнить `curl http://127.0.0.1:8080/health/ready` и получить {"status":"ok"}.
3. Остановить сервер Ctrl+C. Пример использует память процесса и учебный X-User-Id. Только синтетические данные на локальном компьютере.

[Паспорт](docs/00-project.md) · [Вопросы для обсуждения](docs/issues.md)
Проверки из корня — python3 -m compileall -q src tests и python3 -m unittest discover -s tests -v. В evidence сохранены локальные прогоны до и после исправления ошибочного ожидания 200 вместо 201.

## Запуск
Для контейнеров нужен Docker с Compose v2. Из корня выполнить
```
docker compose config --quiet
docker compose run --build --rm -T tests
docker compose up --build app
```
Ожидается код тестов 0. Проверить http://127.0.0.1:8080/health/ready и выполнить во втором терминале python3 demo.py. После демонстрации docker compose down. Контейнерный запуск не проверялся.

[Требования](docs/01-requirements.md) · [Контракт](docs/interface-contract.md) · [Анализ изменения](docs/02-validation.md) · [Компоненты](docs/03-architecture.md) · [Проверки](docs/04-testing.md) · [Демонстрация](docs/05-deployment.md)
