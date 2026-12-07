from datetime import date

from app.models import Watch
from app.sources.bookmyshow import BookMyShowSource


watch = Watch(
    movie="Paradise",
    target_date=date(2026, 9, 30),
    city="Hyderabad",
    cinemas=["ART Cinemas"],
    movie_event_code="ET00436621",
)

source = BookMyShowSource()

result = source.get_availability(watch)

print("=" * 70)
print("BOOKMYSHOW SOURCE DIAGNOSTIC")
print("=" * 70)

print("STATUS:", result.status)
print("MESSAGE:", result.message)
print("DATA:")

for cinema, shows in result.data.items():
    print()
    print("CINEMA:", cinema)

    for show_time, details in shows.items():
        print(
            f"  {show_time} | "
            f"status={details.get('status')} | "
            f"tickets={details.get('available_tickets')} | "
            f"source_id={details.get('source_id')}"
        )

print("=" * 70)