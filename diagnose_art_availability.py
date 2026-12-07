from datetime import date
from pathlib import Path
import re
import requests

from app.cinemas import BookMyShowCinemaResolver, USER_AGENT
from app.models import Watch
from app.providers.bookmyshow_html import BookMyShowHTMLParser


CITY = "Hyderabad"
CINEMA = "ART Cinemas"
MOVIE = "Paradise"
EVENT_CODE = "ET00436621"
TARGET_DATE = date(2026, 9, 30)

HEADERS = {
    "User-Agent": USER_AGENT,
    "Accept": (
        "text/html,application/xhtml+xml,"
        "application/xml;q=0.9,*/*;q=0.8"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)


def fetch_raw(url: str, filename: str):
    print("\nURL:")
    print(url)

    try:
        response = requests.get(
            url,
            timeout=20,
            headers=HEADERS,
        )
    except Exception as exc:
        print("REQUEST ERROR:", repr(exc))
        return None

    print("HTTP STATUS:", response.status_code)
    print("CONTENT-TYPE:", response.headers.get("content-type"))
    print("HTML LENGTH:", len(response.text))

    path = DATA_DIR / filename
    path.write_text(response.text, encoding="utf-8", errors="ignore")
    print("SAVED:", path)

    return response


print("=" * 70)
print("ART CINEMAS / PARADISE AVAILABILITY DIAGNOSTIC")
print("=" * 70)

# -------------------------------------------------------------------
# 1. Test cinema directory response
# -------------------------------------------------------------------

city_slug = BookMyShowCinemaResolver.city_slug(CITY)
directory_url = (
    f"https://in.bookmyshow.com/{city_slug}/venue-list"
)

directory_response = fetch_raw(
    directory_url,
    "diagnostic_hyderabad_venue_list.html",
)

if directory_response is None:
    raise SystemExit(1)

if directory_response.status_code != 200:
    print("\nSTOP: cinema directory did not return HTTP 200.")
    print("This means the failure is before cinema resolution.")
    raise SystemExit(2)

# -------------------------------------------------------------------
# 2. Resolve ART Cinemas using the CURRENT project resolver
# -------------------------------------------------------------------

resolver = BookMyShowCinemaResolver()

try:
    venues = resolver.resolve_all(
        name=CINEMA,
        city=CITY,
    )
except Exception as exc:
    print("\nRESOLVER ERROR:", repr(exc))
    raise SystemExit(3)

print("\nRESOLVED VENUES:")
for venue in venues:
    print(
        f"- {venue.name} | "
        f"provider_id={venue.provider_id} | "
        f"slug={venue.slug} | "
        f"city_code={venue.city_code}"
    )

if not venues:
    print("\nSTOP: ART Cinemas was not resolved.")
    raise SystemExit(4)

# -------------------------------------------------------------------
# 3. Fetch the exact showtime page used by the current watcher
# -------------------------------------------------------------------

venue = venues[0]
page_url = venue.public_page_url(
    TARGET_DATE.isoformat()
)

page_response = fetch_raw(
    page_url,
    "diagnostic_art_cinemas_20260930.html",
)

if page_response is None:
    raise SystemExit(5)

if page_response.status_code != 200:
    print("\nSTOP: cinema showtime page did not return HTTP 200.")
    print("The watcher cannot parse a page it cannot successfully fetch.")
    raise SystemExit(6)

html = page_response.text

# -------------------------------------------------------------------
# 4. Inspect the raw page for the exact fields we care about
# -------------------------------------------------------------------

print("\nRAW PAGE CHECKS:")
checks = {
    '"Event"': '"Event"' in html,
    '"ShowDatesArray"': '"ShowDatesArray"' in html,
    "ET00436621": EVENT_CODE in html,
    "Paradise": "Paradise" in html or "paradise" in html.lower(),
    "20260930": "20260930" in html,
    "AvailStatus": '"AvailStatus"' in html,
    "BestAvailableSeats": '"BestAvailableSeats"' in html,
}

for name, result in checks.items():
    print(f"{name:22} -> {result}")

print("\nAVAILSTATUS VALUES:")
values = re.findall(r'"AvailStatus"\s*:\s*"?(.*?)"?(?:,|})', html)
print(sorted(set(values))[:30])

print("\nBESTAVAILABLESEATS VALUES:")
seat_values = re.findall(
    r'"BestAvailableSeats"\s*:\s*(-?\d+)',
    html,
)
print(sorted(set(seat_values))[:30])

# -------------------------------------------------------------------
# 5. Run the CURRENT parser against the exact fetched HTML
# -------------------------------------------------------------------

parser = BookMyShowHTMLParser()

shows = parser.parse(
    html=html,
    movie=MOVIE,
    show_date=TARGET_DATE,
    cinema=venue.name,
    movie_event_code=EVENT_CODE,
)

print("\nCURRENT PARSER RESULT:")
print("SHOW COUNT:", len(shows))

for show in shows:
    print(
        f"- {show.show_time} | "
        f"status={show.status} | "
        f"available_tickets={show.available_tickets} | "
        f"source_id={show.source_id}"
    )

print("\n" + "=" * 70)
print("DIAGNOSTIC COMPLETE")
print("=" * 70)
