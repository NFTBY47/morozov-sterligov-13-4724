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

from app.domain.eligibility import ClearingRuleGroup, ClearingEligibilityRule
from app.support.types import CheckResult

def test_progression_group_order_snapshot_and_identity():
    calls = []
    class Rule(ClearingEligibilityRule):
        def __init__(self, name, allowed=True): self.name, self.allowed = name, allowed
        def check(self, batch, tx):
            calls.append(self.name)
            return CheckResult(True) if self.allowed else CheckResult(False, self.name)
    deny = Rule("DENIED", False)
    rules = [Rule("FIRST"), deny, Rule("NEVER")]
    group = ClearingRuleGroup(rules)
    rules.clear()
    assert group.check(object(), object()).code == "DENIED"
    assert calls == ["FIRST", "DENIED"]
    calls.clear()
    deny.name = "SAME_INSTANCE"
    assert group.check(object(), object()).code == "SAME_INSTANCE"
    assert calls == ["FIRST", "SAME_INSTANCE"]
    assert ClearingRuleGroup([]).check(object(), object()).allowed
    calls.clear()
    nested = ClearingRuleGroup([ClearingRuleGroup([Rule("A")]), Rule("B")])
    assert nested.check(object(), object()).allowed and calls == ["A", "B"]

def test_progression_group_bad_result_and_error():
    calls = []
    class Bad(ClearingEligibilityRule):
        def check(self, batch, tx): calls.append("bad"); return None
    code("INVALID_RESULT", lambda: ClearingRuleGroup([Bad()]).check(object(), object()))
    assert calls == ["bad"]
    class Broken(ClearingEligibilityRule):
        def check(self, batch, tx): raise DomainError("RULE_FAILED")
    code("RULE_FAILED", lambda: ClearingRuleGroup([Broken()]).check(object(), object()))
    code("INVALID_CONFIG", lambda: ClearingRuleGroup([object()]))


def test_progression_default_assembly_uses_group(monkeypatch):
    calls = []
    def check(self, *args):
        calls.append(args)
        return CheckResult(False, "GROUP_USED")
    monkeypatch.setattr(ClearingRuleGroup, "check", check)
    service = api.create()
    service.create_batch("B", "EUR")
    item = ClearingTransaction("T", "M", money("10"), "APPROVED")
    code("GROUP_USED", lambda: service.add("B", item))
    assert len(calls) == 1

from app.domain.eligibility import AllowedMerchantRule
from app.domain.clearing import ClearingBatch
from app.support.types import ClearingTransaction, money

def test_progression_extra_lab06():
    batch = ClearingBatch("B", "EUR")
    tx = ClearingTransaction("T", "M1", money("10"), "APPROVED")
    assert AllowedMerchantRule(["M1"]).check(batch, tx).allowed
    assert AllowedMerchantRule([]).check(batch, tx).code == "MERCHANT_NOT_ALLOWED"
    code("INVALID_CONFIG", lambda: AllowedMerchantRule([""]))
