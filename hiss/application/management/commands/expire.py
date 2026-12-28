import structlog
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from application.constants import STATUS_ADMITTED, STATUS_EXPIRED
from application.models import Application
from application.tasks import ApplicationEmailKind, bg_dispatch_application_emails

logger = structlog.get_logger()


class Command(BaseCommand):
    def handle(self, *_args, **_options):
        now = timezone.now()

        unconfirmed = Application.objects.filter(
            status=STATUS_ADMITTED,
            confirmation_deadline__lt=now,
        )

        app_ids = []

        with transaction.atomic():
            for app in unconfirmed:
                app.status = STATUS_EXPIRED
                app.save()
                app_ids.append(str(app.pk))

        bg_dispatch_application_emails.enqueue(
            app_ids, ApplicationEmailKind.DAY_OF.value
        )
        logger.info(
            "Expired applications and enqueued day-of emails", count=len(app_ids)
        )
