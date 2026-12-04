from app.domain.clearing import ClearingBatch
from app.support.errors import DomainError
from app.support.types import batch_snapshot, checked, ensure_unassigned


class ClearingService:
    def __init__(self, repository, rules=()):
        self._repository = repository
        self._rules = tuple(rules)

    def create_batch(self,batch_id,currency):
        batch=self._repository.add(ClearingBatch(batch_id,currency))
        return batch_snapshot(batch)

    def get_batch(self,batch_id):
        return batch_snapshot(self._repository.get(batch_id))

    def add(self, batch_id, tx):
        batch = self._repository.get(batch_id)
        batch.validate_add(tx)
        ensure_unassigned(self._repository, tx.transaction_id)
        for rule in self._rules:
            result = checked(rule.check(batch, tx))
            if not result.allowed:
                raise DomainError(result.code)
        batch.add_transaction(tx)
        return self.get_batch(batch_id)

    def close(self,batch_id):
        self._repository.get(batch_id).close()
        return self.get_batch(batch_id)

    def open_batches(self):
        return tuple(
            self.get_batch(batch.batch_id)
            for batch in self._repository.all()
            if batch.status == "OPEN"
        )

    def totals_by_currency(self):
        totals = {}
        for batch in self._repository.all():
            currency = batch.currency
            batch_total = batch.total()
            if currency in totals:
                totals[currency] = totals[currency].add(batch_total)
            else:
                totals[currency] = batch_total
        return totals

def make_entity(*args, **kwargs):
    return ClearingBatch(*args, **kwargs)


def invoke(service, method, *args, **kwargs):
    return getattr(service, method)(*args, **kwargs)


def view(entity):
    return {'batch_id': entity.batch_id, 'currency': entity.currency, 'status': entity.status, 'transactions': entity.transactions}
