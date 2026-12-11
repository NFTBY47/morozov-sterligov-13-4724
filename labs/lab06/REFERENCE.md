# Clearing: справка для ЛР6

Пакет объединяет успешные покупки в одной валюте. Пакет защищает своё состояние; сервис дополнительно проверяет, что ID не занят другим пакетом.

Здесь перечислены типы текущей работы. Что требуется реализовать и какие файлы можно менять, указано в [TASK.md](TASK.md).

## Предметные объекты и исполнители

| Тип и конструктор | Публичные действия и свойства | Файл |
|---|---|---|
| `ClearingBatch(batch_id, code)` | `batch_id`, `currency`, `status`, `transactions`, `transaction_count`, `validate_add(tx)`, `add_transaction(tx)`, `total()`, `close()` | `app/domain/clearing.py` |
| `ClearingEligibilityRule()` | `check(batch, tx)` | `app/domain/eligibility.py` |
| `MaximumBatchCountRule(maximum)` | `check(batch, tx)` | `app/domain/eligibility.py` |
| `MaximumBatchAmountRule(maximum)` | `check(batch, tx)` | `app/domain/eligibility.py` |
| `SingleMerchantRule()` | `check(batch, tx)` | `app/domain/eligibility.py` |
| `ClearingRuleGroup(rules)` | `check(batch, tx)` | `app/domain/eligibility.py` |
| `AllowedMerchantRule(merchant_ids)` | `check(batch, tx)` | `app/domain/eligibility.py` |

Свойства читаются без скобок. Поля объекта-значения не меняются присваиванием; результат операции создаётся отдельно. Для наследника без собственного конструктора показаны аргументы конструктора базового класса.

## Вызов сервиса

| Метод | Сигнатура |
|---|---|
| `__init__` | `ClearingService(repository, rules=())` |
| `create_batch` | `create_batch(batch_id, currency)` |
| `get_batch` | `get_batch(batch_id)` |
| `add` | `add(batch_id, tx)` |
| `close` | `close(batch_id)` |

`app/api.py` — готовая внешняя граница; не изменяйте её. Вызов попадает в сервис из указанного модуля. Подробные примеры создания входных объектов находятся в открытых тестах текущей папки.

В `app/services/assembly.py` находятся стандартные конфигурации. Переданный объект сохраняется, а отсутствие обозначается `None`. Пустой список или словарь не равен отсутствию настройки. Копия контейнера не означает копирования исполнителей.

Сигнатура сборки: `build_service(repository=None, rules=None)`.

## Готовые результаты и ошибки

`DomainError` находится в `app/support/errors.py`; код доступен через `error.code`. В разрешённых методах используйте готовые проверки, а не новую иерархию исключений.

`CheckResult(True)` означает разрешение. `CheckResult(False, code)` означает отказ, а не изменение статуса объекта. Некорректный тип результата правила вызывает `INVALID_RESULT`. При записи или списании сервис преобразует предусмотренный отказ в `DomainError` до изменения данных.

`Money` хранит `Decimal` и валюту. Для учебных данных используются EUR и USD. Заданная сумма создаётся готовой `money("10", "EUR")`; арифметика выполняется готовыми методами Money. Курс и коэффициент не округляются как денежная сумма. В Account денежный модуль — `app/domain/money.py`, в остальных вариантах он предоставлен в `app/support/`.

## Проверка поведения

`tests/test_contract.py` и `tests/test_review_contract.py` проверяют предметные правила. `tests/test_progression.py` проверяет последовательности обращений и настройки текущей работы. Ни один результат теста не является командой менять защищённый API или тесты.

Ожидаемый стартовый результат — в [STARTER-STATE.md](STARTER-STATE.md). Проверка из корня проекта: `python check.py lab06`.
