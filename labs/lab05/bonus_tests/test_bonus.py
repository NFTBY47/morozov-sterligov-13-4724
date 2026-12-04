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

def test_legacy_cap():
    from app.domain.clearing import ClearingBatch
    from app.domain.adapters import LegacyBatchAdapter
    from app.support.types import ClearingTransaction
    class Legacy:
        def accepts(self,count,total,next_amount):return count<3 and total+next_amount<=10
    batch=ClearingBatch("B","EUR")
    tx=ClearingTransaction("T","M",money("10.01"),"APPROVED")
    assert not LegacyBatchAdapter(Legacy()).check(batch,tx).allowed
