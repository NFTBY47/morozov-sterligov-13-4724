from abc import ABC, abstractmethod

from app.support.errors import DomainError
from app.support.types import CheckResult, Money, checked, identifier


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
    def check(self, batch, tx):
        if any(item.merchant_id != tx.merchant_id for item in batch.transactions):
            return CheckResult(False, "MIXED_MERCHANTS")
        return CheckResult(True)


class ClearingRuleGroup(ClearingEligibilityRule):
    """Последовательность правил: первый отказ, без изменения входных объектов."""

    def __init__(self, rules):
        try:
            rules = tuple(rules)
        except TypeError as error:
            raise DomainError("INVALID_CONFIG") from error
        if any(not isinstance(rule, ClearingEligibilityRule) for rule in rules):
            raise DomainError("INVALID_CONFIG")
        self._rules = rules

    def check(self, batch, tx):
        for rule in self._rules:
            result = checked(rule.check(batch, tx))
            if not result.allowed:
                return result
        return CheckResult(True)


class AllowedMerchantRule(ClearingEligibilityRule):
    def __init__(self, merchant_ids):
        if isinstance(merchant_ids, (str, bytes)):
            raise DomainError("INVALID_CONFIG")
        try:
            self._merchant_ids = frozenset(identifier(merchant_id) for merchant_id in merchant_ids)
        except (DomainError, TypeError) as error:
            raise DomainError("INVALID_CONFIG") from error

    def check(self, batch, tx):
        if tx.merchant_id not in self._merchant_ids:
            return CheckResult(False, "MERCHANT_NOT_ALLOWED")
        return CheckResult(True)
