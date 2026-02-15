import json
import time
from collections import defaultdict, Counter
from datetime import datetime, timedelta
import math
from tqdm import tqdm


SESSION_GAP_MINUTES = 45


# =========================================================
# TERMINAL UTILITIES
# =========================================================

def section(title):
    print("\n" + "=" * 75)
    print(f"[ {title} ]")
    print("=" * 75)


def substep(text):
    print(f"\n→ {text}")


def done(start):
    print(f"   ✓ Completed in {round(time.time() - start, 2)}s")


# =========================================================
# ENTRY POINT
# =========================================================

def analyze(path: str):

    section("STEP 1 — LOADING JSON FILE")

    t0 = time.time()
    events = load_events(path)
    print(f"   ✓ Loaded {len(events)} valid events")
    done(t0)

    if not events:
        print("No events found.")
        return {}

    # -----------------------------------------------------

    section("STEP 2 — PLATFORM CLASSIFICATION")

    t0 = time.time()

    youtube_events = []
    music_events = []

    for e in tqdm(events, desc="Classifying events"):
        if e["platform"] == "music":
            music_events.append(e)
        else:
            youtube_events.append(e)

    print(f"\n   ✓ YouTube events: {len(youtube_events)}")
    print(f"   ✓ Music events:   {len(music_events)}")
    done(t0)

    # -----------------------------------------------------

    section("STEP 3 — SESSION BUILDING")

    t0 = time.time()

    substep("Building YouTube sessions")
    yt_sessions = build_sessions(youtube_events)
    print(f"   ✓ {len(yt_sessions)} YouTube sessions built")

    substep("Building Music sessions")
    music_sessions = build_sessions(music_events)
    print(f"   ✓ {len(music_sessions)} Music sessions built")

    done(t0)

    # -----------------------------------------------------

    section("STEP 4 — METRIC COMPUTATION")

    t0 = time.time()

    substep("Computing global metrics")
    global_metrics = compute_global(events, youtube_events, music_events)

    substep("Computing YouTube metrics")
    youtube_metrics = compute_video_metrics(youtube_events, yt_sessions)

    substep("Computing Music metrics")
    music_metrics = compute_music_metrics(music_events, music_sessions)

    substep("Computing behavioral profile")
    behavioral_profile = compute_behavior_profile(
        youtube_events, music_events
    )

    done(t0)

    # -----------------------------------------------------

    section("STEP 5 — SUMMARY")

    print(f"\nTotal Events:         {len(events)}")
    print(f"YouTube Events:       {len(youtube_events)}")
    print(f"Music Events:         {len(music_events)}")
    print(f"Total Sessions:       {len(yt_sessions) + len(music_sessions)}")
    print(f"Active Years:         {global_metrics.get('years_active', 0)}")

    print("\n✓ FULL ANALYSIS COMPLETE\n")

    return {
        "global": global_metrics,
        "youtube": youtube_metrics,
        "music": music_metrics,
        "behavioral_profile": behavioral_profile
    }


# =========================================================
# LOADING
# =========================================================

def load_events(path):

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    events = []

    for item in tqdm(data, desc="Parsing JSON records"):

        # Must be watch history
        if not item.get("title", "").startswith("Watched"):
            continue

        if "time" not in item:
            continue

        # Platform detection (correct way)
        platform = "music" if item.get("header") == "YouTube Music" else "youtube"

        # Extract channel
        channel = "Unknown"
        if "subtitles" in item and item["subtitles"]:
            channel = item["subtitles"][0].get("name", "Unknown")

        # Fix escaped URLs
        video_url = item.get("titleUrl", "").replace("\\u003d", "=")

        try:
            timestamp = datetime.fromisoformat(
                item["time"].replace("Z", "+00:00")
            )
        except:
            continue

        events.append({
            "timestamp": timestamp,
            "channel": channel,
            "platform": platform,
            "video_url": video_url
        })

    events.sort(key=lambda x: x["timestamp"])

    return events



# =========================================================
# SESSIONS
# =========================================================

def build_sessions(events):

    if not events:
        return []

    sessions = []
    current = [events[0]]

    for prev, curr in zip(events, events[1:]):

        gap = (curr["timestamp"] - prev["timestamp"]).total_seconds() / 60

        if gap <= SESSION_GAP_MINUTES:
            current.append(curr)
        else:
            sessions.append(current)
            current = [curr]

    sessions.append(current)
    return sessions


