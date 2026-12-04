import pytest
from datetime import date, datetime, timezone
from decimal import Decimal
from app import api
from app.support.errors import DomainError


def code(expected, operation):
    with pytest.raises(DomainError) as caught:
        operation()
    assert caught.value.code == expected

from app.support.types import ClearingTransaction, money

def test_progression_failed_add_does_not_reserve_id_or_change_snapshot():
    service = api.create()
    service.create_batch("B", "EUR")
    first = service.add("B", ClearingTransaction("T1", "M", money("20"), "APPROVED"))
    code("BATCH_AMOUNT_LIMIT", lambda: service.add("B", ClearingTransaction("T2", "M", money("101"), "APPROVED")))
    assert service.get_batch("B") == first
    after = service.add("B", ClearingTransaction("T2", "M", money("30"), "APPROVED"))
    assert len(after.transactions) == 2 and len(first.transactions) == 1

from app.domain.eligibility import ClearingEligibilityRule
from app.services.clearing_service import ClearingService
from app.support.types import Repository, CheckResult

def test_progression_dependency_error_does_not_reserve_transaction():
    calls = []
    class Once(ClearingEligibilityRule):
        def check(self, batch, tx):
            calls.append(tx)
            if len(calls) == 1: raise DomainError("TEMPORARY")
            return CheckResult(True)
    rules = [Once()]
    service = ClearingService(Repository("batch_id", "DUPLICATE_BATCH"), rules)
    rules.clear()
    service.create_batch("B", "EUR")
    tx = ClearingTransaction("T", "M", money("10"), "APPROVED")
    code("TEMPORARY", lambda: service.add("B", tx))
    assert len(calls) == 1 and service.get_batch("B").transactions == ()
    assert service.add("B", tx).transactions == (tx,) and calls == [tx, tx]

from app.support.types import money

def test_progression_extra_lab05():
    service = api.create()
    service.create_batch("B1", "EUR")
    service.create_batch("B2", "USD")
    assert tuple(batch.batch_id for batch in service.open_batches()) == ("B1", "B2")
    assert service.totals_by_currency() == {"EUR": money("0"), "USD": money("0", "USD")}
