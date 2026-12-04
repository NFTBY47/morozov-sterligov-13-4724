# ЛР5: стандартные зависимости пока создаёт сам сервис.
# Перенесите их сюда, сохранив явно переданные объекты.
from app.services.clearing_service import ClearingService
from app.support.types import Repository,money
from app.domain.eligibility import MaximumBatchCountRule,MaximumBatchAmountRule

def build_service(repository=None,rules=None):
    return ClearingService(repository if repository is not None else Repository("batch_id","DUPLICATE_BATCH"),() if rules is None else rules)
