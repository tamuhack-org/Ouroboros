from datetime import datetime
from zoneinfo import ZoneInfo

MAX_YEARS_ADMISSION = 6
EVENT_NAME = "TAMUhack"  # "TAMUhack" or "HowdyHack"
EVENT_YEAR = "2027"
ORGANIZER_NAME = "TAMUhack"
ORGANIZER_EMAIL = "hello@tamuhack.com"

MAX_TEAM_CAPACITY = 4

EVENT_TIMEZONE = "America/Chicago"
EVENT_START_DATETIME = datetime(2027, 1, 30, hour=9, tzinfo=ZoneInfo(EVENT_TIMEZONE))
EVENT_END_DATETIME = datetime(2027, 1, 31, hour=12, tzinfo=ZoneInfo(EVENT_TIMEZONE))
EVENT_DATE_TEXT = "January 30-31, 2027"
EVENT_WAITLIST_CHECKIN_DATETIME = EVENT_START_DATETIME.replace(hour=11)
EVENT_VENUE_NAME = "MSC 2300 (Bethancourt Ballroom)"
EVENT_VENUE_MAP_URL = "https://maps.app.goo.gl/eXgTUPzZLTje4Z4M9"
EVENT_PARKING_TEXT = "available for free in Lot 100a."
EVENT_PARKING_MAP_URL = "https://www.google.com/maps/place/Parking+lot,+College+Station,+TX+77840/@30.605873,-96.3467286,17.54z/data=!4m14!1m7!3m6!1s0x864683a03c5b4def:0xbb4560124f15ffc1!2sLot+100g!8m2!3d30.6051826!4d-96.34475!16s%2Fg%2F11gff80qbf!3m5!1s0x864683a10849e6cd:0x53a1fb2cb9aa06e6!8m2!3d30.6071719!4d-96.3467042!16s%2Fg%2F1hjgjr055?entry=ttu&g_ep=EgoyMDI2MTAxMS4wIKXMDSoASAFQAw%3D%3D"
EVENT_WEBSITE_URL = "https://th27.tamuhack.org/"

# ics propreties
ICS_FILENAME = f"{EVENT_NAME.lower()}-{EVENT_YEAR}.ics"
ICS_EVENT_DESCRIPTION = f"We're excited to see you at {EVENT_NAME} {EVENT_YEAR}!"
# Put exact address so it can be hyperlinked on calendars
ICS_EVENT_LOCATION = (
    f"{EVENT_VENUE_NAME}, 275 Joe Routt Blvd, College Station, TX 77840"
)
# Keep this UUID for every export of this event. Generate a new one for the next event.
# run `uv run python -m uuid -u uuid4` to gen uuid
ICS_EVENT_UID = "eaf7ddd8-49a7-40db-a5f1-921c9e177e62"

HARDWARE_GUIDE_LINK = (
    "https://docs.google.com/document/d/1aj794v-UE4YoFV_9izMiX7exsUFW-l40jjZMBB1Gzvg"
)
EVENT_MAP_URL = "https://th27.tamuhack.org/th27-map.png"

# 5 meal groups. put the waitlist one last.
MEAL_GROUPS = ["Rubber Duck", "Dust Bunny", "Sock Monkey", "Soap Bubble", "Lint"]

# Miscellaneous Application Question
MISC_SHORT_ANSWER_ENABLED = True
MISC_SHORT_ANSWER_PROMPT = "TAMUhack cares a lot about the experience of our hackers! In a few words, what do you hope most to gain out of this event?"
MISC_SHORT_ANSWER_MAX_LENGTH = 500
MISC_SHORT_ANSWER_REQUIRED = True
