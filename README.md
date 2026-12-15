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
