import math
from collections import Counter
from datetime import datetime, timedelta


def compute_lifetime_stats(events):
    if not events:
        return {}

    events_sorted = sorted(events, key=lambda x: x.watched_at)

    first = events_sorted[0].watched_at
    last = events_sorted[-1].watched_at

    total_days = (last - first).days + 1
    avg_per_day = len(events) / total_days if total_days > 0 else 0

    return {
        "total_videos": len(events),
        "years_active": round(total_days / 365, 2),
        "avg_videos_per_day": round(avg_per_day, 2),
    }


def compute_recency_bias(events):
    if not events:
        return {}

    now = max(e.watched_at for e in events)

    last_7 = now - timedelta(days=7)
    last_30 = now - timedelta(days=30)
    last_90 = now - timedelta(days=90)

    total = len(events)

    return {
        "percent_last_7_days": round(len([e for e in events if e.watched_at >= last_7]) / total * 100, 2),
        "percent_last_30_days": round(len([e for e in events if e.watched_at >= last_30]) / total * 100, 2),
        "percent_last_90_days": round(len([e for e in events if e.watched_at >= last_90]) / total * 100, 2),
    }


def compute_channel_concentration(events):
    total = len(events)
    channel_counts = Counter(e.channel for e in events)

    top_channels = channel_counts.most_common(10)

    hhi = sum((count / total) ** 2 for count in channel_counts.values())

    return {
        "top_5_percent": round(sum(c for _, c in top_channels[:5]) / total * 100, 2),
        "top_10_percent": round(sum(c for _, c in top_channels) / total * 100, 2),
        "hhi": round(hhi, 4),
    }


def compute_time_patterns(events):
    hour_counts = Counter(e.watched_at.hour for e in events)
    weekday_counts = Counter(e.watched_at.weekday() for e in events)

    peak_hour = hour_counts.most_common(1)[0][0]
    peak_weekday = weekday_counts.most_common(1)[0][0]

    return {
        "peak_watch_hour": peak_hour,
        "peak_weekday": peak_weekday,
    }


def compute_entropy(events):
    total = len(events)
    channel_counts = Counter(e.channel for e in events)

    entropy = -sum(
        (count / total) * math.log(count / total)
        for count in channel_counts.values()
    )

    return {"channel_entropy": round(entropy, 4)}
