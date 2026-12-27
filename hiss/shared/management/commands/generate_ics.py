from datetime import UTC, datetime, timedelta

from django.conf import settings
from django.core.management.base import BaseCommand
from icalendar import Alarm, Calendar, Event, vCalAddress


def display(calendar: Calendar) -> str:
    """Format the generated calendar for terminal output."""
    return calendar.to_ical().decode("utf-8").replace("\r\n", "\n").strip()


class Command(BaseCommand):
    help = "Generate the calendar attachment for the configured event."

    def handle(self, *args, **options):
        title = f"{settings.EVENT_NAME} {settings.EVENT_YEAR}"
        start = settings.EVENT_START_DATETIME
        end = settings.EVENT_END_DATETIME

        calendar = Calendar()
        calendar.add("prodid", "-//Ouroboros//NONSGML Event Calendar//EN")
        calendar.add("version", "2.0")
        calendar.add("calscale", "GREGORIAN")

        event = Event()
        event.add("uid", settings.ICS_EVENT_UID)

        organizer = vCalAddress(f"mailto:{settings.ORGANIZER_EMAIL}")
        organizer.params["CN"] = settings.ORGANIZER_NAME
        event.add("organizer", organizer)

        event.add("dtstamp", datetime.now(UTC))
        event.add("dtstart", start)
        event.add("dtend", end)
        event.add("summary", title)
        event.add("status", "CONFIRMED")
        event.add("description", settings.ICS_EVENT_DESCRIPTION)
        event.add("location", settings.ICS_EVENT_LOCATION)
        event.add("url", settings.EVENT_WEBSITE_URL)


        reminder_offset = timedelta(days=-2)
        reminder = Alarm()
        reminder.add("action", "DISPLAY")
        reminder.add("description", f"{title} begins soon!")
        reminder.add("trigger", reminder_offset)
        event.add_component(reminder)

        calendar.add_component(event)
        calendar.add_missing_timezones(
            first_date=(start + reminder_offset).date() - timedelta(days=1),
            last_date=end.date() + timedelta(days=1),
        )
        for timezone in calendar.timezones:
            # RFC 5545 allows COMMENT in observances, but not on VTIMEZONE itself.
            timezone.pop("COMMENT", None)

        output_path = settings.BASE_DIR.parent / "static" / settings.ICS_FILENAME
        output_path.write_bytes(calendar.to_ical())
        self.stdout.write(self.style.SUCCESS(f"Generated {output_path}"))
        self.stdout.write(display(calendar))
