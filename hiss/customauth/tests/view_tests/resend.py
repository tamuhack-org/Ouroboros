import re

from django.core import mail
from django.urls import reverse_lazy

from shared import test_case
from user.models import User

ACTIVATION_LINK_PATTERN = r'<a\b[^>]*\bhref="(https?://[^"<>]*/activate/[^"<>]+)"'


class ResendActivationEmailView(test_case.SharedTestCase):
    def setUp(self):
        self.email = "hacker@tamu.edu"
        self.password = "dummypassword"
        self.inactive_user = User.objects.create(
            email=self.email, password=self.password
        )

    def test_submitting_valid_form_sends_email(self):
        fields = {"email": self.email}
        self.client.post(reverse_lazy("customauth:resend_activation"), fields)
        self.assertEqual(len(mail.outbox), 1)

    def test_clicking_sent_email_link_is_valid(self):
        fields = {"email": self.email}
        self.client.post(reverse_lazy("customauth:resend_activation"), fields)
        self.assertEqual(len(mail.outbox), 1)
        body, _ = mail.outbox[0].alternatives[0]
        links = re.findall(ACTIVATION_LINK_PATTERN, body)
        self.assertEqual(len(links), 1)

        self.client.get(links[0])

        user = User.objects.get(email=self.email)
        self.assertTrue(user.is_active)
