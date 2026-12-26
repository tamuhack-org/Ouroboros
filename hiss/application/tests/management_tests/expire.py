from datetime import timedelta
from unittest.mock import Mock, patch

from django.core.management import call_command
from django.utils import timezone

from application.constants import STATUS_ADMITTED, STATUS_EXPIRED
from application.models import Application
from application.tasks import APPLICATION_EMAIL_HANDLERS, ApplicationEmailKind
from shared import test_case


class ExpireManagementCommandTestCase(test_case.SharedTestCase):
    def test_expires_apps_with_old_deadlines(self):
        self.create_active_wave()
        expired_app = Application.objects.create(
            **self.application_fields,
            wave=self.wave1,
            confirmation_deadline=timezone.now() - timedelta(days=1),
            status=STATUS_ADMITTED,
        )
        new_app_fields = self.application_fields
        new_app_fields["user"] = self.admin
        Application.objects.create(
            **new_app_fields,
            wave=self.wave1,
            confirmation_deadline=timezone.now() + timedelta(days=1),
            status=STATUS_ADMITTED,
        )

        send_day_of_email = Mock()
        with patch.dict(
            APPLICATION_EMAIL_HANDLERS, {ApplicationEmailKind.DAY_OF: send_day_of_email}
        ):
            call_command("expire")

        self.assertEqual(Application.objects.filter(status=STATUS_EXPIRED).count(), 1)
        send_day_of_email.assert_called_once_with(expired_app)
        self.assertEqual(send_day_of_email.call_args.args[0].status, STATUS_EXPIRED)
