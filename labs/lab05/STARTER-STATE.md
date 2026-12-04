# Исходные проверки ЛР5

Успешных проверок: **7**. Ожидаемых падений: **9**.

Не завершены использование переданных зависимостей, сборка и основной путь операции. Проверки вызывают разные конфигурации и ошибающегося исполнителя; ошибка не должна превращаться в успешный результат или повторную операцию.

Падения ниже связаны с конкретными требованиями [TASK.md](TASK.md). После обязательной части все они должны пройти. Бонус проверяется отдельно и не входит в эти числа.

## Новые последовательности и конфигурации

- `tests.test_progression::test_progression_dependency_error_does_not_reserve_transaction`
- `tests.test_progression::test_progression_extra_lab05`
- `tests.test_progression::test_progression_failed_add_does_not_reserve_id_or_change_snapshot`

## Предметный контракт и общий интерфейс

- `tests.test_contract::test_batch_sum_snapshot_and_isolation`
- `tests.test_contract::test_error_does_not_change_batch`
- `tests.test_contract::test_global_duplicate_and_failure_does_not_reserve_id`
- `tests.test_contract::test_injection_and_no_early_reservation`
- `tests.test_contract::test_rule_used_by_coordinator`
- `tests.test_review_contract::test_review_invalid_rule_does_not_reserve_transaction`

## Порядок проверки

Из корня проекта: `python check.py lab05`. Сначала прочитайте первый traceback и ожидаемый результат сценария. Не отключайте тесты, которые пока не проходят.

Ошибка импорта или установки не относится к заданию. Если исходный набор результатов отличается, сохраните вывод и сообщите преподавателю; не удаляйте решения и служебные файлы.
