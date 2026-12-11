from app.domain.eligibility import (
    ClearingRuleGroup,
    MaximumBatchAmountRule,
    MaximumBatchCountRule,
    SingleMerchantRule,
)
from app.services.clearing_service import ClearingService
from app.support.types import Repository, money


def build_service(repository=None, rules=None):
    if repository is None:
        repository = Repository("batch_id", "DUPLICATE_BATCH")
    if rules is None:
        default_rules = (
            MaximumBatchCountRule(3),
            MaximumBatchAmountRule(money("100")),
            SingleMerchantRule(),
        )
        rules = [ClearingRuleGroup(default_rules)]
    return ClearingService(repository, rules)
