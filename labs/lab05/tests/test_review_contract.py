import pytest
from decimal import Decimal
from datetime import date, datetime, timezone, timedelta
from app import api
from app.support.errors import DomainError


def assert_code(code, action):
    with pytest.raises(DomainError) as caught:
        action()
    assert caught.value.code == code

from app.support.types import money

def test_review_repeat_close_is_rejected_without_changes():
    from app.domain.clearing import ClearingBatch
    from app.support.types import ClearingTransaction
    item=ClearingBatch("B","EUR")
    item.add_transaction(ClearingTransaction("T","M",money("1"),"APPROVED"))
    item.close()
    before=api.view(item)
    assert_code("INVALID_STATE",item.close)
    assert api.view(item) == before

def test_review_amount_policy_currency_is_explicit():
    from app.domain.clearing import ClearingBatch
    from app.domain.eligibility import MaximumBatchAmountRule
    from app.support.types import ClearingTransaction
    item=ClearingBatch("B","EUR")
    tx=ClearingTransaction("T","M",money("1"),"APPROVED")
    assert_code("CURRENCY_MISMATCH",lambda:MaximumBatchAmountRule(money("10","USD")).check(item,tx))

def test_review_invalid_rule_does_not_reserve_transaction():
    from app.domain.eligibility import ClearingEligibilityRule
    from app.services.clearing_service import ClearingService
    from app.support.types import Repository,ClearingTransaction
    class Wrong(ClearingEligibilityRule):
        def check(self,batch,tx):return None
    repo=Repository("batch_id")
    broken=ClearingService(repo,[Wrong()])
    broken.create_batch("B","EUR")
    tx=ClearingTransaction("T","M",money("1"),"APPROVED")
    assert_code("INVALID_RESULT",lambda:broken.add("B",tx))
    assert broken.get_batch("B").transactions == ()
    assert ClearingService(repo,[]).add("B",tx).transactions == (tx,)
