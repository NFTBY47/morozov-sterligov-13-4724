from app.domain.eligibility import MaximumBatchAmountRule, MaximumBatchCountRule
from app.services.clearing_service import ClearingService
from app.support.types import Repository, money


def build_service(repository=None, rules=None):
    if repository is None:
        repository = Repository("batch_id", "DUPLICATE_BATCH")
    if rules is None:
        rules = (MaximumBatchCountRule(3), MaximumBatchAmountRule(money("100")))
    return ClearingService(repository, rules)
