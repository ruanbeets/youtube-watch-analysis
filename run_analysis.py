import sys
import time
from core.engine import analyze


WIDTH = 70


def banner():
    print("\n" + "=" * WIDTH)
    print("        YOUTUBE BEHAVIORAL INTELLIGENCE ENGINE v3")
    print("=" * WIDTH + "\n")


def section(title):
    print("\n" + "-" * WIDTH)
    print(f"[ {title} ]")
    print("-" * WIDTH)


def print_kv_block(data, indent=3):
    if not data:
        print(" " * indent + "No data available")
        return

    for k, v in data.items():
        print(" " * indent + f"{k:<35}: {v}")


def print_top_channels(channels, limit=10):
    sorted_channels = sorted(
        channels.items(),
        key=lambda x: x[1]["total_watches"],
        reverse=True,
    )

    for i, (channel, data) in enumerate(sorted_channels[:limit], start=1):
        print(f"{i:>2}. {channel:<35} {data['total_watches']:>8} watches")


def print_video_block(label, data):
    section(label)

    print("\n>> CORE")
    print_kv_block(data.get("core"))

    print("\n>> RECENCY")
    print_kv_block(data.get("recency"))

    print("\n>> TIME PATTERNS")
    print_kv_block(data.get("time_patterns"))

    print("\n>> CONCENTRATION")
    print_kv_block(data.get("concentration"))

    print("\n>> ENTROPY")
    print_kv_block(data.get("entropy"))

    print("\n>> BINGE METRICS")
    print_kv_block(data.get("binge"))

    print("\n>> TIME SERIES")
    print_kv_block(data.get("time_series"))

    print("\n>> STREAKS")
    print_kv_block(data.get("streaks"))

    print("\n>> LOYALTY")
    print_kv_block(data.get("loyalty"))

    print("\n>> DISCOVERY")
    print_kv_block(data.get("discovery"))

    print("\n>> SESSION INTENSITY")
    print_kv_block(data.get("session_intensity"))

    print("\n>> GROWTH")
    print_kv_block(data.get("growth"))

    print("\n>> TOP CHANNELS")
    print_top_channels(data.get("channels", {}))


def print_music_block(label, data):
    section(label)

    print("\n>> CORE")
    print_kv_block(data.get("core"))

    print("\n>> RECENCY")
    print_kv_block(data.get("recency"))

    print("\n>> TIME PATTERNS")
    print_kv_block(data.get("time_patterns"))

    print("\n>> GENRE SPREAD")
    print_kv_block(data.get("genre"))

    print("\n>> CONCENTRATION")
    print_kv_block(data.get("concentration"))

    print("\n>> TIME SERIES")
    print_kv_block(data.get("time_series"))

    print("\n>> STREAKS")
    print_kv_block(data.get("streaks"))

    print("\n>> LOYALTY")
    print_kv_block(data.get("loyalty"))

    print("\n>> DISCOVERY")
    print_kv_block(data.get("discovery"))

    print("\n>> SESSION INTENSITY")
    print_kv_block(data.get("session_intensity"))

    print("\n>> GROWTH")
    print_kv_block(data.get("growth"))

    print("\n>> TOP ARTISTS")
    print_top_channels(data.get("channels", {}))


def main():
    if len(sys.argv) < 2:
        print("Usage: python run_analysis.py path/to/history.json")
        return

    path = sys.argv[1]

    banner()

    print("Starting analysis...\n")
    start_time = time.time()

    results = analyze(path)

    elapsed = round(time.time() - start_time, 2)

    # ==============================
    # GLOBAL SUMMARY
    # ==============================
    section("GLOBAL SUMMARY")
    print_kv_block(results.get("global"))
    print(f"\nProcessing Time: {elapsed} seconds")

    # ==============================
    # YOUTUBE
    # ==============================
    print_video_block(
        "YOUTUBE — VIDEO BEHAVIOR",
        results.get("youtube", {})
    )

    # ==============================
    # YOUTUBE MUSIC
    # ==============================
    print_music_block(
        "YOUTUBE MUSIC — AUDIO BEHAVIOR",
        results.get("music", {})
    )

    # ==============================
    # BEHAVIORAL PROFILE
    # ==============================
    section("BEHAVIORAL PROFILE SUMMARY")
    print_kv_block(results.get("behavioral_profile"))

    print("\n" + "=" * WIDTH)
    print("ANALYSIS COMPLETE")
    print("=" * WIDTH + "\n")


if __name__ == "__main__":
    main()
