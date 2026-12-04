from app.domain.clearing import ClearingBatch
from app.domain.eligibility import MaximumBatchCountRule,MaximumBatchAmountRule
from app.support.types import checked,money,batch_snapshot,ensure_unassigned,total_money,BatchSnapshot
from app.support.errors import DomainError


class ClearingService:
    def __init__(self,repository,rules=()):
        self._repository=repository
        self._rules=[MaximumBatchCountRule(3),MaximumBatchAmountRule(money("100"))]

    def create_batch(self,batch_id,currency):
        batch=self._repository.add(ClearingBatch(batch_id,currency))
        return batch_snapshot(batch)

    def get_batch(self,batch_id):
        return batch_snapshot(self._repository.get(batch_id))

    def add(self,batch_id,tx):
        raise NotImplementedError("ЛР5: реализуйте ClearingService.add по TASK.md")

    def close(self,batch_id):
        self._repository.get(batch_id).close()
        return self.get_batch(batch_id)

    def open_batches(self):
        raise NotImplementedError("ЛР5: реализуйте ClearingService.open_batches по TASK.md")

    def totals_by_currency(self):
        raise NotImplementedError("ЛР5: реализуйте ClearingService.totals_by_currency по TASK.md")

def make_entity(*args, **kwargs):
    return ClearingBatch(*args, **kwargs)


def invoke(service, method, *args, **kwargs):
    return getattr(service, method)(*args, **kwargs)


def view(entity):
    return {'batch_id': entity.batch_id, 'currency': entity.currency, 'status': entity.status, 'transactions': entity.transactions}
