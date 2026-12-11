from app.support.types import CheckResult, checked
from abc import ABC,abstractmethod
from app.support.types import CheckResult,Money,result_code
from app.support.errors import DomainError


class ClearingEligibilityRule(ABC):
    @abstractmethod
    def check(self,batch,tx):
        raise NotImplementedError


class MaximumBatchCountRule(ClearingEligibilityRule):
    def __init__(self,maximum):
        if type(maximum) is not int or maximum<1:
            raise DomainError("INVALID_CONFIG")
        self._maximum=maximum

    def check(self,batch,tx):
        if batch.transaction_count+1>self._maximum:
            return CheckResult(False,"BATCH_COUNT_LIMIT")
        return CheckResult(True)


class MaximumBatchAmountRule(ClearingEligibilityRule):
    def __init__(self,maximum):
        if not isinstance(maximum,Money):
            raise DomainError("INVALID_CONFIG")
        self._maximum=maximum

    def check(self,batch,tx):
        tx.amount.same_currency(self._maximum)
        if batch.total().add(tx.amount).amount>self._maximum.amount:
            return CheckResult(False,"BATCH_AMOUNT_LIMIT")
        return CheckResult(True)


class SingleMerchantRule(ClearingEligibilityRule):
    def check(self,batch,tx):
        raise NotImplementedError("ЛР6: один магазин")


class ClearingRuleGroup(ClearingEligibilityRule):
    """Последовательность правил: первый отказ, без изменения входных объектов."""

    def __init__(self, rules):
        raise NotImplementedError("ЛР6: реализуйте ClearingRuleGroup.__init__ по TASK.md")

    def check(self, batch, tx):
        raise NotImplementedError("ЛР6: реализуйте ClearingRuleGroup.check по TASK.md")


class AllowedMerchantRule(ClearingEligibilityRule):
    def __init__(self, merchant_ids):
        raise NotImplementedError("ЛР6: реализуйте AllowedMerchantRule.__init__ по TASK.md")

    def check(self, batch, tx):
        raise NotImplementedError("ЛР6: реализуйте AllowedMerchantRule.check по TASK.md")
