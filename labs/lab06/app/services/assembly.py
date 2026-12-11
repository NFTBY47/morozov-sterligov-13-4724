from app.services.clearing_service import ClearingService
from app.support.types import Repository,money
from app.domain.eligibility import MaximumBatchCountRule,MaximumBatchAmountRule

def build_service(repository=None,rules=None):
    return ClearingService(repository if repository is not None else Repository("batch_id","DUPLICATE_BATCH"),[MaximumBatchCountRule(3),MaximumBatchAmountRule(money("100"))] if rules is None else rules)