# =========================================================
# GLOBAL
# =========================================================

def compute_global(all_events, yt, music):

    if not all_events:
        return {}

    days_active = (
        (all_events[-1]["timestamp"] - all_events[0]["timestamp"]).days
    )

    years_active = round(days_active / 365, 2) if days_active else 0

    return {
        "total_events": len(all_events),
        "total_youtube_events": len(yt),
        "total_music_events": len(music),
        "years_active": years_active,
        "avg_events_per_day": round(len(all_events) / days_active, 2)
        if days_active else 0
    }


# =========================================================
# VIDEO METRICS
# =========================================================

def compute_video_metrics(events, sessions):

    if not events:
        return empty_video_block()

    channels = Counter(e["channel"] for e in events)

    return {
        "core": {
            "total_videos": len(events),
            "unique_channels": len(channels),
            "avg_videos_per_session": round(
                len(events) / len(sessions), 2
            ) if sessions else 0,
        },
        "recency": compute_recency(events),
        "time_patterns": compute_time_patterns(events),
        "concentration": compute_concentration(channels),
        "entropy": {
            "channel_entropy": round(
                compute_entropy(channels.values()), 4
            )
        },
        "binge": compute_binge_metrics(sessions),
        "channels": {
            k: {"total_watches": v}
            for k, v in channels.items()
        }
    }


# =========================================================
# MUSIC METRICS
# =========================================================

def compute_music_metrics(events, sessions):

    if not events:
        return empty_video_block()

    artists = Counter(e["channel"] for e in events)

    return {
        "core": {
            "total_tracks": len(events),
            "unique_artists": len(artists),
            "repeat_rate": round(
                1 - (len(artists) / len(events)), 3
            ) if events else 0
        },
        "recency": compute_recency(events),
        "time_patterns": compute_time_patterns(events),
        "genre": {
            "artist_entropy": round(
                compute_entropy(artists.values()), 4
            )
        },
        "concentration": compute_concentration(artists),
        "channels": {
            k: {"total_watches": v}
            for k, v in artists.items()
        }
    }


# =========================================================
# HELPERS
# =========================================================

def compute_recency(events):

    now = events[-1]["timestamp"]
    total = len(events)

    def percent(days):
        cutoff = now - timedelta(days=days)
        count = sum(1 for e in events if e["timestamp"] >= cutoff)
        return round((count / total) * 100, 2)

    return {
        "percent_last_7_days": percent(7),
        "percent_last_30_days": percent(30),
        "percent_last_90_days": percent(90),
    }


def compute_time_patterns(events):

    hours = Counter(e["timestamp"].hour for e in events)
    weekdays = Counter(e["timestamp"].weekday() for e in events)

    return {
        "peak_hour": max(hours, key=hours.get),
        "peak_weekday": max(weekdays, key=weekdays.get),
    }


def compute_concentration(counter):

    total = sum(counter.values())
    if total == 0:
        return {}

    top5 = sum(v for _, v in counter.most_common(5))
    top10 = sum(v for _, v in counter.most_common(10))

    hhi = sum((v / total) ** 2 for v in counter.values())

    return {
        "top_5_percent": round((top5 / total) * 100, 2),
        "top_10_percent": round((top10 / total) * 100, 2),
        "herfindahl_index": round(hhi, 4)
    }


def compute_entropy(values):

    total = sum(values)
    if total == 0:
        return 0

    entropy = 0
    for v in values:
        p = v / total
        entropy -= p * math.log2(p)

    return entropy


def compute_binge_metrics(sessions):

    if not sessions:
        return {}

    max_videos = max(len(s) for s in sessions)
    long_sessions = sum(1 for s in sessions if len(s) >= 10)

    return {
        "max_videos_in_session": max_videos,
        "sessions_over_10_videos": long_sessions
    }


def compute_behavior_profile(yt, music):

    return {
        "content_intensity_score": round(len(yt) / 10000, 2),
        "music_immersion_score": round(len(music) / 10000, 2),
        "niche_depth_score": round(
            compute_entropy(Counter(e["channel"] for e in yt).values()), 2
        )
    }


def empty_video_block():
    return {
        "core": {},
        "recency": {},
        "time_patterns": {},
        "concentration": {},
        "entropy": {},
        "binge": {},
        "channels": {}
    }
