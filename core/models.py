from dataclasses import dataclass
from datetime import datetime


@dataclass
class WatchEvent:
    video_id: str
    title: str
    channel: str
    watched_at: datetime
