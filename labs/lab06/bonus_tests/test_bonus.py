import pytest
from decimal import Decimal
from datetime import date, datetime, timezone, timedelta
from app import api
from app.support.errors import DomainError
from app.support.types import Repository, CheckResult, Money, money


def error(code, operation):
    with pytest.raises(DomainError) as caught:
        operation()
    assert caught.value.code == code


def invoke(service, method, *args, **kwargs):
    return api.call(service, method, *args, **kwargs)

def test_totals_by_merchant_snapshot():
    from app.domain.clearing import ClearingBatch
    from app.support.types import ClearingTransaction
    batch=ClearingBatch("B","EUR")
    assert batch.totals_by_merchant()=={}
    batch.add_transaction(ClearingTransaction("T1","M1",money("10"),"APPROVED"))
    batch.add_transaction(ClearingTransaction("T2","M2",money("20"),"APPROVED"))
    result=batch.totals_by_merchant()
    assert result=={"M1":money("10"),"M2":money("20")}
    result.clear()
    assert batch.transaction_count==2 and len(batch.totals_by_merchant())==2
