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

from app.support.types import ClearingTransaction,BatchSnapshot

def transaction(key="T1",amount="10",merchant="M1",status="APPROVED",code="EUR"):
    return ClearingTransaction(key,merchant,money(amount,code),status)

def prepared():
    service=api.create()
    invoke(service,"create_batch","B1","EUR")
    return service

def test_batch_sum_snapshot_and_isolation():
    service=prepared()
    empty=invoke(service,"get_batch","B1")
    assert empty.total==money("0") and empty.transactions==()
    first,second=transaction(),transaction("T2","20")
    invoke(service,"add","B1",first)
    snapshot=invoke(service,"add","B1",second)
    assert snapshot.total==money("30") and snapshot.transactions==(first,second)
    assert invoke(service,"get_batch","B1")==snapshot
    assert invoke(service,"create_batch","B2","EUR").transactions==()
    assert empty.transactions==()
    with pytest.raises((AttributeError,TypeError)):snapshot.status="CLOSED"

def test_new_repository_empty():
    prepared()
    error("NOT_FOUND",lambda:invoke(api.create(),"get_batch","B1"))

from app.domain.clearing import ClearingBatch

def test_local_closed_and_duplicate_guards():
    batch=ClearingBatch("B1","EUR")
    tx=transaction()
    batch.add_transaction(tx)
    error("DUPLICATE_TRANSACTION",lambda:batch.add_transaction(tx))
    batch.close()
    error("BATCH_CLOSED",lambda:batch.add_transaction(transaction("T2")))
    assert batch.transactions==(tx,) and batch.total()==money("10")

def test_local_currency_and_declined_guards():
    batch=ClearingBatch("B1","EUR")
    error("CURRENCY_MISMATCH",lambda:batch.add_transaction(transaction(code="USD")))
    error("TRANSACTION_NOT_APPROVED",lambda:batch.add_transaction(transaction(status="DECLINED")))
    assert batch.transactions==()
    error("EMPTY_BATCH",batch.close)

def test_global_duplicate_and_failure_does_not_reserve_id():
    service=prepared()
    invoke(service,"create_batch","B2","EUR")
    bad=transaction(status="DECLINED")
    error("TRANSACTION_NOT_APPROVED",lambda:service.add("B1",bad))
    service.add("B2",transaction())
    error("DUPLICATE_TRANSACTION",lambda:service.add("B1",transaction()))
    assert service.get_batch("B1").transactions==()

from app.domain.eligibility import ClearingEligibilityRule,MaximumBatchCountRule,MaximumBatchAmountRule

def test_abc_is_abstract():
    with pytest.raises(TypeError):ClearingEligibilityRule()

def test_count_and_amount_boundaries():
    batch=ClearingBatch("B","EUR")
    batch.add_transaction(transaction("T1","40"))
    batch.add_transaction(transaction("T2","50"))
    assert MaximumBatchCountRule(3).check(batch,transaction("T3")).allowed
    assert MaximumBatchAmountRule(money("100")).check(batch,transaction("T3")).allowed
    assert MaximumBatchAmountRule(money("100")).check(batch,transaction("T3","10.01")).code=="BATCH_AMOUNT_LIMIT"
    batch.add_transaction(transaction("T3"))
    assert MaximumBatchCountRule(3).check(batch,transaction("T4","1")).code=="BATCH_COUNT_LIMIT"
    error("INVALID_CONFIG",lambda:MaximumBatchCountRule(0))

def test_rule_used_by_coordinator(monkeypatch):
    monkeypatch.setattr(MaximumBatchCountRule,"check",lambda *args:CheckResult(False,"CONTROL"))
    service=prepared()
    error("CONTROL",lambda:service.add("B1",transaction()))
    assert service.get_batch("B1").transactions==()

from app.services.clearing_service import ClearingService

def test_injection_and_no_early_reservation():
    calls=[]
    class Reject(ClearingEligibilityRule):
        def check(self,batch,tx):calls.append(tx);return CheckResult(False,"CONTROL")
    repo=Repository("batch_id")
    rules=[Reject()]
    first=ClearingService(repo,rules)
    rules.clear()
    first.create_batch("B1","EUR")
    tx=transaction()
    error("CONTROL",lambda:first.add("B1",tx))
    assert calls==[tx] and first.get_batch("B1").transactions==()
    second=ClearingService(repo,[])
    second.create_batch("B2","EUR")
    second.add("B2",tx)
    error("DUPLICATE_TRANSACTION",lambda:second.add("B1",tx))
    second.close("B2")
    error("BATCH_CLOSED",lambda:second.add("B2",transaction("T2")))
    error("TRANSACTION_NOT_APPROVED",lambda:second.add("B1",transaction("T3",status="DECLINED")))

def test_error_does_not_change_batch():
    class Broken(ClearingEligibilityRule):
        def check(self,*args):raise DomainError("RULE_FAILED")
    service=ClearingService(Repository("batch_id"),[Broken()])
    before=service.create_batch("B1","EUR")
    error("RULE_FAILED",lambda:service.add("B1",transaction()))
    assert service.get_batch("B1")==before

from app.domain.eligibility import SingleMerchantRule

def test_single_merchant_reads_batch_without_mutation():
    batch=ClearingBatch("B","EUR")
    rule=SingleMerchantRule()
    assert rule.check(batch,transaction()).allowed
    batch.add_transaction(transaction())
    assert rule.check(batch,transaction("T2")).allowed
    assert rule.check(batch,transaction("T2",merchant="M2")).code=="MIXED_MERCHANTS"
    assert batch.transaction_count==1

def test_single_merchant_registered_and_other_batch_works():
    service=prepared()
    service.add("B1",transaction())
    before=service.get_batch("B1")
    error("MIXED_MERCHANTS",lambda:service.add("B1",transaction("T2",merchant="M2")))
    assert service.get_batch("B1")==before
    service.create_batch("B2","EUR")
    assert service.add("B2",transaction("T2",merchant="M2")).total==money("10")
