import time

from celery import shared_task
from django.conf import settings

from tt_tsc.db.results import TransferResult


_RETRY_MAX_COUNT = settings.NOTIFICATION_RETRY_MAX_COUNT
_RETRY_DELAY = settings.NOTIFICATION_RETRY_DELAY_SECONDS


def on_transfer(result: TransferResult, **_):
    _send_notification_task.delay(
        sender_id=result.sender_id,
        receiver_id=result.receiver_id,
        amount=str(result.amount),
        commission_amount=str(result.commission_amount),
        timestamp=str(result.timestamp)
    )


@shared_task(bind=True, max_retries=_RETRY_MAX_COUNT, default_retry_delay=_RETRY_DELAY)
def _send_notification_task(
        self,
        sender_id: int, receiver_id: int, amount: str,
        commission_amount: str, timestamp: str):

    try:
        time.sleep(5)
        print(f'[Celery Worker] {sender_id=} sent to {receiver_id=} {amount=} at {timestamp=} with {commission_amount=}')

    except Exception as exc:
        raise self.retry(exc=exc, countdown=_RETRY_DELAY)
