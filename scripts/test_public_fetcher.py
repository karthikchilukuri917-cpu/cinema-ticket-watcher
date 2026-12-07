from datetime import date

from app.models import Watch
from app.providers.bookmyshow_public import BookMyShowPublicFetcher


watch = Watch(
    movie="Paradise",
    target_date=date(2026, 9, 30),
    city="Hyderabad",
    cinemas=["ART Cinemas"],
    movie_event_code="ET00436621",
)

fetcher = BookMyShowPublicFetcher()

pages = fetcher.fetch(watch)

print("=" * 70)
print("PUBLIC FETCHER DIAGNOSTIC")
print("=" * 70)

print("PAGES:", len(pages))

for key, page in pages.items():
    print()
    print("CINEMA:", key)
    print("URL:", page.url)
    print("STATUS:", page.status_code)
    print("HTML LENGTH:", len(page.html))
    print('"Event":', "Event" in page.html)
    print("ET00436621:", "ET00436621" in page.html)
    print("Paradise:", "Paradise" in page.html)
    print("20260930:", "20260930" in page.html)

print("=" * 70)