import structlog
from django import views
from django.conf import settings
from django.contrib.auth import get_user_model, login
from django.contrib.auth import views as auth_views
from django.contrib.sites import shortcuts as site_shortcuts
from django.contrib.sites.requests import RequestSite
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.views import generic

from customauth import forms as customauth_forms
from customauth.tokens import email_confirmation_generator
from user.models import User

logger = structlog.get_logger()


def send_confirmation_email(curr_domain: RequestSite, user: User) -> None:
    subject = "Activate your TAMUhack account"
    template_name = "registration/emails/activate.html"
    activation_path = reverse(
        "customauth:activate",
        kwargs={
            "uidb64": urlsafe_base64_encode(force_bytes(user.pk)),
            "token": email_confirmation_generator.make_token(user),
        },
    )

    activation_url = f"https://{curr_domain.domain}{activation_path}"
    context = {
        "organizer_name": settings.ORGANIZER_NAME,
        "activation_url": activation_url,
    }
    user.send_html_email(template_name, context, subject)


# Create your views here.
class SignupView(generic.FormView):
    form_class = customauth_forms.SignupForm
    template_name = "registration/signup.html"

    def form_valid(self, form):
        user: User = form.save(commit=False)
        user.is_active = False
        user.save()
        curr_domain = site_shortcuts.get_current_site(self.request)
        send_confirmation_email(curr_domain, user)
        return render(self.request, "registration/check_inbox.html")


class ResendActivationEmailView(generic.FormView):
    form_class = customauth_forms.ResendActivationEmailForm
    template_name = "registration/resend_activation.html"

    def form_valid(self, form):
        user: User = get_object_or_404(User, email=form.cleaned_data["email"])
        curr_domain = site_shortcuts.get_current_site(self.request)
        send_confirmation_email(curr_domain, user)
        return render(self.request, "registration/check_inbox.html")


class ActivateView(views.View):
    def get(self, request, *_args, **kwargs):
        user = None
        try:
            uid = force_str(urlsafe_base64_decode(kwargs["uidb64"]))
            user = get_user_model().objects.get(id=int(uid))
        except (
            TypeError,
            ValueError,
            OverflowError,
            get_user_model().DoesNotExist,
        ) as e:
            logger.warning("Error during account activation", error=str(e))
        if user is not None and email_confirmation_generator.check_token(
            user, kwargs["token"]
        ):
            user.is_active = True
            user.save()
            logger.info("User successfully activated", user_pk=user.pk)
            login(request, user)
            return redirect(reverse_lazy("status"))
        logger.warning(
            "Activation failed",
            uidb64=kwargs["uidb64"],
            token=kwargs["token"],
        )
        return HttpResponse("Activation link is invalid.")


class PlaceholderPasswordResetView(auth_views.PasswordResetView):
    """Uses PlaceholderPasswordResetForm instead of default PasswordResetForm."""

    form_class = customauth_forms.PlaceholderPasswordResetForm
    html_email_template_name = "registration/emails/password_reset.html"
    email_template_name = "registration/emails/password_reset.html"
    subject_template_name = "registration/emails/password_reset_subject.txt"
    success_url = reverse_lazy("customauth:password_reset_done")
    extra_email_context = {
        "event_name": settings.EVENT_NAME,
        "organizer_name": settings.ORGANIZER_NAME,
    }


class PlaceholderPasswordResetConfirmView(auth_views.PasswordResetConfirmView):
    """Uses PlaceholderSetPasswordForm instead of default SetPasswordForm."""

    template_name = "registration/password_reset_confirm.html"
    form_class = customauth_forms.PlaceholderSetPasswordForm
    success_url = reverse_lazy("customauth:login")
