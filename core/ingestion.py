from bs4 import BeautifulSoup
from datetime import datetime
import re


DATE_REGEX = re.compile(
    r"\d{1,2} \w+ \d{4}, \d{2}:\d{2}:\d{2}"
)


def load_watch_history_html(path: str):
    with open(path, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f, "lxml")

    events = []

    # Every watch event contains literal text "Watched "
    for div in soup.find_all("div"):

        raw_text = div.get_text(" ", strip=True)

        if not raw_text.startswith("Watched "):
            continue

        links = div.find_all("a")

        # Must have at least video + channel link
        if len(links) < 2:
            continue

        video_link = links[0]
        channel_link = links[1]

        video_url = video_link.get("href", "")
        video_title = video_link.get_text(strip=True)

        channel_url = channel_link.get("href", "")
        channel_name = channel_link.get_text(strip=True)

        # Extract timestamp
        date_match = DATE_REGEX.search(raw_text)
        if not date_match:
            continue

        timestamp = datetime.strptime(
            date_match.group(),
            "%d %b %Y, %H:%M:%S"
        )

        events.append({
            "video_title": video_title,
            "video_url": video_url,
            "channel_name": channel_name,
            "channel_url": channel_url,
            "timestamp": timestamp
        })

    return events
