from app.domain.eligibility import ClearingEligibilityRule
from app.support.types import CheckResult

class LegacyBatchAdapter(ClearingEligibilityRule):
    def __init__(self,legacy):self._legacy=legacy
    def check(self,batch,tx):
        raise NotImplementedError("Бонус: локальный лимит пакета")
