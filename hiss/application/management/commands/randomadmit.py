from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError, CommandParser
from django.utils import timezone

from application.constants import STATUS_ADMITTED, STATUS_PENDING
from application.models import Application


class Command(BaseCommand):
    help = "Mark random pending applications as admitted for development and testing."

    def add_arguments(self, parser: CommandParser):
        parser.add_argument(
            "pct", type=float, help="Percentage of non-reviewed applications to admit"
        )

    def handle(self, *_args, **options):
        if not getattr(settings, "ENABLE_RANDOM_ADMIT", False):
            msg = "randomadmit is enabled only for development and tests."
            raise CommandError(msg)

        unreviewed = Application.objects.filter(status=STATUS_PENDING).order_by("?")
        num_unreviewed = unreviewed.count()
        num_to_approve = round(options["pct"] * num_unreviewed)
        self.stdout.write(
            f"Going to approve {num_to_approve} applications (out of {num_unreviewed})"
        )
        app_ids = list(unreviewed.values_list("pk", flat=True)[:num_to_approve])
        updated = Application.objects.filter(
            pk__in=app_ids, status=STATUS_PENDING
        ).update(
            status=STATUS_ADMITTED,
            confirmation_deadline=timezone.now() + timedelta(days=1),
        )
        self.stdout.write(
            self.style.SUCCESS(f"All {updated} applications successfully approved")
        )
