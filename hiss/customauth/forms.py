from typing import override

from django import forms
from django.contrib.auth import forms as auth_forms
from django.contrib.auth import get_user_model, password_validation
from django.core.exceptions import ValidationError
from django.forms import widgets
from django.urls import reverse

from user.models import User


class SignupForm(auth_forms.UserCreationForm):
    email = forms.EmailField(
        widget=widgets.EmailInput(attrs={"placeholder": "Email"}), label=""
    )
    password1 = forms.CharField(
        widget=widgets.PasswordInput(attrs={"placeholder": "Enter Password"}), label=""
    )
    password2 = forms.CharField(
        widget=widgets.PasswordInput(attrs={"placeholder": "Confirm Password"}),
        label="",
    )

    class Meta:
        model = get_user_model()
        fields = ("email", "password1", "password2")


class LoginForm(auth_forms.AuthenticationForm):
    error_messages = {
        "invalid_login": "Please enter a correct %(username)s and password. Note that both fields may be "
        "case-sensitive. Make sure you've activated your account via email as well.",
        "inactive": "This account is inactive.",
    }
    username = forms.EmailField(
        widget=widgets.EmailInput(attrs={"placeholder": "Email"}), label=""
    )
    password = forms.CharField(
        widget=widgets.PasswordInput(attrs={"placeholder": "Password"}), label=""
    )

    class Meta:
        fields = ["username", "password"]


class ResendActivationEmailForm(forms.Form):
    email = forms.EmailField(
        widget=widgets.EmailInput(attrs={"placeholder": "Email"}), label=""
    )

    def clean_email(self):
        data = self.cleaned_data["email"]
        if not User.objects.filter(email=data).exists():
            msg = "No account with this email exists."
            raise ValidationError(msg)
        user: User = User.objects.get(email=data)
        if user.is_active:
            msg = "This account has already been activated."
            raise ValidationError(msg)
        return data


class PlaceholderPasswordResetForm(auth_forms.PasswordResetForm):
    """Same as the parent form, with attributes as placeholders instead of labels."""

    email = forms.EmailField(
        widget=widgets.EmailInput(attrs={"placeholder": "Email"}), label=""
    )

    # Keep Django's signature so callers can pass all six parameters as defined upstream.
    # https://github.com/django/django/blob/6.1/django/contrib/auth/forms.py#L394-L402
    @override
    def send_mail(
        self,
        subject_template_name,
        email_template_name,
        context,
        from_email,
        to_email,
        html_email_template_name=None,
    ):
        reset_path = reverse(
            "customauth:password_reset_confirm",
            kwargs={"uidb64": context["uid"], "token": context["token"]},
        )
        reset_url = f"https://{context['domain']}{reset_path}"
        return super().send_mail(
            subject_template_name,
            email_template_name,
            {**context, "reset_url": reset_url},
            from_email,
            to_email,
            html_email_template_name=html_email_template_name,
        )


class PlaceholderSetPasswordForm(auth_forms.SetPasswordForm):
    """Same as the parent form, with attributes as placeholders instead of labels."""

    new_password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={"placeholder": "New password"}),
        strip=False,
        help_text=password_validation.password_validators_help_text_html(),
        label="",
    )
    new_password2 = forms.CharField(
        strip=False,
        widget=forms.PasswordInput(attrs={"placeholder": "Confirm new password"}),
        label="",
    )
