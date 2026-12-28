from datetime import timedelta

from django.core import mail
from django.core.management import CommandError, call_command
from django.utils import timezone

from application.constants import STATUS_ADMITTED, STATUS_PENDING
from application.models import Application
from shared import test_case


class RandomAdmitManagementCommandTestCase(test_case.SharedTestCase):
    def test_seeds_admission_without_sending_email(self):
        self.create_active_wave()
        Application.objects.create(
            **self.application_fields,
            wave=self.wave1,
            confirmation_deadline=timezone.now() - timedelta(days=1),
            status=STATUS_PENDING,
        )
        new_app_fields = self.application_fields
        new_app_fields["user"] = self.admin
        Application.objects.create(
            **new_app_fields,
            wave=self.wave1,
            confirmation_deadline=timezone.now() + timedelta(days=1),
            status=STATUS_PENDING,
        )

        call_command("randomadmit", ".5")

        self.assertEqual(Application.objects.filter(status=STATUS_ADMITTED).count(), 1)
        self.assertEqual(len(mail.outbox), 0)

    def test_refuses_to_run_when_disabled(self):
        with self.settings(ENABLE_RANDOM_ADMIT=False), self.assertRaises(CommandError):
            call_command("randomadmit", ".5")
