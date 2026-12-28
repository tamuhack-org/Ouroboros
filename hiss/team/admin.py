from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from django.contrib import admin
from django.db import transaction
from django.db.models import Count
from django.utils import timezone

from application.admin import ApplicationAdminInline
from application.constants import STATUS_ADMITTED
from application.models import Application
from application.tasks import ApplicationEmailKind, bg_dispatch_application_emails
from hiss.settings.customization import EVENT_TIMEZONE

from .models import Team, TeamStatus


def approve(team: Team) -> int:
    """Approve every application in the selected team"""

    tz = ZoneInfo(EVENT_TIMEZONE)
    today_end = (
        timezone.now()
        .astimezone(tz)
        .replace(hour=23, minute=59, second=59, microsecond=0)
    )
    apps = Application.objects.filter(team=team).select_related("wave")

    to_update = []

    for app in apps:
        deadline = today_end + timedelta(days=app.wave.num_days_to_rsvp)
        app.status = STATUS_ADMITTED
        app.confirmation_deadline = deadline

        to_update.append(app)

    with transaction.atomic():
        Application.objects.bulk_update(to_update, ["status", "confirmation_deadline"])

    app_ids = [str(app.pk) for app in to_update]
    bg_dispatch_application_emails.enqueue(
        app_ids, ApplicationEmailKind.ACCEPTANCE.value
    )
    return len(app_ids)


class TeamStatusFilter(admin.SimpleListFilter):
    title = "Team status"
    parameter_name = "team_status"

    def lookups(self, request, model_admin):
        return TeamStatus.choices

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(computed_team_status=self.value())
        return queryset


class TeamAdmin(admin.ModelAdmin):
    inlines = (ApplicationAdminInline,)
    list_display = (
        "__str__",
        "member_count",
        "latest_submission_date",
        "team_status",
    )
    list_filter = ("is_active", TeamStatusFilter)

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .with_team_status()
            .order_by_latest_submission()
            .annotate(member_total=Count("members"))
            .prefetch_related("members")
        )

    @admin.display(description="Members", ordering="member_total")
    def member_count(self, obj: Team) -> int:
        return obj.member_total

    @admin.display(description="Latest submission", ordering="latest_submission")
    def latest_submission_date(self, obj: Team) -> datetime | None:
        return obj.latest_submission

    @admin.display(description="Team status", ordering="computed_team_status")
    def team_status(self, obj: Team) -> str:
        return TeamStatus(obj.computed_team_status).label

    def response_change(self, request, obj):
        # Brittle reference to the request in hiss/templates/admin/team/team/change_form.html make sure edits there are reflected here
        if "_approve" in request.POST:
            count = approve(obj)
            self.message_user(request, f"Team approved. Enqueued {count} email tasks.")
        return super().response_change(request, obj)


admin.site.register(Team, TeamAdmin)
